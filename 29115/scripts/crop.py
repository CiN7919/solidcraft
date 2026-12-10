# Crops each pair of 4K SolidCraft captures (<part>_shaped.png, <part>_compact.png) to the same
# 4:3 frame: the union of the mesh body in both (light grey pixels of the 3D view, with a margin).
import sys
from PIL import Image, ImageChops
X0, Y0, X1, Y1 = 420, 250, 3600, 1990  # the 3D view, without the browser, navigator and toolbar
def body(view):
    g = view.convert('L').point(lambda v: 255 if v > 95 else 0)
    return g.getbbox()
for part in ('plate', 'bracket', 'tray', 'stairs'):
    ims = [Image.open(f'png/{part}_{m}.png').convert('RGB') for m in ('shaped', 'compact')]
    views = [im.crop((X0, Y0, X1, Y1)) for im in ims]
    bs = [body(v) for v in views]
    x0, y0 = min(b[0] for b in bs) - 60, min(b[1] for b in bs) - 60
    x1, y1 = max(b[2] for b in bs) + 60, max(b[3] for b in bs) + 60
    w, h = x1 - x0, y1 - y0
    if w < h * 4 / 3: c = (x0 + x1) / 2; w = h * 4 / 3; x0, x1 = int(c - w / 2), int(c + w / 2)
    else: c = (y0 + y1) / 2; h = w * 3 / 4; y0, y1 = int(c - h / 2), int(c + h / 2)
    for m, v in zip(('shaped', 'compact'), views):
        bg = v.getpixel((5, 5))  # the view's own background, so a frame larger than the view stays seamless
        frame = Image.new('RGB', (x1 - x0, y1 - y0), bg)
        frame.paste(v, (-x0, -y0))
        frame.resize((1600, 1200), Image.LANCZOS).save(f'{part}_{m}.png', optimize=True)
    print(part, (x0, y0, x1, y1))
