"""Writes the five industry showcase pages (_src/pages/for-*.html) from the content below.
Run it after editing the copy, then run build_site.py."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))

INDUSTRIES = [
    {
        "id": "games", "name": "Games", "models": "tank2", "images": True,
        "title": "Quadsmith 3D for game developers",
        "desc": "Turn AI-generated characters, vehicles and props into game-ready quad meshes with PBR textures, LODs and collision for Unity, Unreal and Godot.",
        "tag": "Game development",
        "h1": "From prompt to <em>playable</em> in under a minute.",
        "lead": "AI generators give you characters, mechs and vehicles with half a million triangles each. Quadsmith 3D turns them into assets that hold 60 fps: clean quads, every texture baked on, LODs and colliders included.",
        "why": [
            ("Hold your frame rate", "Every model comes in at your budget, with LOD chains in one file so distant copies cost almost nothing."),
            ("Colliders done for you", "Convex collision hulls named the way Unity and Unreal expect, so physics works the moment you drop the asset in."),
            ("Batch a whole level", "Point the command line at a folder of generations and come back to a folder of finished, consistently named assets."),
        ],
        "recipe": [
            ("Preset", "<b>Character</b> 15k for heroes, <b>Prop</b> 3k for scenery, <b>Mobile</b> 1.5k for phones"),
            ("LODs", "3 levels, each about half the previous"),
            ("Collision", "<b>Parts</b> for characters and vehicles, <b>Hull</b> for simple props"),
            ("Export", "Unity URP / HDRP, Unreal Engine, Godot 4 or Roblox pack"),
        ],
    },
    {
        "id": "industry", "name": "Industry", "models": "drill", "images": True,
        "title": "Quadsmith 3D for industry, manufacturing and AEC",
        "desc": "Turn industrial 3D scans, CAD exports and building models into light, accurate meshes for digital twins, training, configurators and documentation.",
        "tag": "Industry and engineering",
        "h1": "Scans and CAD, <em>light enough</em> to use anywhere.",
        "lead": "A scanned engine block can be millions of triangles. Quadsmith 3D reduces it for digital twins, training simulators, product configurators and documentation, and tells you exactly how far the result is from the original.",
        "why": [
            ("Measured accuracy", "Every result reports its deviation from the scan as a percentage of the model's size, plus a heat map in the app."),
            ("Hollow buildings handled", "Generated buildings without floors or inner walls are sealed automatically, so the result is an even quad grid over what you can actually see."),
            ("Runs offline, stays private", "Confidential parts and client buildings never leave the workstation. No uploads, no cloud account."),
        ],
        "recipe": [
            ("Input", "Scans as PLY, OBJ or FBX; CAD as <b>STEP</b> or <b>IGES</b> straight from SOLIDWORKS, CATIA, Creo, NX or Inventor"),
            ("Engine", "<b>Auto</b> for scans and buildings; <b>Adaptive</b> for very light background buildings"),
            ("Faces", "10k-30k for digital twins, 3k-8k for web configurators"),
            ("Extras", "Lightmap UVs for baked lighting, camera culling to drop faces nobody sees"),
            ("Export", "FBX or glTF for Unity / Unreal, GLB for web viewers, STL or 3MF for printing"),
        ],
    },
    {
        "id": "xr", "name": "XR & AR", "models": "sofa2", "images": True,
        "title": "Quadsmith 3D for XR, AR and the web",
        "desc": "Make 3D models light enough for Quest, Vision Pro, phones and web AR: tight polygon budgets, compact textures and clean shading.",
        "tag": "XR, AR and web 3D",
        "h1": "Budgets so tight, <em>it still feels real.</em>",
        "lead": "Headsets and phones render everything twice and at high frame rates. Quadsmith 3D takes 1.5 million-triangle products down to a few thousand faces, with the detail moved into the normal map so it still looks right up close.",
        "why": [
            ("Hit headset budgets", "Pick the face count per object and keep your scene inside Quest and mobile limits without losing the silhouette."),
            ("Ready for web AR", "One GLB with every texture inside, for model-viewer, Sketchfab, AR Quick Look pipelines and product pages."),
            ("Catalogues at scale", "Batch hundreds of products with the same budget and naming, from scans, CAD or AI generations."),
        ],
        "recipe": [
            ("Preset", "<b>Mobile</b> 1.5k for small items, 3k-6k for hero products"),
            ("Textures", "1024 for phones and headsets, 2048 for close-up products"),
            ("Extras", "Remove bottom faces for objects on the floor, de-lighting for scanned products"),
            ("Export", "GLB for the web and AR, Unity URP or Unreal for headset apps"),
        ],
    },
    {
        "id": "vfx", "name": "VFX & Film", "models": "robot", "images": True,
        "title": "Quadsmith 3D for VFX, film and animation",
        "desc": "Clean quad base meshes from AI concepts and scans for set dressing, previs, crowds and environments, ready for Maya, Houdini and ZBrush.",
        "tag": "VFX, film and animation",
        "h1": "Concepts to set dressing, <em>overnight.</em>",
        "lead": "AI concept models and photogrammetry are fast to make and painful to use. Quadsmith 3D gives you clean, subdividable quad meshes with baked maps, ready for set dressing, previs, crowds and environment work.",
        "why": [
            ("Subdivision-ready quads", "Even quads with loops that follow the form, so meshes subdivide cleanly and take sculpting and displacement."),
            ("Heavy environments, tamed", "Multi-million-triangle terrains and ruins come down to a size your layout and lighting tools stay fast with."),
            ("Fits the pipeline", "OBJ and FBX with quads for Maya, Houdini and ZBrush, plus a command line for render-farm style batch jobs."),
        ],
        "recipe": [
            ("Preset", "<b>Hero</b> 30k for close-ups, <b>Environment</b> 10k for set dressing"),
            ("Textures", "4096 or 8192 with supersampling for film-resolution detail"),
            ("Extras", "Height map for displacement, symmetry for costumes and creatures"),
            ("Export", "Maya (Arnold), Houdini, ZBrush or Blender pack, OBJ with quads"),
        ],
    },
    {
        "id": "render", "name": "Render & Archviz", "models": "sculpture", "images": True,
        "title": "Quadsmith 3D for rendering, archviz and product visualization",
        "desc": "Fill scenes with AI-generated and scanned buildings, props and products that render fast and look right, for archviz, product shots and marketing.",
        "tag": "Rendering and archviz",
        "h1": "Fill the scene. <em>Keep the render fast.</em>",
        "lead": "Dozens of million-triangle AI models will bring any renderer to its knees. Quadsmith 3D keeps their look with a fraction of the geometry, so scenes stay interactive and frames render in minutes, not hours.",
        "why": [
            ("Same look, lighter scene", "Detail moves into normal and height maps, so close-up renders keep the texture while the scene loads in seconds."),
            ("Clean materials", "Base colour, roughness, metallic and AO baked to proper PBR maps, with baked-in lighting removed from AI textures."),
            ("Works with your renderer", "Packs for Blender, 3ds Max, Cinema 4D, Marmoset Toolbag and Unreal for real-time archviz."),
        ],
        "recipe": [
            ("Preset", "<b>Hero</b> for foreground models, <b>Environment</b> for background buildings"),
            ("Engine", "<b>Adaptive</b> keeps facades flat with few faces"),
            ("Extras", "De-lighting for AI textures, lightmap UVs for Unreal archviz"),
            ("Export", "Blender, 3ds Max, Cinema 4D or Unreal pack"),
        ],
    },
]

PAGE = """<!-- title: {title} | description: {desc} | theme: {id} | nav: showcase -->
<link rel="stylesheet" href="assets/showcase.css">
<script type="importmap">
{{ "imports": {{
  "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
}} }}
</script>
<section class="sc-hero">
  <div class="wrap">
    <span class="sc-tag">{tag}</span>
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
    <div class="btns"><a class="btn" href="index.html#pricing">Start {{{{trial_days}}}}-day free trial</a><a class="btn ghost" href="#models">Explore the models</a></div>
    <nav class="ind-nav" aria-label="Industries">{nav}</nav>
  </div>
