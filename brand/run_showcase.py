"""Optimize every showcase model and export its web 3D files.

    python website/brand/run_showcase.py [work_dir] [--only id,id]

For each model in showcase_jobs.json: runs Quadsmith 3D (meshopt) at the given face count with
1024 textures, then writes website/assets/3d/showcase/<id>_before.glb (AI models, "before":
"textured": the generator's own mesh and texture, slimmed for the web; scans: the source reduced,
with its colours per vertex) and <id>_after.glb (the result: textured surface + quad edges), and
collects the stats into website/assets/3d/showcase/showcase.json.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(os.path.dirname(HERE), "assets", "3d", "showcase")
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import make_web_models as web  # noqa: E402


def src_path(p):
    p = os.path.expanduser(p)
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def main(argv):
    work = argv[0] if argv and not argv[0].startswith("--") else os.path.join(ROOT, "build", "showcase_work")
    only = set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None
    jobs = json.load(open(os.path.join(HERE, "showcase_jobs.json"), encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    manifest_path = os.path.join(OUT, "showcase.json")
    manifest = json.load(open(manifest_path)) if os.path.isfile(manifest_path) else {}
    py = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
    for cat in jobs["categories"]:
        for m in cat["models"]:
            if only and m["id"] not in only:
                continue
            src = src_path(m["src"])
            rdir = os.path.join(work, m["id"])
            t0 = time.time()
            print(f"== {cat['id']}/{m['id']}: {os.path.basename(src)} -> {m['faces']} faces", flush=True)
            r = subprocess.run([py, "-m", "meshopt", src, "--faces", str(m["faces"]), "--texture-size", "1024",
                                "--no-fbx", "--no-obj", "-o", rdir] + m.get("args", []), cwd=ROOT, capture_output=True, text=True,
                               encoding="utf-8", errors="replace")
            tail = [ln for ln in r.stdout.splitlines() if "Done in" in ln or "accepted" in ln]
            print("   " + (tail[-1].strip() if tail else f"FAILED ({r.returncode}) " + r.stderr[-300:]), flush=True)
            if r.returncode != 0:
                continue
            try:
                if m.get("before") == "textured":     # AI models: their own mesh and texture
                    before = web.textured_glb(src, os.path.join(OUT, f"{m['id']}_before.glb"))
                else:                                  # scans: reduced, colours per vertex
                    before = web.scan_glb(src, os.path.join(OUT, f"{m['id']}_before.glb"), target=70_000)
                after = web.result_glb(rdir, os.path.join(OUT, f"{m['id']}_after.glb"))
            except Exception as e:  # noqa: BLE001
                print("   export failed:", e, flush=True)
                continue
            manifest[m["id"]] = {"category": cat["id"], "title": m["title"], "kind": m["kind"],
                                 "source_triangles": before["triangles"], **after,
                                 "seconds_total": (after.get("seconds") or {}).get("total")}
            json.dump(manifest, open(manifest_path, "w"), indent=1)
            print(f"   exported in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
