"""Gera plan.json (tomadas, câmera, títulos, narração). Uso: python3 plan_build.py"""
import json, os, wave
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
SX, SY, SW, SH = 240, 70, 1440, 813          # tela do notebook no "mundo"
LAP = (960, 476)                              # centro da tela

def P(u, v):  # ponto (fração da tela) -> mundo
    return SX + u * SW, SY + v * SH

def full(z=1.333):  # tela ocupando o quadro
    return (z, LAP[0], LAP[1])

def side(z=0.7, right=True):  # notebook de lado, espaço p/ título
    dx = 400 / z
    return (z, LAP[0] - dx if right else LAP[0] + dx, 492)

def focus(u, v, z=1.9):
    x, y = P(u, v); return (z, x, y)

def k(t, cam): return [t, *cam]

def dur(id_):
    w = wave.open(os.path.join(HERE, 'audio', id_ + '.wav')); return w.getnframes() / w.getframerate()

CAPS = {l.split('|')[0]: l.split('|')[1].strip() for l in open(os.path.join(HERE, 'audio', 'lines.txt'), encoding='utf-8') if '|' in l}

shots, voice = [], []
T = 0.0
def shot(dur_, **kw):
    global T
    s = {'t': round(T, 3), 'dur': dur_, **kw}; shots.append(s); T += dur_; return s
def say(id_, at):
    voice.append({'id': id_, 't': round(at, 3), 'dur': round(dur(id_), 3), 'cap': CAPS[id_]})

# 0 — abertura
s = shot(5.0, layout='title', logo=True, logo_w=560, logo_y=380, glow=True, xfade=0,
         lines=[{'text': 'Portal do Aluno', 'size': 64, 'weight': 'ExtraBold', 'color': [255, 255, 255], 'y': 580, 'in': 1.4}])
say('v01', 1.3)

# 1 — home no notebook
s = shot(9.5, layout='laptop', src='home', ss=0.2,
         cam=[k(0, side(0.66)), k(3.2, side(0.7)), k(5.0, full(1.333)), k(9.5, focus(0.5, 0.45, 1.45))],
         title={'text': 'Tudo num só lugar.', 'size': 84, 'xy': (110, 380), 'in': 0.4, 'out': 4.2, 'maxw': 700})
say('v02', s['t'] + 0.5); say('v03', s['t'] + 4.2)

# 2 — busca
s = shot(4.6, layout='laptop', src='search', ss=0.6,
         cam=[k(0, (1.5, 1040, 70 + 540 / 1.5)), k(4.6, (1.62, 1090, 70 + 540 / 1.62))])
say('v04', s['t'] + 0.5)

# 3 — página do curso
s = shot(8.0, layout='laptop', src='course', ss=0.4,
         cam=[k(0, side(0.68)), k(2.6, side(0.7)), k(4.0, full(1.333)), k(8.0, full(1.38))],
         title={'text': 'Seu curso, organizado.', 'size': 78, 'xy': (110, 380), 'in': 0.3, 'out': 3.6, 'maxw': 640})
say('v05', s['t'] + 0.4)

# 4 — aula + anotações
s = shot(9.6, layout='laptop', src='lesson', ss=0.3,
         cam=[k(0, full(1.333)), k(2.4, focus(0.38, 0.45, 1.5)), k(5.8, focus(0.4, 0.62, 1.75)), k(9.6, full(1.4))])
say('v06', s['t'] + 0.6)

# 5 — prova (modo estudo)
s = shot(9.6, layout='laptop', src='quiz', ss=0.3,
         cam=[k(0, side(0.68)), k(3.0, side(0.72)), k(4.4, full(1.333)), k(9.6, focus(0.5, 0.55, 1.55))],
         title={'text': 'Provas e simulados.', 'size': 80, 'xy': (110, 380), 'in': 0.3, 'out': 3.9, 'maxw': 620,
                'sub': 'Modo prova ou modo estudo.'})
say('v07', s['t'] + 0.5)

# 6 — resultado
s = shot(6.4, layout='full', src='result', ss=1.6, cam=[k(0, (1.0, 960, 540)), k(6.4, (1.12, 960, 560))])
say('v08', s['t'] + 0.3)