</section>

<section id="models" style="padding-top:20px">
  <div class="wrap">
{viewer}        <dl class="sc-stats">
          <div><dt>Original</dt><dd class="st-src">-</dd></div>
          <div><dt>Result faces</dt><dd class="st-faces accent">-</dd></div>
          <div><dt>Quads</dt><dd class="st-quads">-</dd></div>
          <div><dt>Avg. deviation</dt><dd class="st-dev">-</dd></div>
          <div><dt>Time</dt><dd class="st-time">-</dd></div>
        </dl>
        <p class="sc-note">{note} Deviation is the average distance from the original surface as a percentage of the model's size.</p>
      </div>
    </div>
  </div>
</section>

<section class="alt">
  <div class="wrap">
    <div class="head"><h2>Why {name_lower} teams use it</h2></div>
    <div class="why">{why}</div>
  </div>
</section>

<section>
  <div class="wrap" style="max-width:900px">
    <div class="head"><h2>Recommended settings</h2><p>A good starting point. Every option can be changed per model.</p></div>
    <table class="recipe">{recipe}</table>
  </div>
</section>

<section class="sc-cta alt">
  <div class="wrap">
    <h2>Try it on your own models.</h2>
    <p class="lead" style="margin:0 auto 6px">Every feature, unlimited optimizations, free for {{{{trial_days}}}} days.</p>
    <div class="btns"><a class="btn" href="index.html#pricing">See plans</a><a class="btn ghost" href="showcase.html">All industries</a></div>
  </div>
