"""Quadsmith 3D brand kit: logo mark (SVG + PNG sizes), app icon (.ico), wordmark, social card.

The mark is an isometric cube built from clean quads. The ember-lit top face stands for the
forge ("smith"), the even grid for the quad topology the tool produces.

usage: python website/brand/make_brand.py      (needs PySide6, Pillow)
"""
import io
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")

EMBER = ("#FFC56B", "#FF7A1A")     # top face, light -> dark
STEEL = ("#6E7F99", "#46536A")     # left face
SHADOW = ("#343D4D", "#252C38")    # right face
TILE = ("#1D222B", "#12151B")      # app-icon background
SPARK = "#FFD58A"


def cube_svg(size=256, grid=4, tile=True, spark=False) -> str:
    """The mark as SVG. grid = quads per face edge (2 reads better at 16-32 px)."""
    c = size / 2
    a = size * (0.33 if tile else 0.42)            # cube edge (centre to corner)
    cy = c + size * 0.035
    k = math.cos(math.pi / 6)
    T, B = (c, cy - a), (c, cy + a)
    UR, LR = (c + a * k, cy - a / 2), (c + a * k, cy + a / 2)
    UL, LL = (c - a * k, cy - a / 2), (c - a * k, cy + a / 2)
    C = (c, cy)

    def pts(*p):
        return " ".join(f"{x:.2f},{y:.2f}" for x, y in p)

    def lerp(p, q, t):
        return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

    def grid_lines(p0, p1, p2, p3, colour, width, n, both=True):
        """Quad face p0-p1-p2-p3 split n times; both=False draws only the loops running along p0-p1."""
        out = []
        for i in range(1, n):
            t = i / n
            pairs = [(lerp(p0, p3, t), lerp(p1, p2, t))]
            if both:
                pairs.append((lerp(p0, p1, t), lerp(p3, p2, t)))
            for a_, b_ in pairs:
                out.append(f'<line x1="{a_[0]:.2f}" y1="{a_[1]:.2f}" x2="{b_[0]:.2f}" y2="{b_[1]:.2f}" '
                           f'stroke="{colour}" stroke-width="{width:.2f}" stroke-linecap="round"/>')
        return "\n    ".join(out)

    lw = size * (0.011 if grid >= 4 else 0.02)
    edge = size * 0.016
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">',
             "  <defs>",
             f'    <linearGradient id="top" x1="0" y1="0" x2="0.3" y2="1"><stop offset="0" stop-color="{EMBER[0]}"/>'
             f'<stop offset="1" stop-color="{EMBER[1]}"/></linearGradient>',
             f'    <linearGradient id="left" x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stop-color="{STEEL[0]}"/>'
             f'<stop offset="1" stop-color="{STEEL[1]}"/></linearGradient>',
             f'    <linearGradient id="right" x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stop-color="{SHADOW[0]}"/>'
             f'<stop offset="1" stop-color="{SHADOW[1]}"/></linearGradient>',
             f'    <linearGradient id="tile" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TILE[0]}"/>'
             f'<stop offset="1" stop-color="{TILE[1]}"/></linearGradient>',
             f'    <radialGradient id="glow" cx="0.5" cy="0.32" r="0.5"><stop offset="0" stop-color="#FF8A2A" stop-opacity="0.28"/>'
             f'<stop offset="1" stop-color="#FF8A2A" stop-opacity="0"/></radialGradient>',
             "  </defs>"]
    if tile:
        r = size * 0.22
        parts += [f'  <rect x="{size*0.03:.2f}" y="{size*0.03:.2f}" width="{size*0.94:.2f}" height="{size*0.94:.2f}" '
                  f'rx="{r:.2f}" fill="url(#tile)"/>',
                  f'  <rect x="{size*0.03:.2f}" y="{size*0.03:.2f}" width="{size*0.94:.2f}" height="{size*0.94:.2f}" '
                  f'rx="{r:.2f}" fill="url(#glow)"/>',
                  f'  <rect x="{size*0.035:.2f}" y="{size*0.035:.2f}" width="{size*0.93:.2f}" height="{size*0.93:.2f}" '
                  f'rx="{r:.2f}" fill="none" stroke="#FFFFFF" stroke-opacity="0.08" stroke-width="{size*0.008:.2f}"/>']
    parts += ["  <g stroke-linejoin=\"round\">",
              f'    <polygon points="{pts(UL, C, B, LL)}" fill="url(#left)"/>',
              f'    <polygon points="{pts(C, UR, LR, B)}" fill="url(#right)"/>',
              f'    <polygon points="{pts(T, UR, C, UL)}" fill="url(#top)"/>',
              "    " + grid_lines(UL, C, B, LL, "#C9D3E3", lw * 0.9, grid - 1, both=False).replace("/>", ' stroke-opacity="0.35"/>'),
              "    " + grid_lines(C, UR, LR, B, "#9AA6B8", lw * 0.9, grid - 1, both=False).replace("/>", ' stroke-opacity="0.25"/>'),
              "    " + grid_lines(T, UR, C, UL, "#7A3200", lw, grid).replace("/>", ' stroke-opacity="0.45"/>'),
              f'    <polygon points="{pts(T, UR, LR, B, LL, UL)}" fill="none" stroke="#0B0D11" stroke-opacity="0.55" '
              f'stroke-width="{edge:.2f}"/>',
              f'    <polyline points="{pts(UL, C, UR)}" fill="none" stroke="#FFE2B0" stroke-opacity="0.85" '
              f'stroke-width="{edge*0.8:.2f}" stroke-linecap="round"/>',
              f'    <line x1="{C[0]:.2f}" y1="{C[1]:.2f}" x2="{B[0]:.2f}" y2="{B[1]:.2f}" stroke="#0B0D11" '
              f'stroke-opacity="0.35" stroke-width="{edge*0.7:.2f}"/>',
              "  </g>"]
    if spark:
        sx, sy, s = c + a * 0.98, cy - a * 0.98, size * (0.075 if tile else 0.09)
        q = s * 0.22
        star = pts((sx, sy - s), (sx + q, sy - q), (sx + s, sy), (sx + q, sy + q),
                   (sx, sy + s), (sx - q, sy + q), (sx - s, sy), (sx - q, sy - q))
        parts.append(f'  <polygon points="{star}" fill="{SPARK}"/>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _app():
    from PySide6 import QtGui

    app = QtGui.QGuiApplication.instance() or QtGui.QGuiApplication([])
    if not getattr(_app, "fonts", False):
        for f in ("segoeui.ttf", "segoeuib.ttf", "seguisb.ttf"):
            QtGui.QFontDatabase.addApplicationFont(os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", f))
        _app.fonts = True
    return app


def render(svg: str, px: int):
    from PIL import Image
    from PySide6 import QtCore, QtGui, QtSvg

    _app()
    r = QtSvg.QSvgRenderer(QtCore.QByteArray(svg.encode()))
    img = QtGui.QImage(px, px, QtGui.QImage.Format_ARGB32)
    img.fill(QtCore.Qt.transparent)
    p = QtGui.QPainter(img)
    p.setRenderHint(QtGui.QPainter.Antialiasing)
    r.render(p)
    p.end()
    buf = QtCore.QBuffer()
    buf.open(QtCore.QIODevice.WriteOnly)
    img.save(buf, "PNG")
    return Image.open(io.BytesIO(bytes(buf.data()))).convert("RGBA")


def wordmark(height=160, dark_bg=True):
    """Mark + 'Quadsmith 3D' as a PNG (text drawn with an installed font)."""
    from PIL import Image
    from PySide6 import QtCore, QtGui

    _app()
    mark = render(cube_svg(512, 4, tile=False), height)
    font = QtGui.QFont("Segoe UI", 1)
    font.setPixelSize(int(height * 0.48))
    font.setWeight(QtGui.QFont.Bold)
    fm = QtGui.QFontMetrics(font)
    t1, t2 = "Quadsmith", " 3D"
    w = height + int(height * 0.18) + fm.horizontalAdvance(t1 + t2) + int(height * 0.1)
    img = QtGui.QImage(w, height, QtGui.QImage.Format_ARGB32)
    img.fill(QtCore.Qt.transparent)
    p = QtGui.QPainter(img)
    p.setRenderHint(QtGui.QPainter.TextAntialiasing)
    p.setFont(font)
    x = height + int(height * 0.18)
    base = int(height / 2 + fm.capHeight() / 2)
    p.setPen(QtGui.QColor("#F3F5F8" if dark_bg else "#151820"))
    p.drawText(x, base, t1)
    p.setPen(QtGui.QColor(EMBER[1]))
    p.drawText(x + fm.horizontalAdvance(t1), base, t2)
    p.end()
    buf = QtCore.QBuffer()
    buf.open(QtCore.QIODevice.WriteOnly)
    img.save(buf, "PNG")
    out = Image.open(io.BytesIO(bytes(buf.data()))).convert("RGBA")
    out.alpha_composite(mark, (0, 0))
    return out


def main():
    from PIL import Image

    os.makedirs(ASSETS, exist_ok=True)
    big = cube_svg(256, 4, tile=True)
    small = cube_svg(256, 2, tile=True)
    flat = cube_svg(256, 4, tile=False)
    for name, svg in (("logo.svg", big), ("logo-small.svg", small), ("mark.svg", flat)):
        open(os.path.join(HERE, name), "w", encoding="utf-8").write(svg)
    open(os.path.join(ASSETS, "favicon.svg"), "w", encoding="utf-8").write(small)
    open(os.path.join(ASSETS, "mark.svg"), "w", encoding="utf-8").write(flat)

    sizes = {}
    for px in (16, 24, 32, 48, 64, 128, 180, 256, 512, 1024):
        sizes[px] = render(small if px <= 32 else big, px)
        sizes[px].save(os.path.join(HERE, f"icon-{px}.png"))
    sizes[180].save(os.path.join(ASSETS, "apple-touch-icon.png"))
    sizes[32].save(os.path.join(ASSETS, "favicon-32.png"))
    sizes[256].save(os.path.join(HERE, "icon.ico"), sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)],
                    append_images=[sizes[s] for s in (16, 24, 32, 48, 64, 128)])

    for dark in (True, False):
        wm = wordmark(160, dark)
        wm.save(os.path.join(HERE, f"wordmark-{'dark' if dark else 'light'}-bg.png"))

    # social preview card (GitHub: Settings > Social preview, 1280x640)
    card = Image.new("RGBA", (1280, 640), TILE[1])
    from PIL import ImageDraw
    d = ImageDraw.Draw(card)
    for y in range(640):
        t = y / 639
        col = tuple(int(int(TILE[0][i:i + 2], 16) * (1 - t) + int(TILE[1][i:i + 2], 16) * t) for i in (1, 3, 5))
        d.line([(0, y), (1280, y)], fill=col)
    wm = wordmark(190, True)
    card.alpha_composite(wm, ((1280 - wm.width) // 2, 170))
    from PySide6 import QtGui
    font = QtGui.QFont("Segoe UI", 1)
    tag = "Dense AI models and scans  →  clean game-ready quads"
    tw = _text(tag, 40, "#AEB6C4")
    card.alpha_composite(tw, ((1280 - tw.width) // 2, 410))
    card.convert("RGB").save(os.path.join(ASSETS, "social-card.png"))
    print("brand kit written to", HERE, "and", ASSETS)


def _text(text, px, colour):
    from PIL import Image
    from PySide6 import QtCore, QtGui

    _app()
    font = QtGui.QFont("Segoe UI", 1)
    font.setPixelSize(px)
    fm = QtGui.QFontMetrics(font)
    img = QtGui.QImage(fm.horizontalAdvance(text) + 8, int(px * 1.5), QtGui.QImage.Format_ARGB32)
    img.fill(QtCore.Qt.transparent)
    p = QtGui.QPainter(img)
    p.setRenderHint(QtGui.QPainter.TextAntialiasing)
    p.setFont(font)
    p.setPen(QtGui.QColor(colour))
    p.drawText(4, int(px * 1.1), text)
    p.end()
    buf = QtCore.QBuffer()
    buf.open(QtCore.QIODevice.WriteOnly)
    img.save(buf, "PNG")
    return Image.open(io.BytesIO(bytes(buf.data()))).convert("RGBA")


if __name__ == "__main__":
    main()