# 7 — monte seu quiz
s = shot(5.0, layout='laptop', src='builder', ss=2.2, cam=[k(0, full(1.333)), k(5.0, focus(0.5, 0.5, 1.55))])
say('v09', s['t'] + 0.6)

# 8 — flashcards
s = shot(6.4, layout='laptop', src='flash', ss=0.8,
         cam=[k(0, side(0.68, right=False)), k(3.0, side(0.7, right=False)), k(4.2, full(1.333)), k(6.4, full(1.4))],
         title={'text': 'Flashcards.', 'size': 92, 'xy': (1180, 400), 'in': 0.3, 'out': 3.6, 'maxw': 640})
say('v10', s['t'] + 0.5)

# 9 — desempenho
s = shot(5.4, layout='full', src='desempenho', ss=2.6, cam=[k(0, (1.06, 960, 540)), k(5.4, (1.0, 960, 540))])
say('v11', s['t'] + 0.4)

# 10 — material
s = shot(4.2, layout='laptop', src='material', ss=2.5, cam=[k(0, full(1.333)), k(4.2, focus(0.5, 0.5, 1.5))])
say('v12', s['t'] + 0.3)

# 11 — agenda / lives / podcast / certificados (cortes rápidos)
s = shot(3.0, layout='full', src='agenda', ss=0.6, cam=[k(0, (1.0, 960, 540)), k(3.0, (1.08, 960, 540))])
say('v13', s['t'] + 0.6)
shot(2.6, layout='full', src='lives', ss=0.6, xfade=0.2, cam=[k(0, (1.08, 960, 540)), k(2.6, (1.0, 960, 540))])
shot(2.6, layout='full', src='podcast', ss=0.6, xfade=0.2, cam=[k(0, (1.0, 960, 540)), k(2.6, (1.08, 960, 540))])
shot(3.0, layout='full', src='certs', ss=0.6, xfade=0.2, cam=[k(0, (1.08, 960, 540)), k(3.0, (1.0, 960, 540))])

# 12 — modo claro
s = shot(5.2, layout='laptop', src='theme', ss=0.4, cam=[k(0, full(1.333)), k(5.2, side(0.72))],
         title={'text': 'Claro ou escuro.', 'size': 80, 'xy': (110, 400), 'in': 2.6, 'out': 5.4, 'maxw': 600})
say('v14', s['t'] + 1.0)

# 13 — tutorial
s = shot(5.0, layout='laptop', src='tour', ss=0.4, cam=[k(0, full(1.333)), k(5.0, full(1.4))])
say('v15', s['t'] + 0.5)

# 14 — celular
s = shot(5.4, layout='phone', src='mobile', ss=0.6,
         cam=[k(0, (1.0, 960 - 330, 540)), k(5.4, (1.04, 960 - 330, 530))],
         title={'text': 'No celular, também.', 'size': 80, 'xy': (110, 420), 'in': 0.4, 'out': 5.6, 'maxw': 560})
say('v16', s['t'] + 0.6)
s = shot(4.2, layout='phone', src='mobile_lesson', ss=0.5, cam=[k(0, (1.04, 960, 540)), k(4.2, (1.1, 960, 520))])

# 15 — encerramento
s = shot(6.4, layout='title', logo=True, logo_w=500, logo_y=390, glow=True, fadeout=False,
         lines=[{'text': 'Portal do Aluno', 'size': 60, 'weight': 'ExtraBold', 'color': [255, 255, 255], 'y': 560, 'in': 0.7},
                {'text': '[ENDEREÇO DO PORTAL]', 'size': 30, 'weight': 'Medium', 'color': [200, 200, 205], 'y': 650, 'in': 1.4}])
say('v17', s['t'] + 0.9)

plan = {'total': round(T, 3), 'shots': shots, 'voice': voice}
json.dump(plan, open(os.path.join(HERE, 'plan.json'), 'w'), ensure_ascii=False, indent=1)
print('total', round(T, 2), 's,', len(shots), 'tomadas')
for v in voice: print(v['id'], v['t'], '->', round(v['t'] + v['dur'], 2))
