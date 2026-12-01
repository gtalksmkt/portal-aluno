"""Vídeo vertical 1080x1920 apresentando o Portal do Aluno Grupo Talks.
Uso: python3 make_video.py <pasta_shots> <fonte.ttf> <logo-dark.png> <ffmpeg> <saida.mp4>"""
import math
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SHOTS, FONT, LOGO, FFMPEG, OUT = sys.argv[1:6]
W, H, FPS = 1080, 1920, 30
RED = (245, 22, 39)
BG = (20, 20, 20)
WHITE = (241, 241, 241)
MUTED = (171, 171, 171)


def font(size, weight):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def ease(t):  # easeInOutCubic
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


# ---------- fundo ----------
def make_bg():
    bg = Image.new('RGB', (W, H), BG)
    glow = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(glow)
    d.ellipse((-300, -420, 1100, 760), fill=(110, 12, 22))
    d.ellipse((520, 1300, 1500, 2300), fill=(60, 8, 14))
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    return Image.blend(bg, glow, 0.9)


BG_IMG = make_bg()

# ---------- celular ----------
SCR_W, SCR_H = 720, 1290
BEZ = 22
PH_W, PH_H = SCR_W + BEZ * 2, SCR_H + BEZ * 2
PH_X, PH_Y = (W - PH_W) // 2, 520


def rounded_mask(size, r):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=255)
    return m


SCR_MASK = rounded_mask((SCR_W, SCR_H), 64)
PHONE = Image.new('RGBA', (PH_W, PH_H), (0, 0, 0, 0))
pd = ImageDraw.Draw(PHONE)
pd.rounded_rectangle((0, 0, PH_W - 1, PH_H - 1), 86, fill=(8, 8, 8, 255), outline=(70, 70, 70, 255), width=3)
pd.rounded_rectangle((6, 6, PH_W - 7, PH_H - 7), 80, outline=(30, 30, 30, 255), width=4)
SHADOW = Image.new('RGBA', (PH_W + 200, PH_H + 200), (0, 0, 0, 0))
ImageDraw.Draw(SHADOW).rounded_rectangle((100, 130, PH_W + 100, PH_H + 130), 90, fill=(0, 0, 0, 170))
SHADOW = SHADOW.filter(ImageFilter.GaussianBlur(40))

_cache = {}


def shot(name):
    if name not in _cache:
        im = Image.open(f'{SHOTS}/{name}.png').convert('RGB')
        k = SCR_W / im.width
        _cache[name] = im.resize((SCR_W, round(im.height * k)), Image.LANCZOS)
    return _cache[name]


def screen(name, scroll=0.0):
    im = shot(name)
    maxy = max(0, im.height - SCR_H)
    y = round(maxy * scroll)
    return im.crop((0, y, SCR_W, y + SCR_H))


def draw_phone(frame, scr, dy=0, alpha=1.0, scale=1.0):
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    layer.alpha_composite(SHADOW, (PH_X - 100, PH_Y - 100 + dy))
    layer.alpha_composite(PHONE, (PH_X, PH_Y + dy))
    s = scr.convert('RGBA')
    s.putalpha(SCR_MASK)
    layer.alpha_composite(s, (PH_X + BEZ, PH_Y + BEZ + dy))
    if scale != 1.0:
        cx, cy = W / 2, PH_Y + PH_H / 2
        nw, nh = round(W * scale), round(H * scale)
        layer = layer.resize((nw, nh), Image.BICUBIC)
        canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        canvas.alpha_composite(layer, (round(cx - cx * scale), round(cy - cy * scale)))
        layer = canvas
    if alpha < 1:
        a = layer.getchannel('A').point(lambda v: int(v * alpha))
        layer.putalpha(a)
    frame.alpha_composite(layer)


# ---------- texto ----------
F_EYE = font(34, 800)
F_TITLE = font(78, 800)
F_BIG = font(104, 800)
F_SUB = font(40, 500)
F_CHIP = font(30, 700)


