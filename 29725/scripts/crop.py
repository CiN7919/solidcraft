"""Crops each pair of 4K SolidCraft captures (out_main/<ex>.png, out_pr/<ex>.png) to the same
4:3 frame: the union of the model in both (pixels brighter than the view's background; the
browser, toolbars, view cube and navigation bar left out), with a margin, so before and after
share one camera. Writes pairs/<ex>.main.png and pairs/<ex>.pr.png. usage: crop.py"""
import glob, os
from PIL import Image
os.makedirs('pairs', exist_ok=True)
VIEW = (420, 250, 3600, 1960)  # the 3D view without the browser, ribbon, view cube and bottom bar
def model(im):
    v = im.crop(VIEW).convert('L').point(lambda x: 255 if x > 85 else 0)
    return v.getbbox()
for f in sorted(glob.glob('out_main/*.png')):
    name = os.path.basename(f)[:-4]
    if name.endswith('_small'): continue
    pair = [f, os.path.join('out_pr', name + '.png')]
    ims = [Image.open(p).convert('RGB') for p in pair]
    bs = [model(im) for im in ims]
    x0, y0 = min(b[0] for b in bs), min(b[1] for b in bs); x1, y1 = max(b[2] for b in bs), max(b[3] for b in bs)
    m = 90; x0, y0, x1, y1 = x0 - m, y0 - m, x1 + m, y1 + m
    w, h = x1 - x0, y1 - y0
    if w < h * 4 / 3: c = (x0 + x1) / 2; w = h * 4 / 3; x0, x1 = int(c - w / 2), int(c + w / 2)
    else: c = (y0 + y1) / 2; h = w * 3 / 4; y0, y1 = int(c - h / 2), int(c + h / 2)
    box = (VIEW[0] + x0, VIEW[1] + y0, VIEW[0] + x1, VIEW[1] + y1)
    for tag, im in zip(['main', 'pr'], ims):
        o = f'pairs/{name}.{tag}.png'; im.crop(box).resize((1600, 1200), Image.LANCZOS).save(o, optimize=True); print(o, box)
