"""Web 3D assets for the interactive page, from real Quadsmith 3D results.

    python website/brand/make_web_models.py <scan.ply> <result_dir_2k> <result_dir_5k> <result_dir_15k>

Writes to website/assets/3d/:
  scan.glb       the original scan, reduced for the web, colours per vertex (the "before")
  q<N>.glb       each optimized result: textured surface (base colour, normal, ORM as JPEG)
                 plus the quad edges as a separate line mesh named "edges"
"""
import io
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "assets", "3d")
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))     # project root, for meshopt

FLOAT, UINT8, UINT16, UINT32 = 5126, 5121, 5123, 5125


class GLB:
    def __init__(self):
        self.bin = bytearray()
        self.j = {"asset": {"version": "2.0", "generator": "Quadsmith 3D web export"},
                  "buffers": [], "bufferViews": [], "accessors": [], "meshes": [], "nodes": [],
                  "scenes": [{"nodes": []}], "scene": 0}

    def _view(self, data: bytes, target=None):
        while len(self.bin) % 4:
            self.bin += b"\0"
        v = {"buffer": 0, "byteOffset": len(self.bin), "byteLength": len(data)}
        if target:
            v["target"] = target
        self.bin += data
        self.j["bufferViews"].append(v)
        return len(self.j["bufferViews"]) - 1

    def accessor(self, arr, kind, normalized=False, target=34962):
        arr = np.ascontiguousarray(arr)
        ctype = {np.float32: FLOAT, np.uint8: UINT8, np.uint16: UINT16, np.uint32: UINT32}[arr.dtype.type]
        a = {"bufferView": self._view(arr.tobytes(), target), "componentType": ctype,
             "count": int(arr.shape[0]), "type": kind}
        if normalized:
            a["normalized"] = True
        if kind == "VEC3" and ctype == FLOAT:
            a["min"], a["max"] = arr.min(0).tolist(), arr.max(0).tolist()
        self.j["accessors"].append(a)
        return len(self.j["accessors"]) - 1

    def indices(self, idx):
        idx = np.asarray(idx).reshape(-1)
        idx = idx.astype(np.uint16 if idx.max() < 65535 else np.uint32)
        return self.accessor(idx, "SCALAR", target=34963)

    def image(self, img: Image.Image, quality=86):
        buf = io.BytesIO()
        img.convert("RGB").save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
        self.j.setdefault("images", []).append({"bufferView": self._view(buf.getvalue()), "mimeType": "image/jpeg"})
        self.j.setdefault("samplers", [{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}])
        self.j.setdefault("textures", []).append({"source": len(self.j["images"]) - 1, "sampler": 0})
        return len(self.j["textures"]) - 1

    def packed(self, arr, count, stride, mode, target, accessor):
        """A bufferView compressed with EXT_meshopt_compression, and its accessor."""
        import meshoptimizer
        raw = np.ascontiguousarray(arr)
        if mode == "TRIANGLES":
            data = meshoptimizer.encode_index_buffer(raw.reshape(-1).astype(np.uint32), index_count=count)
        else:
            data = meshoptimizer.encode_vertex_buffer(raw, vertex_count=count, vertex_size=stride)
        while len(self.bin) % 4:
            self.bin += b"\0"
        off = len(self.bin)
        self.bin += data
        self.fallback = getattr(self, "fallback", 0)
        v = {"buffer": 1, "byteOffset": self.fallback, "byteLength": count * stride, "target": target,
             "extensions": {"EXT_meshopt_compression": {"buffer": 0, "byteOffset": off, "byteLength": len(data),
                                                        "byteStride": stride, "count": count, "mode": mode}}}
        if mode == "ATTRIBUTES":
            v["byteStride"] = stride
        self.fallback += count * stride
        self.j["bufferViews"].append(v)
        self.j["accessors"].append({"bufferView": len(self.j["bufferViews"]) - 1, "count": count, **accessor})
        return len(self.j["accessors"]) - 1

    def mesh(self, name, prims):
        self.j["meshes"].append({"name": name, "primitives": prims})
        self.j["nodes"].append({"name": name, "mesh": len(self.j["meshes"]) - 1})
        self.j["scenes"][0]["nodes"].append(len(self.j["nodes"]) - 1)

    def save(self, path):
        while len(self.bin) % 4:
            self.bin += b"\0"
        self.j["buffers"] = [{"byteLength": len(self.bin)}]
        if getattr(self, "fallback", 0):        # decoded size of the meshopt views; holds no data
            self.j["buffers"].append({"byteLength": self.fallback,
                                      "extensions": {"EXT_meshopt_compression": {"fallback": True}}})
        js = json.dumps(self.j, separators=(",", ":")).encode()
        js += b" " * (-len(js) % 4)
        with open(path, "wb") as fh:
            fh.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(self.bin)))
            fh.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
            fh.write(struct.pack("<II", len(self.bin), 0x004E4942) + bytes(self.bin))
        print(f"  {os.path.basename(path)}: {os.path.getsize(path) / 1e6:.2f} MB")