</section>
<script type="module" src="assets/{script}"></script>
"""

# the interactive 3D compare (three.js) or, for "images": True, rendered pictures with a slider
# (pictures from brand/make_compare_images.py)
VIEWER_3D = """    <div class="sc" data-showcase="{models}">
      <div class="sc-tabs" role="group" aria-label="Models"></div>
      <div class="sc-main">
        <div class="stage is-split">
          <canvas aria-label="Interactive 3D comparison. Drag to rotate, drag the handle to compare."></canvas>
          <div class="split-labels"><span>Original</span><span>Quadsmith 3D</span></div>
          <div class="split-handle" tabindex="0" role="slider" aria-label="Compare original and result" aria-valuemin="5" aria-valuemax="95" aria-valuenow="50"></div>
          <div class="loading" aria-hidden="true"><span></span></div>
        </div>
        <div class="sc-bar">
          <div class="sc-modes" role="group" aria-label="View">
            <button data-v="split" aria-pressed="true">Compare</button>
            <button data-v="before" aria-pressed="false">Original</button>
            <button data-v="final" aria-pressed="false">Result</button>
            <button data-v="clay" aria-pressed="false">Topology</button>
          </div>
          <label class="sc-edges"><input type="checkbox" checked> Quad edges</label>
        </div>
"""
VIEWER_IMG = """    <div class="sc" data-showcase-img="{models}">
      <div class="sc-tabs" role="group" aria-label="Models"></div>
      <div class="sc-main">
        <div class="compare sc-compare" aria-label="Before and after comparison">
          <img src="assets/img/show/{first}-original.webp" alt="The original model" width="1400" height="1100">
          <img class="after" src="assets/img/show/{first}-result.webp" alt="The model rebuilt by Quadsmith 3D" width="1400" height="1100">
          <div class="handle"></div>
          <input type="range" min="0" max="100" value="50" aria-label="Drag to compare the original and the result">
          <span class="tag l">Original</span>
          <span class="tag r">Quadsmith 3D</span>
        </div>
"""
NOTE_3D = ("Real results, untouched: each model was optimized once with the face count shown, and its textures were reduced "
           "to 1024 pixels for this page. AI-generated originals are shown complete: every triangle, with the generator's "
           "own texture. Scans are shown reduced for the web, with their colours.")
NOTE_IMG = ("Real results, untouched: each model was optimized once with the face count shown. Both pictures are rendered "
            "from the same camera: on the left the generator's own model and texture, on the right the result with its "
            "baked texture and quad edges.")


def main():
    for ind in INDUSTRIES:
        nav = "".join(f'<a href="for-{o["id"]}.html"{" aria-current=\"page\"" if o is ind else ""}>{o["name"]}</a>'
                      for o in INDUSTRIES)
        why = "".join(f'<div class="card"><h3>{t}</h3><p>{d}</p></div>' for t, d in ind["why"])
        recipe = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in ind["recipe"])
        rest = {k: v for k, v in ind.items() if k not in ("why", "recipe", "images")}
        img = ind.get("images")
        rest["viewer"] = (VIEWER_IMG if img else VIEWER_3D).format(models=ind["models"], first=ind["models"].split(",")[0])
        rest["note"] = NOTE_IMG if img else NOTE_3D
        rest["script"] = "showcase-img.js" if img else "showcase3d.js"
        page = PAGE.format(nav=nav, why=why, recipe=recipe, name_lower=ind["name"].split(" ")[0].lower()
                           if ind["id"] != "xr" else "XR", **rest)
        with open(os.path.join(HERE, "pages", f"for-{ind['id']}.html"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(page)
        print("wrote", f"for-{ind['id']}.html")


if __name__ == "__main__":
    main()
