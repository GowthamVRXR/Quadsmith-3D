"""Hub card images: the first models of each industry rendered from their real results.

    python website/brand/make_show_thumbs.py
"""
import json
import os

import numpy as np
import pyvista as pv
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
SHOW = os.path.join(SITE, "assets", "3d", "showcase")
CARDS = {"games": ["viking", "mech", "tank"], "industry": ["engine", "warehouse", "chair"],
         "xr": ["sofa", "chair"], "vfx": ["island", "ruin"], "render": ["city", "house", "sofa"]}


def render(glb, size=(900, 700)):
    p = pv.Plotter(off_screen=True, window_size=size)
    p.import_gltf(glb)
    for name, actor in list(p.renderer.actors.items()):      # cards show the surface only, not the edges
        try:
            data = actor.GetMapper().GetInput()
            if data is not None and data.GetNumberOfPolys() == 0 and data.GetNumberOfLines() > 0:
                p.remove_actor(actor)
        except Exception:
            pass
    p.enable_anti_aliasing("ssaa")
    p.camera_position = "xy"
    p.camera.Azimuth(35)
    p.camera.Elevation(18)
    p.reset_camera()
    p.camera.Zoom(1.25)
    img = p.screenshot(None, transparent_background=True, return_img=True)
    p.close()
    return Image.fromarray(img)


def main():
    have = json.load(open(os.path.join(SHOW, "showcase.json")))
    for cat, ids in CARDS.items():
        ids = [i for i in ids if i in have]
        if not ids:
            continue
        W, H = 1200, 800
        card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        # main model large on the right, the others smaller behind it
        spots = [((360, 60), (840, 680)), ((-60, 260), (560, 440)), ((150, 420), (480, 380))]
        for k, mid in reversed(list(enumerate(ids[:3]))):
            (x, y), (w, h) = spots[k]
            im = render(os.path.join(SHOW, f"{mid}_after.glb"), (w, h))
            card.alpha_composite(im, (x, y))
        card.save(os.path.join(SITE, "assets", "img", f"show-{cat}.webp"), quality=86, method=6)
        print("card", cat, ids)


if __name__ == "__main__":
    main()
