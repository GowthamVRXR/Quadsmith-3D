"""Before/after images for the image sliders on the industry pages.

    python website/brand/make_compare_images.py <id> <source mesh> <result dir> [--azimuth 35] [--elevation 20]
    python website/brand/make_compare_images.py <id> <source model> <optimized model.fbx|.obj|.glb> ...

The result is either a Quadsmith 3D result folder (its *_geometry.npz) or an exported model file,
read with the app's own loader (FBX included); its texture is the model's own or, beside it,
*_basecolor.png. Quad edges come from the file's own polygons (FBX) or the result's quads.

Renders, from the same camera and with a transparent background:
  website/assets/img/show/<id>-original.webp   the source model with its own texture and triangle edges
  website/assets/img/show/<id>-result.webp     the Quadsmith 3D result, baked texture plus its quad edges
"""
import argparse
import os
import sys

import numpy as np
import pyvista as pv
import trimesh
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "assets", "img", "show")
sys.path.insert(0, HERE)
from make_web_models import quad_edges, smooth_normals  # noqa: E402

SIZE = (1400, 1100)
ROOT = os.path.dirname(os.path.dirname(HERE))


def load_model(path):
    """(corner positions, triangles, corner uvs, smooth normals, base colour image) of any model the
    app reads. Corners are unwelded so texture seams stay sharp; normals come from the welded mesh."""
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    from meshopt import loader

    src = loader.load(path, log=lambda *a: None)
    v, f = np.asarray(src.vertices, np.float64), np.asarray(src.faces, np.int64)
    n = smooth_normals(v, f)
    cv, cn = v[f].reshape(-1, 3), n[f].reshape(-1, 3)
    cuv = (np.asarray(src.corner_uv, np.float64).reshape(-1, 2) if src.corner_uv is not None
           else np.zeros((len(cv), 2)))
    img = None
    for m in src.materials:
        if "base_color" in m.maps:
            a = np.asarray(m.maps["base_color"])
            img = Image.fromarray(a[:, :, 0] if a.shape[2] == 1 else a)
            break
    if img is None:                       # maps written beside the model
        folder = os.path.dirname(os.path.abspath(path))
        for fn in sorted(os.listdir(folder)):
            low = fn.lower()
            if low.endswith(".png") and ("basecolor" in low or "albedo" in low or "base_color" in low):
                img = Image.open(os.path.join(folder, fn))
                break
    if img is None:
        img = Image.new("RGB", (4, 4), (170, 170, 175))
    return cv, np.arange(len(cv)).reshape(-1, 3), cuv, cn, img, (v, f)


def fbx_polygon_lines(path):
    """Edges of the polygons (quads stay quads) of an FBX, placed as the app's loader places them."""
    import ufbx

    sys.path.insert(0, ROOT)
    from meshopt.loader import _axis_vec

    scene = ufbx.load_file(path, generate_missing_normals=False)
    ax = scene.settings.axes
    try:
        basis = np.stack([_axis_vec(ax.right), _axis_vec(ax.up), _axis_vec(ax.front)])
        if abs(abs(np.linalg.det(basis)) - 1.0) > 1e-6:
            basis = np.eye(3)
    except Exception:
        basis = np.eye(3)
    conv = basis * (float(scene.settings.unit_meters) or 1.0)
    segs = []
    for mesh in scene.meshes:
        pos = np.frombuffer(memoryview(mesh.vertices), dtype=np.float64).reshape(-1, 3)
        vidx = np.array(mesh.vertex_indices, dtype=np.int64)
        a, b = [], []
        for face in mesh.faces:
            idx = np.arange(face.index_begin, face.index_begin + face.num_indices)
            a.append(vidx[idx])
            b.append(vidx[np.roll(idx, -1)])
        a, b = np.concatenate(a), np.concatenate(b)
        for node in list(mesh.instances) or [None]:
            if node is not None:
                g = node.geometry_to_world
                M = np.array([[g.c0.x, g.c1.x, g.c2.x, g.c3.x], [g.c0.y, g.c1.y, g.c2.y, g.c3.y],
                              [g.c0.z, g.c1.z, g.c2.z, g.c3.z]], dtype=np.float64)
                p = pos @ M[:, :3].T + M[:, 3]
            else:
                p = pos
            p = p @ conv.T
            segs.append(np.stack([p[a], p[b]], axis=1))
    return np.concatenate(segs)


def poly(v, f, uv, n):
    pm = pv.PolyData(np.asarray(v, np.float32), np.hstack([np.full((len(f), 1), 3), f]).astype(np.int64))
    pm.active_texture_coordinates = np.asarray(uv, np.float32)
    pm.point_data["Normals"] = np.asarray(n, np.float32)
    pm.point_data.active_normals_name = "Normals"
    return pm


def plotter():
    p = pv.Plotter(off_screen=True, window_size=SIZE)
    p.set_background("black")
    p.enable_anti_aliasing("ssaa")
    p.remove_all_lights()
    p.add_light(pv.Light(position=(3, 5, 4), light_type="camera light", intensity=0.75))
    p.add_light(pv.Light(position=(-4, 2, -2), light_type="camera light", intensity=0.3))
    p.add_light(pv.Light(light_type="headlight", intensity=0.35))
    return p