def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if f.getlength(t) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    lines.append(cur)
    return lines


def text_block(frame, eyebrow, title, t, y0=150):
    """t: progresso de entrada 0..1"""
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * ease_out(t))
    off = round(30 * (1 - ease_out(t)))
    e = eyebrow.upper()
    spacing = 5
    ew = sum(F_EYE.getlength(c) + spacing for c in e) - spacing
    x = (W - ew) / 2
    for c in e:
        d.text((x, y0 + off), c, font=F_EYE, fill=RED + (a,))
        x += F_EYE.getlength(c) + spacing
    y = y0 + 64 + off
    for line in wrap(title, F_TITLE, 960):
        lw = F_TITLE.getlength(line)
        d.text(((W - lw) / 2, y), line, font=F_TITLE, fill=WHITE + (a,))
        y += 92
    frame.alpha_composite(layer)


LOGO_IM = Image.open(LOGO).convert('RGBA')


def logo(frame, cx, cy, width, alpha=1.0):
    k = width / LOGO_IM.width
    im = LOGO_IM.resize((round(LOGO_IM.width * k), round(LOGO_IM.height * k)), Image.LANCZOS)
    if alpha < 1:
        im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    frame.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))


def centered(d, text, f, y, fill):
    d.text(((W - f.getlength(text)) / 2, y), text, font=f, fill=fill)


def chip(d, text, cy, a=255):
    tw = F_CHIP.getlength(text)
    x0, x1 = (W - tw) / 2 - 34, (W + tw) / 2 + 34
    d.rounded_rectangle((x0, cy - 34, x1, cy + 34), 34, fill=RED + (a,))
    d.text(((W - tw) / 2, cy - 21), text, font=F_CHIP, fill=(255, 255, 255, a))


# ---------- cenas ----------
def scene_intro(t, dur):
    fr = BG_IMG.convert('RGBA')
    p = t / dur
    logo(fr, W / 2, 760 - 40 * ease_out(p * 2.5), 560 + 80 * ease_out(p * 2), min(1, p * 3))
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * ease_out((p - 0.25) * 3))
    off = round(40 * (1 - ease_out((p - 0.25) * 3)))
    centered(d, 'O NOVO', F_EYE, 1010 + off, RED + (a,))
    centered(d, 'Portal do Aluno', F_BIG, 1060 + off, WHITE + (a,))
    a2 = int(255 * ease_out((p - 0.45) * 3))
    centered(d, 'Mais moderno, mais rápido, mais seu.', F_SUB, 1210, MUTED + (a2,))
    chip(d, 'EM BREVE', 1360, a2)
    fr.alpha_composite(layer)
    return fr


def make_phone_scene(eyebrow, title, frames):
    """frames: lista de (shot, scroll_start, scroll_end, t0, t1) — trocas de tela dentro da cena"""
    def render(t, dur):
        fr = BG_IMG.convert('RGBA')
        text_block(fr, eyebrow, title, t / 0.6)
        # tela atual (com crossfade entre itens)
        scr = None
        for i, (name, s0, s1, a0, a1) in enumerate(frames):
            ta, tb = a0 * dur, a1 * dur
            if t < ta:
                continue
            k = ease((t - ta) / max(0.01, tb - ta)) if tb > ta else 0
            cur = screen(name, s0 + (s1 - s0) * k)
            if scr is None:
                scr = cur
            else:
                fade = min(1, (t - ta) / 0.35)
                scr = Image.blend(scr, cur, ease(fade))
        if scr is None:
            scr = screen(frames[0][0], frames[0][1])
        enter = ease_out(t / 0.7)
        draw_phone(fr, scr, dy=round(90 * (1 - enter)), alpha=min(1, t / 0.4))
        return fr
    return render


