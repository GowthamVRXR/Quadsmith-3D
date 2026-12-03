<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/wordmark-dark-bg.png">
    <img src="brand/wordmark-light-bg.png" alt="Quadsmith 3D" height="80">
  </picture>
</p>

<p align="center"><b>Turn dense AI-generated models and 3D scans into clean, game-ready quad meshes, with every texture baked back on.</b></p>

<p align="center">
  <a href="https://gowthamvrxr.github.io/Quadsmith-3D/">Website</a> &middot;
  <a href="https://gowthamvrxr.github.io/Quadsmith-3D/guide.html">User guide</a> &middot;
  <a href="https://gowthamvrxr.github.io/Quadsmith-3D/#pricing">Pricing</a> &middot;
  <a href="https://github.com/GowthamVRXR/Quadsmith-3D/releases/latest">Download</a> &middot;
  <a href="https://github.com/GowthamVRXR/Quadsmith-3D/issues">Report a problem</a>
</p>

<p align="center"><img src="assets/img/chair-topology.webp" alt="A scanned chair rebuilt as 14,576 clean quads" width="560"></p>

## What it does

- **Clean quad retopology** that follows the shape, with automatic quality checks
- **Full PBR bake:** base colour, normal, roughness, metallic, AO, emissive and height, plus de-lighting
- **LODs, convex collision, UVs and lightmap UVs**
- **Exports** to GLB, glTF, FBX, OBJ and STL, with packs for Unity, Unreal, Godot, Roblox, Blender, Maya, Substance 3D Painter and more
- **Plugins** for Blender, Maya, Unity and Unreal, AI generator integrations, a command line and an MCP server
- **Runs locally** on Windows 10/11. Your models are never uploaded.

Unlimited optimizations on every subscription plan, with a 7-day free trial.

## This repository

This repository hosts the Quadsmith 3D website (GitHub Pages), the brand assets and the release downloads. The application source is not published here.

| Path | Contents |
|---|---|
| `_src/` | Page sources: `layout.html` and `pages/*.html` |
| `site.json` | Product details, prices and links used by every page |
| `build_site.py` | Builds the `.html` pages from `_src/` and `site.json`: `python build_site.py` |
| `assets/` | Stylesheet, script, images and favicons used by the site |
| `brand/` | Logo (SVG), app icons (PNG, ICO), wordmarks and `make_brand.py`, which regenerates them |
| `third-party-notices.txt` | Licences of the open-source components in the app |

To publish: edit `_src/` or `site.json`, run `python build_site.py`, commit, and push to `main`. GitHub Pages serves the site from the root of `main`.

## Support

Read the [support page](https://gowthamvrxr.github.io/Quadsmith-3D/support.html), or [open an issue](https://github.com/GowthamVRXR/Quadsmith-3D/issues) for bugs and feature requests. Please never post your licence key in an issue.

&copy; Quadsmith 3D. All rights reserved. See the [terms](https://gowthamvrxr.github.io/Quadsmith-3D/terms.html).