def camera(p, lo, hi, az, el):
    c = (lo + hi) / 2
    r = np.linalg.norm(hi - lo) / 2
    a, e = np.radians(az), np.radians(el)
    d = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
    p.camera.focal_point = c
    p.camera.position = c + d * r * 3.6
    p.camera.up = (0, 1, 0)
    p.camera.view_angle = 30


def save(p, path):
    img = p.screenshot(transparent_background=True, return_img=True)
    p.close()
    im = Image.fromarray(img)
    im.save(path, "WEBP", quality=88, method=6)
    print(f"  {os.path.basename(path)}: {os.path.getsize(path) / 1e3:.0f} kB")


def texture(img, size=2048):
    im = img.convert("RGB")
    if im.width > size:
        im = im.resize((size, size), Image.LANCZOS)
    return pv.Texture(np.asarray(im))


def edge_opacity(a, faces):
    """The same strength on both pictures, so the original's dense triangle soup and the result's
    quad flow compare fairly (--edge-opacity to change it)."""
    return a.edge_opacity if a.edge_opacity is not None else 0.3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("source")
    ap.add_argument("result")
    ap.add_argument("--azimuth", type=float, default=35)
    ap.add_argument("--elevation", type=float, default=20)
    ap.add_argument("--edge", default="#ff3fd0", help="edge colour")
    ap.add_argument("--no-source-edges", action="store_true", help="the original without its triangle wireframe")
    ap.add_argument("--edge-opacity", type=float, default=None,
                    help="wireframe opacity on both pictures (default 0.3)")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)

    # every file is read before the first render: the FBX reader can crash once VTK has rendered
    result_model = segs = None
    if os.path.isfile(a.result):
        result_model = load_model(a.result)
        if a.result.lower().endswith(".fbx"):
            segs = fbx_polygon_lines(a.result)
    if a.source.lower().endswith(".fbx"):
        v, f, uv, n, base, (wv, wf) = load_model(a.source)
    else:
        m = trimesh.load(a.source, force="mesh", process=False)
        v, f = np.asarray(m.vertices, np.float64), np.asarray(m.faces)
        uv = np.asarray(m.visual.uv, np.float64)
        uv = np.stack([uv[:, 0], uv[:, 1]], 1)
        mat = m.visual.material
        base = getattr(mat, "baseColorTexture", None) or getattr(mat, "image", None)
        n = smooth_normals(v, f)
        wv, wf = v, f
    lo, hi = v.min(0), v.max(0)

    p = plotter()
    p.add_mesh(poly(v, f, uv, n), texture=texture(base), smooth_shading=True,
               specular=0.15, ambient=0.25, diffuse=0.85)
    if not a.no_source_edges:                   # the original's own triangle flow
        e = np.unique(np.sort(np.concatenate([wf[:, [0, 1]], wf[:, [1, 2]], wf[:, [2, 0]]]), axis=1), axis=0)
        lines = pv.PolyData(np.asarray(wv, np.float32))
        lines.lines = np.hstack([np.full((len(e), 1), 2), e]).astype(np.int64)
        p.add_mesh(lines, color=a.edge, line_width=1.0, opacity=edge_opacity(a, len(wf)))
    camera(p, lo, hi, a.azimuth, a.elevation)
    save(p, os.path.join(OUT, f"{a.id}-original.webp"))

    if result_model is not None:                 # an exported model file
        rv, rf, ruv, rn, rimg, _welded = result_model
        p = plotter()
        p.add_mesh(poly(rv, rf, ruv, rn), texture=texture(rimg), smooth_shading=True,
                   specular=0.15, ambient=0.25, diffuse=0.85)
        if segs is not None:
            lines = pv.PolyData(segs.reshape(-1, 3).astype(np.float32))
            lines.lines = np.hstack([np.full((len(segs), 1), 2),
                                     np.arange(2 * len(segs)).reshape(-1, 2)]).astype(np.int64)
            p.add_mesh(lines, color=a.edge, line_width=1.0, opacity=edge_opacity(a, len(segs) / 2))
        camera(p, lo, hi, a.azimuth, a.elevation)
        save(p, os.path.join(OUT, f"{a.id}-result.webp"))
        return

    stem = max((fn for fn in os.listdir(a.result) if fn.endswith("_geometry.npz")),
               key=lambda fn: os.path.getmtime(os.path.join(a.result, fn)))[:-len("_geometry.npz")]
    g = np.load(os.path.join(a.result, stem + "_geometry.npz"))
    p = plotter()
    p.add_mesh(poly(g["render_vertices"], g["render_tris"], g["render_uvs"], g["render_normals"]),
               texture=texture(Image.open(os.path.join(a.result, stem + "_basecolor.png"))), smooth_shading=True,
               specular=0.15, ambient=0.25, diffuse=0.85)
    lv = g["low_vertices"]
    e = quad_edges(g["low_faces"])
    lines = pv.PolyData(lv.astype(np.float32))
    lines.lines = np.hstack([np.full((len(e), 1), 2), e]).astype(np.int64)
    p.add_mesh(lines, color=a.edge, line_width=1.0, opacity=edge_opacity(a, len(g["low_faces"])))
    camera(p, lo, hi, a.azimuth, a.elevation)
    save(p, os.path.join(OUT, f"{a.id}-result.webp"))


if __name__ == "__main__":
    main()
