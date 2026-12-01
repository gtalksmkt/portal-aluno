"""Versão 2 (moderna, ~60 s): 3D, tipografia cinética, cards flutuantes, transições em chicote.
Uso: python3 compose2.py <rec_dir> <ffmpeg> <saida.mp4|stills:t1,t2,...>"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REC, FFMPEG, OUT = sys.argv[1:4]
W, H, FPS = 1920, 1080, 30
ROOT = os.path.dirname(os.path.dirname(HERE))
FONT = '/private/tmp/claude-501/-Users-djavanalves-Claude/4c6f981d-d531-4345-89f1-a0f2830babbc/scratchpad/fonts/PlusJakartaSans.ttf'
if not os.path.exists(FONT): FONT = os.path.join(HERE, 'PlusJakartaSans.ttf')
LOGO = Image.open(os.path.join(ROOT, 'logo-dark.png')).convert('RGBA')
RED = (245, 22, 39); DRED = (165, 2, 22)
PLAN = json.load(open(os.path.join(HERE, 'plan2.json'), encoding='utf-8'))
SHOTS, VOICE, TOTAL = PLAN['shots'], PLAN['voice'], PLAN['total']

def font(size, weight='Bold'):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f
def ease(x): x = max(0.0, min(1.0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)
def eout(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def eback(x):
    x = max(0.0, min(1.0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def radial(size, center, radius, color, alpha):
    w, h = size; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d2 = ((xx - center[0]) ** 2 + (yy - center[1]) ** 2) / float(radius) ** 2
    a = (np.exp(-d2 * 2.2) * 255 * alpha).clip(0, 255).astype('uint8')
    im = Image.new('RGBA', size, color + (0,)); im.putalpha(Image.fromarray(a, 'L')); return im

def make_bg():
    bg = Image.new('RGBA', (W, H), (9, 9, 10, 255))
    bg.alpha_composite(radial((W, H), (260, 1100), 820, RED, 0.42))
    bg.alpha_composite(radial((W, H), (1720, 40), 700, DRED, 0.36))
    bg.alpha_composite(radial((W, H), (1000, 560), 900, (60, 60, 64), 0.16))
    nz = (np.random.default_rng(3).standard_normal((H, W)) * 5 + 128).clip(0, 255).astype('uint8')
    g = Image.fromarray(nz, 'L').convert('RGBA'); g.putalpha(9); bg.alpha_composite(g)
    return bg
BG = make_bg()
BG_RED = Image.new('RGBA', (W, H), RED + (255,)); BG_RED.alpha_composite(radial((W, H), (1500, 900), 900, DRED, 0.7))
BG_BLACK = Image.new('RGBA', (W, H), (0, 0, 0, 255)); BG_BLACK.alpha_composite(radial((W, H), (960, 640), 760, RED, 0.22))

# ---------- dispositivos (no "mundo" 1920x1080) ----------
SW, SH = 1440, 813; SX, SY = (W - SW) // 2, 84; BZ = 16
def make_laptop():
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((SX - BZ - 3, SY - BZ - 6, SX + SW + BZ + 3, SY + SH + BZ + 3), 30, fill=(118, 120, 126, 255))
    d.rounded_rectangle((SX - BZ, SY - BZ - 3, SX + SW + BZ, SY + SH + BZ), 27, fill=(8, 8, 9, 255))
    d.ellipse((SX + SW // 2 - 4, SY - BZ + 3, SX + SW // 2 + 4, SY - BZ + 11), fill=(28, 30, 36, 255))
    by = SY + SH + BZ + 2
    d.rounded_rectangle((SX - 150, by, SX + SW + 150, by + 22), 10, fill=(170, 172, 178, 255))
    d.rounded_rectangle((SX + SW // 2 - 120, by, SX + SW // 2 + 120, by + 8), 5, fill=(140, 142, 148, 255))
    d.rectangle((SX - 150, by + 17, SX + SW + 150, by + 22), fill=(105, 107, 113, 255))
    hole = Image.new('L', (W, H), 255); ImageDraw.Draw(hole).rounded_rectangle((SX, SY, SX + SW, SY + SH), 10, fill=0)
    lay.putalpha(Image.fromarray(np.minimum(np.array(lay.split()[3]), np.array(hole)))); return lay
LAPTOP = make_laptop()
PH_H = 920; PH_W = int(PH_H * 390 / 844); PX, PY = (W - PH_W) // 2, (H - PH_H) // 2
def make_phone():
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); B = 16
    d.rounded_rectangle((PX - B - 4, PY - B - 4, PX + PH_W + B + 4, PY + PH_H + B + 4), 80, fill=(120, 122, 128, 255))
    d.rounded_rectangle((PX - B, PY - B, PX + PH_W + B, PY + PH_H + B), 76, fill=(6, 6, 7, 255))
    hole = Image.new('L', (W, H), 255); ImageDraw.Draw(hole).rounded_rectangle((PX, PY, PX + PH_W, PY + PH_H), 60, fill=0)
    lay.putalpha(Image.fromarray(np.minimum(np.array(lay.split()[3]), np.array(hole))))
    ImageDraw.Draw(lay).rounded_rectangle((PX + PH_W // 2 - 64, PY + 14, PX + PH_W // 2 + 64, PY + 50), 18, fill=(0, 0, 0, 255))
    return lay
PHONE = make_phone()

# ---------- gravações ----------
class Rec:
    def __init__(self, name):
        d = os.path.join(REC, name); m = json.load(open(os.path.join(d, 'frames.json')))
        self.d = d; self.fr = m['frames']; self.slow = m.get('slow', 1); t0 = self.fr[0]['t']
        self.ts = np.array([(f['t'] - t0) / self.slow for f in self.fr]); self.last = None
    def at(self, tau):
        i = int(np.searchsorted(self.ts, tau, side='right') - 1); i = max(0, min(i, len(self.fr) - 1))
        if self.last and self.last[0] == i: return self.last[1]
        im = Image.open(os.path.join(self.d, self.fr[i]['f'])).convert('RGB'); self.last = (i, im); return im
RECS = {}
def rec(n):
    if n not in RECS: RECS[n] = Rec(n)
    return RECS[n]

def keyed(keys, tau):
    if tau <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if tau <= b[0]:
            k = ease((tau - a[0]) / (b[0] - a[0])); return tuple(a[j] + (b[j] - a[j]) * k for j in range(1, len(a)))
    return keys[-1][1:]

def paste_screen(canvas, src, rect, z, cx, cy, radius):
    x0, y0, x1, y1 = rect
    ox0 = (x0 - cx) * z + W / 2; oy0 = (y0 - cy) * z + H / 2; ox1 = (x1 - cx) * z + W / 2; oy1 = (y1 - cy) * z + H / 2
    vw, vh = ox1 - ox0, oy1 - oy0
    cx0, cy0, cx1, cy1 = max(0, ox0), max(0, oy0), min(W, ox1), min(H, oy1)
    if cx1 <= cx0 or cy1 <= cy0: return
    sw, sh = src.size
    box = ((cx0 - ox0) / vw * sw, (cy0 - oy0) / vh * sh, (cx1 - ox0) / vw * sw, (cy1 - oy0) / vh * sh)
    part = src.resize((max(1, int(round(cx1 - cx0))), max(1, int(round(cy1 - cy0)))), Image.BICUBIC, box=box).convert('RGBA')
    m = Image.new('L', part.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((ox0 - cx0, oy0 - cy0, ox1 - cx0, oy1 - cy0), int(radius * z), fill=255)
    part.putalpha(m); canvas.alpha_composite(part, (int(round(cx0)), int(round(cy0))))

def place(canvas, layer, z, cx, cy):
    a = 1 / z; c = cx - (W / 2) * a; f = cy - (H / 2) * a
    canvas.alpha_composite(layer.transform((W, H), Image.AFFINE, (a, 0, c, 0, a, f), resample=Image.BILINEAR))

def persp_coeffs(dst, src):
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def tilt(img, yaw, pitch, dist=2600):
    if abs(yaw) < 0.05 and abs(pitch) < 0.05: return img
    ya, pa = math.radians(yaw), math.radians(pitch); out = []
    for (x, y) in [(0, 0), (W, 0), (W, H), (0, H)]:
        X, Y, Z = x - W / 2, y - H / 2, 0.0
        X, Z = X * math.cos(ya) + Z * math.sin(ya), -X * math.sin(ya) + Z * math.cos(ya)
        Y, Z = Y * math.cos(pa) - Z * math.sin(pa), Y * math.sin(pa) + Z * math.cos(pa)
        s = dist / (dist + Z); out.append((W / 2 + X * s, H / 2 + Y * s))
    co = persp_coeffs(out, [(0, 0), (W, 0), (W, H), (0, H)])
    return img.transform((W, H), Image.PERSPECTIVE, co, resample=Image.BILINEAR)

def shadow_under(canvas, box, z=1.0, strength=170, blur=40):
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle(box, 60, fill=strength)
    sh = sh.filter(ImageFilter.GaussianBlur(blur)); c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); c.putalpha(sh); canvas.alpha_composite(c)

# ---------- texto ----------
TXT = {}
def text_img(text, size, weight='ExtraBold', color=(255, 255, 255), maxw=1600, spacing=-0.035, lh=1.04):
    key = (text, size, weight, color, maxw)
    if key in TXT: return TXT[key]
    f = font(size, weight); lines = []
    for para in text.split('\n'):
        cur = ''
        for w_ in para.split(' '):
            t = (cur + ' ' + w_).strip()
            if f.getlength(t) > maxw and cur: lines.append(cur); cur = w_
            else: cur = t
        lines.append(cur)
    lhp = int(size * lh); wmax = int(max(f.getlength(l) for l in lines) + size)
    im = Image.new('RGBA', (wmax, lhp * len(lines) + size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = 0
        for ch in l: d.text((x, i * lhp), ch, font=f, fill=color + (255,)); x += f.getlength(ch) + size * spacing
    bb = im.getbbox() or (0, 0, 1, 1); im = im.crop((bb[0], 0, bb[2], bb[3])); TXT[key] = im; return im

def overlay(canvas, im, x, y, alpha=1.0, scale=1.0):
    if alpha <= 0.01: return
    if abs(scale - 1) > 0.003: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC); x -= 0; y -= 0
    if alpha < 0.999:
        a = (np.array(im.split()[3]).astype(np.float32) * alpha).astype('uint8'); im = im.copy(); im.putalpha(Image.fromarray(a))
    canvas.alpha_composite(im, (int(x), int(y)))

def headline(canvas, sp, tau):
    h = sp.get('title')
    if not h: return
    tin, tout = h.get('in', 0.2), h.get('out', sp['dur'])
    if tau < tin or tau > tout: return
    words = h['text'].split(' '); size = h.get('size', 96); x, y = h.get('xy', (120, 400))
    f = font(size, 'ExtraBold'); lx, ly = x, y; maxw = h.get('maxw', 760)
    for i, wd in enumerate(words):
        im = text_img(wd, size)
        wl = im.width + size * 0.23
        if lx + im.width > x + maxw and lx > x: lx = x; ly += int(size * 1.02)
        k = eout((tau - tin - i * 0.07) / 0.45)
        a = min(k * 1.4, (tout - tau) / 0.25, 1)
        overlay(canvas, im, lx, ly + (1 - k) * 40, a)
        lx += wl
    if h.get('sub'):
        sm = text_img(h['sub'], 32, 'Medium', (205, 205, 210), 800, -0.005, 1.3)
        k = eout((tau - tin - 0.35) / 0.5); overlay(canvas, sm, x + 4, ly + int(size * 1.15) + (1 - k) * 20, min(k, (tout - tau) / 0.25, 1))

def caption(canvas, t):
    for v in VOICE:
        a0, a1 = v['t'] - 0.05, v['t'] + v['dur'] + 0.2
        if a0 <= t <= a1:
            a = min(1, (t - a0) / 0.15, (a1 - t) / 0.2)
            im = text_img(v['cap'], 32, 'SemiBold', (255, 255, 255), 1400, 0, 1.25)
            box = Image.new('RGBA', (im.width + 36, im.height + 26), (0, 0, 0, 0))
            ImageDraw.Draw(box).rounded_rectangle((0, 0, box.width - 1, box.height - 1), 999, fill=(10, 10, 10, 165))
            box.alpha_composite(im, (18, 11)); overlay(canvas, box, (W - box.width) / 2, H - 70 - box.height, a)

# ---------- tipos de tomada ----------
def r_device(sp, tau, kind):
    world = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    src = rec(sp['src']).at(sp.get('ss', 0) + tau * sp.get('speed', 1))
    z, cx, cy, yaw, pitch = keyed(sp['cam'], tau)
    if kind == 'laptop':
        sb = ((SX - 60 - cx) * z + W / 2, (SY + SH + 30 - cy) * z + H / 2, (SX + SW + 60 - cx) * z + W / 2, (SY + SH + 110 - cy) * z + H / 2)
        shadow_under(world, sb, strength=150, blur=30)
        paste_screen(world, src, (SX, SY, SX + SW, SY + SH), z, cx, cy, 10); place(world, LAPTOP, z, cx, cy)
    elif kind == 'phone':
        sb = ((PX - 10 - cx) * z + W / 2, (PY + 40 - cy) * z + H / 2, (PX + PH_W + 10 - cx) * z + W / 2, (PY + PH_H + 50 - cy) * z + H / 2)
        shadow_under(world, sb, strength=150, blur=40)
        paste_screen(world, src, (PX, PY, PX + PH_W, PY + PH_H), z, cx, cy, 60); place(world, PHONE, z, cx, cy)
    else:  # tela cheia com bordas arredondadas
        m = 70; rw = W - 2 * m; rh = int(rw * src.height / src.width); ry = (H - rh) // 2
        paste_screen(world, src, (m, ry, m + rw, ry + rh), z, cx, cy, 24)
    return tilt(world, yaw, pitch)

def r_cards(sp, tau):
    canvas = BG.copy()
    base = rec(sp['src']).at(sp.get('ss', 0) + tau * 0.3)
    if sp.get('backdrop', True):
        bd = base.resize((W // 4, int(W // 4 * base.height / base.width))).filter(ImageFilter.GaussianBlur(6)).resize((W, int(W * base.height / base.width)))
        bd = bd.crop((0, 0, W, H)).convert('RGBA'); bd.putalpha(70); canvas.alpha_composite(bd)
    for c in sp['cards']:
        src = rec(c.get('src', sp['src'])).at(c['src_t'])
        sw, sh = src.size; x0, y0, x1, y1 = c['crop']
        crop = src.crop((int(x0 * sw), int(y0 * sh), int(x1 * sw), int(y1 * sh)))
        k = eback((tau - c['in']) / 0.55) if tau >= c['in'] else 0
        if k <= 0: continue
        w = c['w'] * (0.86 + 0.14 * k); h = w * crop.height / crop.width
        im = crop.resize((int(w), int(h)), Image.LANCZOS).convert('RGBA')
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 26, fill=255); im.putalpha(m)
        drift = (tau - c['in']) * c.get('drift', 6)
        cx, cy = c['xy'][0], c['xy'][1] - drift + (1 - min(1, k)) * 60
        a = min(1, (tau - c['in']) / 0.2)
        shadow_under(canvas, (cx - w / 2 + 20, cy - h / 2 + 40, cx + w / 2 - 20, cy + h / 2 + 50), strength=int(200 * a), blur=36)
        ring = Image.new('RGBA', (im.width + 4, im.height + 4), (0, 0, 0, 0))
        ImageDraw.Draw(ring).rounded_rectangle((0, 0, ring.width - 1, ring.height - 1), 28, outline=(255, 255, 255, 60), width=2)
        overlay(canvas, im, cx - w / 2, cy - h / 2, a); overlay(canvas, ring, cx - w / 2 - 2, cy - h / 2 - 2, a)
    return canvas

def r_kinetic(sp, tau):
    canvas = (BG_RED if sp.get('bg') == 'red' else BG_BLACK).copy()
    for wd in sp.get('words', []):
        t0, t1 = wd['t'], wd['t'] + wd['dur']
        if not (t0 <= tau <= t1): continue
        im = text_img(wd['text'], wd.get('size', 190), 'ExtraBold', tuple(wd.get('color', (255, 255, 255))))
        k = eout((tau - t0) / 0.3); s = 1.18 - 0.18 * k
        a = min(1, (tau - t0) / 0.08, (t1 - tau) / 0.08)
        iw, ih = im.width * s, im.height * s
        overlay(canvas, im, (W - iw) / 2, (H - ih) / 2 - 20, a, s)
    lg = sp.get('logo')
    if lg and tau >= lg['t']:
        k = eout((tau - lg['t']) / 0.6); s = lg.get('w', 560) / LOGO.width * (0.94 + 0.06 * k)
        im = LOGO.resize((int(LOGO.width * s), int(LOGO.height * s)), Image.LANCZOS)
        overlay(canvas, im, (W - im.width) / 2, lg.get('y', 380), k)
        for ln in lg.get('lines', []):
            if tau >= lg['t'] + ln.get('d', 0.4):
                kk = eout((tau - lg['t'] - ln.get('d', 0.4)) / 0.5)
                t = text_img(ln['text'], ln.get('size', 60), ln.get('weight', 'ExtraBold'), tuple(ln.get('color', (255, 255, 255))), 1600, -0.02, 1.2)
                overlay(canvas, t, (W - t.width) / 2, ln['y'] + (1 - kk) * 24, kk)
    return canvas

def render(sp, tau):
    L = sp['layout']
    if L == 'kinetic': im = r_kinetic(sp, tau)
    elif L == 'cards': im = r_cards(sp, tau)
    else:
        im = BG.copy()
        if sp.get('bgzoom'):
            z = 1 + 0.04 * tau / sp['dur']; im = BG.resize((int(W * z), int(H * z))).crop((int(W * (z - 1) / 2), int(H * (z - 1) / 2), int(W * (z - 1) / 2) + W, int(H * (z - 1) / 2) + H))
        im.alpha_composite(r_device(sp, tau, L))
    headline(im, sp, tau)
    return im

def whip(a, b, k, direction=1):
    e = ease(k); A = np.asarray(a.convert('RGB')).astype(np.float32); B = np.asarray(b.convert('RGB')).astype(np.float32)
    off = int(e * W)
    comp = np.zeros_like(A)
    if direction > 0:
        comp[:, :W - off] = A[:, off:]; comp[:, W - off:] = B[:, :off]
    blur = int(110 * math.sin(math.pi * e))
    if blur > 2:
        acc = np.zeros_like(comp); n = 6
        for i in range(n): acc += np.roll(comp, int(blur * (i / (n - 1) - 0.5)), axis=1)
        comp = acc / n
    return Image.fromarray(comp.clip(0, 255).astype('uint8')).convert('RGBA')

def frame_at(t):
    idx = next((i for i, s in enumerate(SHOTS) if s['t'] <= t < s['t'] + s['dur']), len(SHOTS) - 1)
    sp = SHOTS[idx]; tau = t - sp['t']; im = render(sp, tau)
    tr = sp.get('trans', 'fade'); td = sp.get('td', 0.3 if tr == 'whip' else 0.35)
    if idx > 0 and tau < td and tr != 'cut':
        pv = SHOTS[idx - 1]; pim = render(pv, t - pv['t'])
        im = whip(pim, im, tau / td) if tr == 'whip' else Image.blend(pim, im, ease(tau / td))
    caption(im, t)
    return im.convert('RGB')

def mix(path):
    SR = 44100
    def rd(p):
        w = wave.open(p); n = w.getnframes(); ch = w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        return a.reshape(-1, ch) if ch > 1 else np.stack([a, a], 1)
    N = int(TOTAL * SR); mus = rd(os.path.join(HERE, 'audio', 'music2.wav'))[:N]
    if len(mus) < N: mus = np.vstack([mus, np.zeros((N - len(mus), 2), np.float32)])
    vo = np.zeros((N, 2), np.float32)
    for v in VOICE:
        a = rd(os.path.join(HERE, v['file'])); s = int(v['t'] * SR); e = min(N, s + len(a)); vo[s:e] += a[:e - s]
    env = np.convolve(np.abs(vo[:, 0]), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode='same'); env = np.clip(env * 12, 0, 1)
    out = mus * 0.66 * (1 - 0.5 * env)[:, None] + vo * 1.0
    out = out / max(1, np.abs(out).max() / 0.95)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    if OUT.startswith('stills:'):
        ts = [float(x) for x in OUT[7:].split(',')]; ims = [frame_at(t) for t in ts]
        cols = 3; sh = Image.new('RGB', (640 * cols, 360 * ((len(ims) + cols - 1) // cols)))
        for i, im in enumerate(ims): sh.paste(im.resize((640, 360)), ((i % cols) * 640, (i // cols) * 360))
        sh.save(os.path.join(os.path.dirname(REC), 'stills2.jpg'), quality=85); print('ok'); sys.exit()
    ap = os.path.join(HERE, 'audio', 'mix2.wav'); mix(ap)
    p = subprocess.Popen([FFMPEG, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', ap, '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                          '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', OUT], stdin=subprocess.PIPE)
    for n in range(int(TOTAL * FPS)):
        p.stdin.write(frame_at(n / FPS).tobytes())
        if n % 300 == 0: print(f'{n / FPS:.0f}s', flush=True)
    p.stdin.close(); p.wait(); print('ok', OUT)
