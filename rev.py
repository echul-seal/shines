import sys, os, numpy as np
sys.path.insert(0, os.path.expanduser('~/shines'))
from PIL import Image, ImageDraw
W, H = 960, 540
ts = [float(x) for x in os.environ.get('TS', '64 67 68 68.5 69 70 71 73').split()]
tag = os.environ.get('TAG', 'p1')
import render_v5 as a, render_v6 as b
tiles = []
log = open(f'rev_{tag}.txt', 'w')
for t in ts:
    A = a.render(t, W, H); B = b.render(t, W, H)
    n255 = int((B.max(-1) >= 255).sum()); n255a = int((A.max(-1) >= 255).sum())
    # pillar region vs reflection region mean luminance
    print(f't={t:5.1f} v6max={B.max()} v6_px255={n255} v5_px255={n255a}', file=log, flush=True)
    for im, lab in ((A, 'v5'), (B, 'v6')):
        p = Image.fromarray(im).resize((480, 270)); dr = ImageDraw.Draw(p); dr.text((6, 6), f'{lab} {t:.1f}s', fill=(255, 255, 255)); tiles.append(p)
sheet = Image.new('RGB', (960, 270 * len(ts)))
for i, p in enumerate(tiles): sheet.paste(p, ((i % 2) * 480, (i // 2) * 270))
sheet.save(f'rev_{tag}.jpg', quality=85)
print('DONE', file=log, flush=True)
