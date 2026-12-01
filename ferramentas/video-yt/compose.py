"""Monta o vídeo de apresentação 1920x1080 a partir das gravações + narração + trilha.
Uso: python3 compose.py <rec_dir> <ffmpeg> <saida.mp4> [inicio_s fim_s]  (intervalo opcional p/ prévia)"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REC, FFMPEG, OUT = sys.argv[1:4]
RANGE = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else None
W, H, FPS = 1920, 1080, 30
ROOT = os.path.dirname(os.path.dirname(HERE))
FONT = '/private/tmp/claude-501/-Users-djavanalves-Claude/4c6f981d-d531-4345-89f1-a0f2830babbc/scratchpad/fonts/PlusJakartaSans.ttf'
if not os.path.exists(FONT):
    FONT = os.path.join(HERE, 'PlusJakartaSans.ttf')
LOGO = Image.open(os.path.join(ROOT, 'logo-dark.png')).convert('RGBA')
RED = (245, 22, 39)

def font(size, weight='Bold'):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f

# ---------------- plano do vídeo ----------------
# cam: lista de (τ, zoom, cx, cy) em coordenadas do "mundo" 1920x1080; layout: laptop | phone | full | title
PLAN = json.load(open(os.path.join(HERE, 'plan.json'), encoding='utf-8'))
SHOTS = PLAN['shots']; VOICE = PLAN['voice']; TOTAL = PLAN['total']

# ---------------- recursos estáticos ----------------
def radial(size, center, radius, color, alpha):
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d2 = ((xx - center[0]) ** 2 + (yy - center[1]) ** 2) / float(radius) ** 2
    a = (np.exp(-d2 * 2.2) * 255 * alpha).clip(0, 255).astype('uint8')
    im = Image.new('RGBA', size, color + (0,)); im.putalpha(Image.fromarray(a, 'L'))
    return im

def make_bg():
    bg = Image.new('RGBA', (W, H), (10, 10, 11, 255))
    bg.alpha_composite(radial((W, H), (300, 1080), 760, RED, 0.38))
    bg.alpha_composite(radial((W, H), (1700, 80), 640, (165, 2, 22), 0.32))
    bg.alpha_composite(radial((W, H), (1000, 560), 900, (60, 60, 64), 0.18))
    # grão sutil
    nz = (np.random.default_rng(3).standard_normal((H, W)) * 5 + 128).clip(0, 255).astype('uint8')
    grain = Image.fromarray(nz, 'L').convert('RGBA'); grain.putalpha(10)
    bg.alpha_composite(grain)
    return bg.convert('RGB')
BG = make_bg()

# notebook no "mundo": tela 1500x847 centrada
SW, SHh = 1440, 813
SX, SY = (W - SW) // 2, 70
BZ = 16
def make_laptop():
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # sombra
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse((SX - 60, SY + SHh + 30, SX + SW + 60, SY + SHh + 110), fill=170)
    sh = sh.filter(ImageFilter.GaussianBlur(28)); shc = Image.new('RGBA', (W, H), (0, 0, 0, 255)); shc.putalpha(sh); lay.alpha_composite(shc)
    # tampa
    d.rounded_rectangle((SX - BZ - 3, SY - BZ - 6, SX + SW + BZ + 3, SY + SHh + BZ + 3), 30, fill=(118, 120, 126, 255))
    d.rounded_rectangle((SX - BZ, SY - BZ - 3, SX + SW + BZ, SY + SHh + BZ), 27, fill=(8, 8, 9, 255))
    d.rounded_rectangle((SX + SW // 2 - 74, SY - BZ - 4, SX + SW // 2 + 74, SY - 2), 10, fill=(8, 8, 9, 255))
    d.ellipse((SX + SW // 2 - 4, SY - BZ + 3, SX + SW // 2 + 4, SY - BZ + 11), fill=(28, 30, 36, 255))
    # base
    by = SY + SHh + BZ + 2
    d.rounded_rectangle((SX - 150, by, SX + SW + 150, by + 22), 10, fill=(170, 172, 178, 255))
    grad = Image.new('RGBA', (SW + 300, 22)); gd = ImageDraw.Draw(grad)
    for y in range(22): gd.line((0, y, SW + 300, y), fill=(255, 255, 255, int(70 * (1 - y / 22))))
    mask = Image.new('L', grad.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, SW + 299, 21), 10, fill=255)
    lay.paste(grad, (SX - 150, by), mask)
    d.rounded_rectangle((SX + SW // 2 - 120, by, SX + SW // 2 + 120, by + 8), 5, fill=(140, 142, 148, 255))
    d.rectangle((SX - 150, by + 18, SX + SW + 150, by + 22), fill=(110, 112, 118, 255))
    # buraco da tela (cantos arredondados)
    hole = Image.new('L', (W, H), 255); ImageDraw.Draw(hole).rounded_rectangle((SX, SY, SX + SW, SY + SHh), 10, fill=0)
    a = np.minimum(np.array(lay.split()[3]), np.array(hole)); lay.putalpha(Image.fromarray(a))
    return lay
LAPTOP = make_laptop()

# celular no "mundo"
PH_H = 900; PH_W = int(PH_H * 390 / 844); PX, PY = (W - PH_W) // 2, (H - PH_H) // 2
PB = 16
def make_phone():
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((PX - 10, PY + 30, PX + PH_W + 10, PY + PH_H + 50), 70, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(40)); shc = Image.new('RGBA', (W, H), (0, 0, 0, 255)); shc.putalpha(sh); lay.alpha_composite(shc)
    d.rounded_rectangle((PX - PB - 4, PY - PB - 4, PX + PH_W + PB + 4, PY + PH_H + PB + 4), 78, fill=(120, 122, 128, 255))
    d.rounded_rectangle((PX - PB, PY - PB, PX + PH_W + PB, PY + PH_H + PB), 74, fill=(6, 6, 7, 255))
    d.rounded_rectangle((PX + PH_W - 2 + PB + 2, PY + 200, PX + PH_W + PB + 7, PY + 290), 3, fill=(120, 122, 128, 255))
    hole = Image.new('L', (W, H), 255); ImageDraw.Draw(hole).rounded_rectangle((PX, PY, PX + PH_W, PY + PH_H), 58, fill=0)
    a = np.minimum(np.array(lay.split()[3]), np.array(hole)); lay.putalpha(Image.fromarray(a))
    isl = ImageDraw.Draw(lay); isl.rounded_rectangle((PX + PH_W // 2 - 62, PY + 14, PX + PH_W // 2 + 62, PY + 48), 17, fill=(0, 0, 0, 255))
    return lay
PHONE = make_phone()

# ---------------- gravações ----------------
class Rec:
    cache = {}
    def __init__(self, name):
        d = os.path.join(REC, name); m = json.load(open(os.path.join(d, 'frames.json')))
        self.d = d; self.fr = m['frames']; self.slow = m.get('slow', 1); self.t0 = self.fr[0]['t']
        self.ts = np.array([(f['t'] - self.t0) / self.slow for f in self.fr]); self.last = None
    def at(self, tau):
        i = int(np.searchsorted(self.ts, tau, side='right') - 1); i = max(0, min(i, len(self.fr) - 1))
        if self.last and self.last[0] == i: return self.last[1]
        im = Image.open(os.path.join(self.d, self.fr[i]['f'])).convert('RGB'); self.last = (i, im); return im
def rec(name):
    if name not in Rec.cache: Rec.cache[name] = Rec(name)
    return Rec.cache[name]

# ---------------- câmera ----------------
def ease(x): return 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, x)))
def cam_at(keys, tau):
    if tau <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if tau <= b[0]:
            k = ease((tau - a[0]) / (b[0] - a[0]))
            return tuple(a[j] + (b[j] - a[j]) * k for j in (1, 2, 3))
    return keys[-1][1:]

def place_layer(canvas, layer, z, cx, cy):
    # mundo -> saída: X = (x - cx) * z + W/2
    if abs(z - 1) < 1e-3 and abs(cx - W / 2) < 0.5 and abs(cy - H / 2) < 0.5:
        canvas.alpha_composite(layer); return
    a = 1 / z; c = cx - (W / 2) * a; f = cy - (H / 2) * a
    t = layer.transform((W, H), Image.AFFINE, (a, 0, c, 0, a, f), resample=Image.BILINEAR)
    canvas.alpha_composite(t)

def paste_screen(canvas, src, rect_world, z, cx, cy, radius):
    x0, y0, x1, y1 = rect_world
    ox0 = (x0 - cx) * z + W / 2; oy0 = (y0 - cy) * z + H / 2; ox1 = (x1 - cx) * z + W / 2; oy1 = (y1 - cy) * z + H / 2
    vw, vh = ox1 - ox0, oy1 - oy0
    # recorte visível
    cx0, cy0, cx1, cy1 = max(0, ox0), max(0, oy0), min(W, ox1), min(H, oy1)
    if cx1 <= cx0 or cy1 <= cy0: return
    sw, sh = src.size
    box = ((cx0 - ox0) / vw * sw, (cy0 - oy0) / vh * sh, (cx1 - ox0) / vw * sw, (cy1 - oy0) / vh * sh)
    part = src.resize((int(round(cx1 - cx0)), int(round(cy1 - cy0))), Image.LANCZOS if z < 1.2 else Image.BICUBIC, box=box)
    if radius:
        m = Image.new('L', part.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((ox0 - cx0, oy0 - cy0, ox1 - cx0, oy1 - cy0), int(radius * z), fill=255)
        canvas.paste(part, (int(round(cx0)), int(round(cy0))), m)
    else:
        canvas.paste(part, (int(round(cx0)), int(round(cy0))))

# ---------------- textos ----------------
TXT_CACHE = {}
def text_img(text, size, weight='ExtraBold', color=(255, 255, 255), maxw=1500, spacing=-0.03, lh=1.08):
    key = (text, size, weight, color, maxw)
    if key in TXT_CACHE: return TXT_CACHE[key]
    f = font(size, weight); lines = []
    for para in text.split('\n'):
        words = para.split(' '); cur = ''
        for w_ in words:
            test = (cur + ' ' + w_).strip()
            if f.getlength(test) > maxw and cur: lines.append(cur); cur = w_
            else: cur = test
        lines.append(cur)
    lhpx = int(size * lh); wmax = int(max(f.getlength(l) for l in lines)) + 20
    im = Image.new('RGBA', (wmax, lhpx * len(lines) + int(size * 0.35)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = 0
        for ch in l:  # espaçamento negativo à la Apple
            d.text((x, i * lhpx), ch, font=f, fill=color + (255,)); x += f.getlength(ch) + size * spacing
    im = im.crop(im.getbbox() or (0, 0, 1, 1))
    TXT_CACHE[key] = im; return im

def overlay(canvas, im, x, y, alpha, dy=0):
    if alpha <= 0: return
    if alpha < 1:
        im = im.copy(); a = np.array(im.split()[3]).astype(np.float32) * alpha; im.putalpha(Image.fromarray(a.astype('uint8')))
    canvas.alpha_composite(im, (int(x), int(y + dy)))

def fade_val(tau, tin, tout, fi=0.45, fo=0.35):
    if tau < tin or tau > tout: return 0, 0
    a = min(1, (tau - tin) / fi, (tout - tau) / fo)
    k = ease(min(1, (tau - tin) / 0.6))
    return max(0, a), (1 - k) * 26

def draw_headline(canvas, sp, tau):
    h = sp.get('title')
    if not h: return
    a, dy = fade_val(tau, h.get('in', 0.3), h.get('out', sp['dur'] - 0.2))
    if a <= 0: return
    big = text_img(h['text'], h.get('size', 76), 'ExtraBold', maxw=h.get('maxw', 900))
    x, y = h.get('xy', (110, 120))
    # véu escuro atrás do título para legibilidade
    if h.get('veil'):
        v = radial((W, H), (x + big.width // 2, y + big.height // 2), max(big.width, 500) // 1 + 120, (0, 0, 0), 0.75 * a)
        canvas.alpha_composite(v)
    overlay(canvas, big, x, y, a, dy)
    if h.get('sub'):
        sm = text_img(h['sub'], h.get('subsize', 30), 'Medium', color=(200, 200, 205), maxw=h.get('maxw', 900), spacing=-0.01, lh=1.3)
        a2, dy2 = fade_val(tau, h.get('in', 0.3) + 0.25, h.get('out', sp['dur'] - 0.2))
        overlay(canvas, sm, x + 4, y + big.height + 22, a2, dy2)

def draw_caption(canvas, t):
    for v in VOICE:
        if v['t'] - 0.05 <= t <= v['t'] + v['dur'] + 0.25 and v.get('cap'):
            a = min(1, (t - v['t'] + 0.05) / 0.15, (v['t'] + v['dur'] + 0.25 - t) / 0.2)
            im = text_img(v['cap'], 34, 'SemiBold', maxw=1500, spacing=0, lh=1.25)
            pad = 18
            box = Image.new('RGBA', (im.width + pad * 2, im.height + pad + 8), (0, 0, 0, 0))
            ImageDraw.Draw(box).rounded_rectangle((0, 0, box.width - 1, box.height - 1), 14, fill=(0, 0, 0, 150))
            box.alpha_composite(im, (pad, pad // 2 + 4))
            overlay(canvas, box, (W - box.width) / 2, H - 74 - box.height, a)

# ---------------- renderização ----------------
def render_shot(sp, tau):
    lay = sp['layout']
    canvas = BG.copy().convert('RGBA')
    if lay == 'title':
        canvas = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        if sp.get('glow'):
            g = radial((W, H), (W // 2, H // 2 + 60), 700, RED, 0.25 * min(1, tau / 1.5)); canvas.alpha_composite(g)
        if sp.get('logo'):
            k = ease(min(1, tau / 1.2)); s = sp.get('logo_w', 520) / LOGO.width * (0.92 + 0.08 * k)
            lg = LOGO.resize((int(LOGO.width * s), int(LOGO.height * s)), Image.LANCZOS)
            a = min(1, tau / 0.9) * (1 if tau < sp['dur'] - 0.5 else max(0, (sp['dur'] - tau) / 0.5) if sp.get('fadeout', True) else 1)
            overlay(canvas, lg, (W - lg.width) / 2, sp.get('logo_y', 380), a)
        draw_headline(canvas, sp, tau)
        for extra in sp.get('lines', []):
            im = text_img(extra['text'], extra.get('size', 34), extra.get('weight', 'Medium'), color=tuple(extra.get('color', (200, 200, 205))), spacing=-0.005, lh=1.3)
            a, dy = fade_val(tau, extra.get('in', 0.8), extra.get('out', sp['dur'] + 1))
            overlay(canvas, im, (W - im.width) / 2, extra['y'], a, dy)
        return canvas
    r = rec(sp['src']); speed = sp.get('speed', 1)
    src = r.at(sp.get('ss', 0) + tau * speed)
    z, cx, cy = cam_at(sp['cam'], tau)
    if lay == 'laptop':
        paste_screen(canvas, src, (SX, SY, SX + SW, SY + SHh), z, cx, cy, 10)
        place_layer(canvas, LAPTOP, z, cx, cy)
    elif lay == 'phone':
        paste_screen(canvas, src, (PX, PY, PX + PH_W, PY + PH_H), z, cx, cy, 58)
        place_layer(canvas, PHONE, z, cx, cy)
    elif lay == 'full':
        m = 60
        rw = W - 2 * m; rh = int(rw * src.height / src.width); ry = (H - rh) // 2
        # sombra
        paste_screen(canvas, src, (m, ry, m + rw, ry + rh), z, cx, cy, 22)
    draw_headline(canvas, sp, tau)
    return canvas

def frame_at(t):
    cur = None
    for i, sp in enumerate(SHOTS):
        if sp['t'] <= t < sp['t'] + sp['dur']: cur = i; break
    if cur is None: cur = len(SHOTS) - 1
    sp = SHOTS[cur]; tau = t - sp['t']
    im = render_shot(sp, tau)
    xf = sp.get('xfade', 0.35)
    if cur > 0 and tau < xf and SHOTS[cur - 1].get('layout') is not None and sp.get('xfade', 0.35) > 0:
        prev = SHOTS[cur - 1]
        pim = render_shot(prev, t - prev['t'])
        im = Image.blend(pim, im, ease(tau / xf))
    draw_caption(im, t)
    return im.convert('RGB')

def mix_audio(path):
    SR = 44100
    def rd(p):
        w = wave.open(p); n = w.getnframes(); ch = w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        return a.reshape(-1, ch) if ch > 1 else np.stack([a, a], 1)
    N = int(TOTAL * SR)
    mus = rd(os.path.join(HERE, 'audio', 'music.wav'))[:N]
    if len(mus) < N: mus = np.vstack([mus, np.zeros((N - len(mus), 2), np.float32)])
    vo = np.zeros((N, 2), np.float32)
    for v in VOICE:
        a = rd(os.path.join(HERE, 'audio', v['id'] + '.wav')); s = int(v['t'] * SR); e = min(N, s + len(a))
        vo[s:e] += a[:e - s] * 1.0
    # ducking da trilha sob a narração
    env = np.abs(vo[:, 0]); k = int(0.25 * SR)
    env = np.convolve(env, np.ones(k) / k, mode='same'); env = np.clip(env * 12, 0, 1)
    duck = 1 - 0.55 * env
    out = mus * 0.62 * duck[:, None] + vo * 0.95
    out = out / max(1, np.abs(out).max() / 0.95)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    t0, t1 = RANGE or (0, TOTAL)
    apath = os.path.join(HERE, 'audio', 'mix.wav'); mix_audio(apath)
    cmd = [FFMPEG, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-ss', str(t0), '-t', str(t1 - t0), '-i', apath,
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
           '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n0, n1 = int(t0 * FPS), int(t1 * FPS)
    for n in range(n0, n1):
        p.stdin.write(frame_at(n / FPS).tobytes())
        if n % 150 == 0: print(f'{n / FPS:.1f}s', flush=True)
    p.stdin.close(); p.wait(); print('ok', OUT)
