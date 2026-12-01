import json, sys, os
from PIL import Image
d = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
meta = json.load(open(os.path.join(d, 'frames.json')))
fr = meta['frames']; t0 = fr[0]['t']; T = fr[-1]['t'] - t0
picks = []
for k in range(n):
    tt = t0 + T * k / (n - 1)
    picks.append(min(fr, key=lambda x: abs(x['t'] - tt)))
ims = [Image.open(os.path.join(d, p['f'])) for p in picks]
w = 480; h = int(ims[0].height * w / ims[0].width)
cols = 4; rows = (n + cols - 1) // cols
sh = Image.new('RGB', (w * cols, h * rows), 'white')
for i, im in enumerate(ims):
    sh.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
out = sys.argv[3] if len(sys.argv) > 3 else d + '_sheet.jpg'
sh.save(out, quality=80); print(out, f'{T:.1f}s')
