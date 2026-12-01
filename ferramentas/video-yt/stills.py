import sys
REC, FF, OUTDIR = sys.argv[1:4]; TIMES = [float(x) for x in sys.argv[4].split(',')]
sys.argv = ['compose', REC, FF, 'none']
import compose
from PIL import Image
ims = [compose.frame_at(t) for t in TIMES]
cols = 3; w = 640; h = 360; rows = (len(ims) + cols - 1) // cols
sh = Image.new('RGB', (w * cols, h * rows))
for i, im in enumerate(ims): sh.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
sh.save(OUTDIR + '/stills.jpg', quality=85)
if len(ims) == 1: ims[0].save(OUTDIR + '/still_full.jpg', quality=90)
print('ok')