def scene_outro(t, dur):
    fr = BG_IMG.convert('RGBA')
    p = t / dur
    logo(fr, W / 2, 720, 620, min(1, p * 3))
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * ease_out((p - 0.15) * 3))
    centered(d, 'Seu portal de estudos.', F_TITLE, 960, WHITE + (a,))
    centered(d, 'Sem enrolação.', F_TITLE, 1052, RED + (a,))
    a2 = int(255 * ease_out((p - 0.35) * 3))
    centered(d, 'Lives · Podcast · Agenda · Certificados', F_SUB, 1210, MUTED + (a2,))
    chip(d, 'LANÇAMENTO EM [DATA]', 1350, a2)
    fr.alpha_composite(layer)
    return fr


SCENES = [
    (scene_intro, 3.2),
    (make_phone_scene('Tudo num só lugar', 'Seus cursos, do jeito que você estuda', [('home_dark', 0, 0.5, 0.15, 0.95)]), 4.2),
    (make_phone_scene('Do seu jeito', 'Modo claro ou escuro, com um toque', [('home_dark', 0.2, 0.2, 0, 0), ('home_light', 0.2, 0.2, 0.45, 0.45)]), 3.0),
    (make_phone_scene('Seu curso', 'Progresso, validade do acesso e tudo em abas', [('course', 0, 0.45, 0.15, 0.95)]), 4.2),
    (make_phone_scene('Aula', 'Professor na tela, anotações e comentários', [('lesson', 0, 0.5, 0.15, 0.95)]), 4.2),
    (make_phone_scene('Provas e simulados', 'Cronômetro, mapa da prova e modo estudo', [('quizrun', 0, 0.35, 0.15, 0.95)]), 3.8),
    (make_phone_scene('Resultado na hora', 'Sua nota, onde melhorar e o comentário do professor', [('quizres', 0, 0.55, 0.15, 0.95)]), 4.2),
    (make_phone_scene('Em tempo real', 'Aula nova ou live começando? Você sabe na hora', [('push', 0, 0, 0, 0), ('notif', 0, 0, 0.5, 0.5)]), 3.6),
    (make_phone_scene('Agenda', 'Lives, aulas, presenciais e seus compromissos', [('agenda', 0, 0.2, 0.1, 0.45), ('event', 0, 0, 0.55, 0.55)]), 4.0),
    (make_phone_scene('Certificados', 'Veja quanto falta para cada conquista', [('certs', 0, 0.45, 0.15, 0.95)]), 3.6),
    (make_phone_scene('Compra direta', 'Novos cursos? Compre direto pelo portal', [('buy', 0, 0, 0, 0)]), 3.0),
    (make_phone_scene('Primeiro acesso', 'Um passo a passo em cada tela', [('tour', 0, 0, 0, 0)]), 3.0),
    (scene_outro, 3.6),
]

XF = 0.35  # crossfade entre cenas (s)


def main():
    total = sum(d for _, d in SCENES)
    cmd = [FFMPEG, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = round(total * FPS)
    starts, acc = [], 0.0
    for _, d in SCENES:
        starts.append(acc)
        acc += d
    for i in range(n):
        t = i / FPS
        k = max(j for j, s in enumerate(starts) if s <= t)
        fn, dur = SCENES[k]
        lt = t - starts[k]
        fr = fn(lt, dur)
        if lt < XF and k > 0:  # crossfade com o fim da cena anterior
            pfn, pdur = SCENES[k - 1]
            prev = pfn(pdur - 0.001, pdur)
            fr = Image.blend(prev, fr, ease(lt / XF))
        if t > total - 0.5:  # fade-out final
            fr = Image.blend(fr, Image.new('RGBA', (W, H), BG + (255,)), ease((t - (total - 0.5)) / 0.5))
        proc.stdin.write(fr.convert('RGB').tobytes())
        if i % 150 == 0:
            print(f'{i}/{n}', flush=True)
    proc.stdin.close()
    proc.wait()
    print('ok', OUT, f'{total:.1f}s')


if __name__ == '__main__':
    main()
