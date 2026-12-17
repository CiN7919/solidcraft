"""#33921 images: for each case, SolidCraft's status area (the same crop on both builds) on top, and
every slicer window that was open after the two sends below it, side by side. One PNG per case."""
import pathlib
from PIL import Image, ImageDraw, ImageFont

OUT = pathlib.Path("out")
DST = pathlib.Path("media"); DST.mkdir(exist_ok=True)
CROP = (1900, 2160 - 400, 3840, 2160 - 100)  # SolidCraft's toast area, the same on every build
W = 1940
font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 34)
for case in sorted(OUT.iterdir()):
    sc = Image.open(case / "solidcraft.png").convert("RGB").crop(CROP)
    wins = [Image.open(p).convert("RGB") for p in sorted(case.glob("slicer_*.png"))]
    n = len(wins); gap = 20
    tw = (W - gap * (n - 1)) // n
    thumbs = [w.resize((tw, round(w.height * tw / w.width)), Image.LANCZOS) for w in wins]
    th = max(t.height for t in thumbs)
    label_h = 60
    img = Image.new("RGB", (W, sc.height + label_h * 2 + th + 20), (24, 26, 32))
    d = ImageDraw.Draw(img)
    d.text((10, 10), "SolidCraft after the second send", fill=(230, 230, 230), font=font)
    img.paste(sc, (0, label_h))
    y = label_h + sc.height + 10
    d.text((10, y + 8), f"Slicer windows open: {n}", fill=(230, 230, 230), font=font)
    x = 0
    for t in thumbs:
        img.paste(t, (x, y + label_h)); x += tw + gap
    img.save(DST / f"{case.name}.png", optimize=True)
    print(case.name, img.size, n)
