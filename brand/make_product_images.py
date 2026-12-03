"""Product images for the 5 Dodo subscription plans: the cube mark, the name and the plan length.

usage: python website/brand/make_product_images.py      (writes website/brand/products/*.png)
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "products")
PLANS = [("monthly", "Monthly", ""), ("3-months", "3 Months", ""), ("6-months", "6 Months", ""),
         ("1-year", "1 Year", "BEST VALUE"), ("2-years", "2 Years", "")]
S = 1024
FONT_DIR = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def background():
    img = Image.new("RGB", (S, S))
    top, bottom = (29, 34, 43), (18, 21, 27)
    d = ImageDraw.Draw(img)
    for y in range(S):
        t = y / (S - 1)
        d.line([(0, y), (S, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    # a soft ember glow behind the cube
    glow = Image.new("L", (S, S), 0)
    ImageDraw.Draw(glow).ellipse([S * 0.18, S * 0.02, S * 0.82, S * 0.62], fill=70)
    from PIL import ImageFilter
    glow = glow.filter(ImageFilter.GaussianBlur(S * 0.09))
    img.paste(Image.new("RGB", (S, S), (255, 122, 26)), (0, 0), glow)
    return img


def centred(d, y, text, f, fill):
    w = d.textlength(text, font=f)
    d.text(((S - w) / 2, y), text, font=f, fill=fill)


def main():
    os.makedirs(OUT, exist_ok=True)
    import sys

    sys.path.insert(0, HERE)
    import make_brand            # the cube mark itself, without the app-icon tile

    cube = make_brand.render(make_brand.cube_svg(1024, tile=False), 560)
    for key, label, badge in PLANS:
        img = background().convert("RGBA")
        img.alpha_composite(cube, ((S - 560) // 2, 70))
        d = ImageDraw.Draw(img)
        name_f = font("segoeuib.ttf", 92)
        w1 = d.textlength("Quadsmith ", font=name_f)
        w2 = d.textlength("3D", font=name_f)
        x = (S - w1 - w2) / 2
        d.text((x, 650), "Quadsmith ", font=name_f, fill=(242, 244, 248))
        d.text((x + w1, 650), "3D", font=name_f, fill=(255, 122, 26))
        centred(d, 780, label, font("seguisb.ttf", 76), (255, 197, 107))
        if badge:
            bf = font("segoeuib.ttf", 34)
            bw = d.textlength(badge, font=bf) + 48
            d.rounded_rectangle([(S - bw) / 2, 888, (S + bw) / 2, 940], radius=26, fill=(255, 122, 26))
            centred(d, 893, badge, bf, (18, 21, 27))
        path = os.path.join(OUT, f"quadsmith-3d-{key}.png")
        img.convert("RGB").save(path, optimize=True)
        print(path, os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    main()