def quad_edges(faces):
    quad = faces[:, 3] >= 0
    a = np.concatenate([faces[:, 0], faces[:, 1], faces[:, 2], faces[quad, 3]])
    b = np.concatenate([faces[:, 1], faces[:, 2], np.where(quad, faces[:, 3], faces[:, 0]), faces[quad, 0]])
    e = np.unique(np.sort(np.stack([a, b], 1), axis=1), axis=0)
    return e


def result_glb(result_dir, path, tex_size=1024):
    # the newest result: a work folder can still hold earlier runs on other sources
    found = [f for f in os.listdir(result_dir) if f.endswith("_geometry.npz")]
    newest = max(found, key=lambda f: os.path.getmtime(os.path.join(result_dir, f)))
    stem = newest[:-len("_geometry.npz")]
    base = os.path.join(result_dir, stem)
    g = np.load(base + "_geometry.npz")
    glb = GLB()

    def tex(name, q=86):
        im = Image.open(f"{base}_{name}.png")
        if im.width > tex_size:
            im = im.resize((tex_size, tex_size), Image.LANCZOS)
        return glb.image(im, q)

    glb.j["materials"] = [{
        "name": "baked",
        "pbrMetallicRoughness": {"baseColorTexture": {"index": tex("basecolor")},
                                 "metallicRoughnessTexture": {"index": tex("orm", 90)}},
        "normalTexture": {"index": tex("normal", 92)},
        "occlusionTexture": {"index": 1},
    }]
    attrs = {"POSITION": glb.accessor(g["render_vertices"].astype(np.float32), "VEC3"),
             "NORMAL": glb.accessor(g["render_normals"].astype(np.float32), "VEC3"),
             "TEXCOORD_0": glb.accessor(np.stack([g["render_uvs"][:, 0], 1.0 - g["render_uvs"][:, 1]], 1).astype(np.float32), "VEC2")}
    glb.mesh("surface", [{"attributes": attrs, "indices": glb.indices(g["render_tris"]), "material": 0}])
    lv, lf = g["low_vertices"].astype(np.float32), g["low_faces"]
    edges = quad_edges(lf)
    glb.mesh("edges", [{"attributes": {"POSITION": glb.accessor(lv, "VEC3")}, "indices": glb.indices(edges), "mode": 1}])
    quads = int((lf[:, 3] >= 0).sum())
    glb.j["asset"]["extras"] = {"faces": int(len(lf)), "quads": quads, "triangles_render": int(len(g["render_tris"]))}
    glb.save(path)
    rep = json.load(open(base + "_report.json", encoding="utf-8"))
    dev = rep.get("deviation_pct_of_model_size", {})
    return {"faces": int(len(lf)), "quads": quads, "deviation_pct": dev.get("mean_pct"),
            "quality_score": dev.get("quality_score"), "seconds": rep.get("seconds")}


def scan_glb(src_path, path, target=110_000):
    import fast_simplification
    from scipy.spatial import cKDTree

    from meshopt import loader

    src = loader.load(src_path, log=lambda *a: None)
    v = np.asarray(src.vertices, dtype=np.float64)
    f = np.asarray(src.faces, dtype=np.int64)
    # colour per corner: each face's material texture (or its colour factor), else vertex colours, else grey
    col = np.full((len(f) * 3, 3), 150.0)
    fm = np.asarray(src.face_material) if src.face_material is not None else np.zeros(len(f), int)
    for mi, mat in enumerate(src.materials):
        sel = np.repeat(fm == mi, 3)
        if not sel.any():
            continue
        factor = np.asarray(mat.base_color_factor[:3], dtype=np.float32) * 255
        if "base_color" in mat.maps and src.corner_uv is not None:
            img = np.asarray(mat.maps["base_color"])[..., :3].astype(np.float32)
            h, w = img.shape[:2]
            uv = np.asarray(src.corner_uv).reshape(-1, 2)[sel] % 1.0
            px = np.clip((uv[:, 0] * (w - 1)).round().astype(int), 0, w - 1)
            py = np.clip(((1 - uv[:, 1]) * (h - 1)).round().astype(int), 0, h - 1)
            col[sel] = img[py, px] * (factor / 255)
        else:
            col[sel] = factor
    if src.vertex_colors is not None and not any("base_color" in m.maps for m in src.materials):
        col = np.asarray(src.vertex_colors)[f.reshape(-1), :3] * 255
    acc = np.zeros((len(v), 3))
    np.add.at(acc, f.reshape(-1), col)
    cnt = np.bincount(f.reshape(-1), minlength=len(v))[:, None]
    vcol = acc / np.maximum(cnt, 1)
    if len(f) > target:
        rv, rf = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=target)
        rv, rf = np.asarray(rv, np.float32), np.asarray(rf, np.int64)
    else:
        rv, rf = v.astype(np.float32), f.copy()
    _, nearest = cKDTree(v).query(rv)
    srgb = np.clip(vcol[nearest], 0, 255) / 255.0          # glTF vertex colours are linear
    lin = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    c = np.clip(lin * 255 + 0.5, 0, 255).astype(np.uint8)
    c = np.hstack([c, np.full((len(c), 1), 255, np.uint8)])
    # smooth vertex normals
    tri = rv[rf]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    vn = np.zeros_like(rv)
    for k in range(3):
        np.add.at(vn, rf[:, k], fn)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-20)
    glb = GLB()
    glb.j["materials"] = [{"name": "scan", "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 0.85}}]
    attrs = {"POSITION": glb.accessor(rv, "VEC3"), "NORMAL": glb.accessor(vn.astype(np.float32), "VEC3"),
             "COLOR_0": glb.accessor(c, "VEC4", normalized=True)}
    glb.mesh("surface", [{"attributes": attrs, "indices": glb.indices(rf), "material": 0}])
    glb.j["asset"]["extras"] = {"triangles_source": int(len(f)), "triangles_shown": int(len(rf))}
    glb.save(path)
    return {"triangles": int(len(f))}


def smooth_normals(v, f):
    """Per-vertex normals that ignore UV seams: generators split almost every vertex along texture
    seams, and normals computed on the split mesh look faceted. Weld by position, sum the
    area-weighted face normals, give each split copy the welded result."""
    key = np.round((v - v.min(0)) / (np.ptp(v, 0).max() * 1e-6)).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]).astype(np.float64)
    acc = np.zeros((weld.max() + 1, 3))
    for k in range(3):
        np.add.at(acc, weld[f[:, k]], fn)
    n = acc[weld]
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def textured_glb(src_path, path, tex_size=1024):
    """The original AI model exactly as it came out of the generator, for the "before" side: every
    triangle, its own UVs and texture. Simplifying it is not an option: the generator splits the mesh
    along many small texture charts, and any simplifier tears those into shards. Instead the file is
    made small with 16-bit positions and UVs, 8-bit normals (KHR_mesh_quantization) and meshopt
    compression (EXT_meshopt_compression, decoded in the browser)."""
    import meshoptimizer
    import trimesh

    m = trimesh.load(src_path, force="mesh", process=False)
    v = np.asarray(m.vertices, dtype=np.float32)
    f = np.ascontiguousarray(m.faces, dtype=np.uint32)
    uv = np.asarray(m.visual.uv, dtype=np.float32)
    mat = m.visual.material
    base = getattr(mat, "baseColorTexture", None) or getattr(mat, "image", None)
    mr = getattr(mat, "metallicRoughnessTexture", None)
    nrm = smooth_normals(v, f)
    # order triangles for the vertex cache, then vertices by first use: both compress far better
    idx = np.zeros(f.size, np.uint32)
    meshoptimizer.optimize_vertex_cache(idx, f.reshape(-1), index_count=f.size, vertex_count=len(v))
    order = np.unique(idx, return_index=True)[1]
    first = idx[np.sort(order)]                                  # vertices in order of first use
    remap = np.empty(len(v), np.uint32)
    remap[first] = np.arange(len(first), dtype=np.uint32)
    v, uv, nrm, idx = v[first], uv[first], nrm[first], remap[idx]

    glb = GLB()

    def tex(im, size, q):
        im = im.convert("RGB")
        if im.width > size:
            im = im.resize((size, size), Image.LANCZOS)
        return glb.image(im, q)

    pbr = {"baseColorTexture": {"index": tex(base, tex_size, 86)}}
    if mr is not None:
        pbr["metallicRoughnessTexture"] = {"index": tex(mr, tex_size // 2, 88)}
    else:
        pbr.update(metallicFactor=0.0, roughnessFactor=0.8)
    glb.j["materials"] = [{"name": "generated", "pbrMetallicRoughness": pbr}]
    ext = ["KHR_mesh_quantization", "EXT_meshopt_compression"]
    glb.j["extensionsUsed"] = glb.j["extensionsRequired"] = ext
    # positions 0..1 in the model's box (the node's scale and translation undo that)
    lo = v.min(0)
    span = np.maximum(v.max(0) - lo, 1e-9)
    q = np.zeros((len(v), 4), np.uint16)                         # padded: strides must be 4-aligned
    q[:, :3] = np.round((v - lo) / span * 65535)
    nq = np.zeros((len(v), 4), np.int8)
    nq[:, :3] = np.round(nrm * 127)
    st = np.round(np.clip(np.stack([uv[:, 0], 1.0 - uv[:, 1]], 1), 0, 1) * 65535).astype(np.uint16)
    n = len(v)
    pos = glb.packed(q, n, 8, "ATTRIBUTES", 34962, {"componentType": UINT16, "normalized": True, "type": "VEC3",
                     "min": q[:, :3].min(0).tolist(), "max": q[:, :3].max(0).tolist()})
    nor = glb.packed(nq, n, 4, "ATTRIBUTES", 34962, {"componentType": 5120, "normalized": True, "type": "VEC3"})
    tc = glb.packed(st, n, 4, "ATTRIBUTES", 34962, {"componentType": UINT16, "normalized": True, "type": "VEC2"})
    ind = glb.packed(idx, idx.size, 4, "TRIANGLES", 34963, {"componentType": UINT32, "type": "SCALAR"})
    glb.mesh("surface", [{"attributes": {"POSITION": pos, "NORMAL": nor, "TEXCOORD_0": tc}, "indices": ind,
                          "material": 0}])
    glb.j["nodes"][-1].update(translation=lo.tolist(), scale=span.tolist())
    glb.j["asset"]["extras"] = {"triangles_source": int(len(f)), "triangles_shown": int(len(f)), "textured": True}
    glb.save(path)
    return {"triangles": int(len(f))}


def main(argv):
    scan, *results = argv
    os.makedirs(OUT, exist_ok=True)
    info = {"scan": scan_glb(scan, os.path.join(OUT, "scan.glb"))}
    for d in results:
        r = result_glb(d, os.path.join(OUT, "tmp.glb"))
        name = f"q{round(r['faces'] / 1000)}k"
        os.replace(os.path.join(OUT, "tmp.glb"), os.path.join(OUT, name + ".glb"))
        info[name] = r
    with open(os.path.join(OUT, "models.json"), "w") as fh:
        json.dump(info, fh, indent=1)
    print(json.dumps(info))


if __name__ == "__main__":
    main(sys.argv[1:])
