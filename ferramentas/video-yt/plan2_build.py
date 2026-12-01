"""Gera plan2.json (versão curta e moderna, ~59 s, 120 bpm). Uso: python3 plan2_build.py [pasta_voz]"""
import json, os, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__))
VDIR = sys.argv[1] if len(sys.argv) > 1 else 'audio'
SX, SY, SW, SH = 240, 84, 1440, 813
C = (960, 490)

def P(u, v): return SX + u * SW, SY + v * SH
def cam(z, cx, cy, yaw=0, pitch=0): return (z, cx, cy, yaw, pitch)
def full(z=1.333, yaw=0, pitch=0): return cam(z, C[0], C[1], yaw, pitch)
def focus(u, v, z=1.7, yaw=0, pitch=0): x, y = P(u, v); return cam(z, x, y, yaw, pitch)
def k(t, c): return [t, *c]

CAPS = {l.split('|')[0]: l.split('|')[1].strip() for l in open(os.path.join(HERE, 'audio', 'lines2.txt'), encoding='utf-8') if '|' in l}
def vfile(id_):
    for ext in ('.wav',):
        p = os.path.join(VDIR, id_ + ext)
        if os.path.exists(os.path.join(HERE, p)): return p
    raise SystemExit('falta ' + id_)
def dur(p): w = wave.open(os.path.join(HERE, p)); return w.getnframes() / w.getframerate()

shots, voice = [], []
T = 0.0
def shot(d, **kw):
    global T
    s = {'t': round(T, 3), 'dur': d, **kw}; shots.append(s); T += d; return s
def say(id_, at):
    f = vfile(id_); voice.append({'id': id_, 'file': f, 't': round(at, 3), 'dur': round(dur(f), 3), 'cap': CAPS[id_]})

# 0 — abertura cinética
shot(5.0, layout='kinetic', bg='black', trans='cut',
     words=[{'text': 'Estude.', 't': 0.15, 'dur': 0.62}, {'text': 'Pratique.', 't': 0.8, 'dur': 0.62},
            {'text': 'Evolua.', 't': 1.45, 'dur': 0.62, 'color': [245, 22, 39]}],
     logo={'t': 2.15, 'w': 600, 'y': 360, 'lines': [{'text': 'Portal do Aluno', 'y': 560, 'size': 68, 'd': 0.35}]})
say('n1', 1.7)

# 1 — home: notebook gira para a frente
s = shot(6.0, layout='laptop', src='home', ss=3.4, trans='whip', bgzoom=True,
         cam=[k(0, cam(0.9, 960, 500, -30, 6)), k(2.2, cam(0.95, 960, 495, -12, 3)), k(3.8, full(1.333)), k(6.0, focus(0.5, 0.48, 1.42))])
say('n2', s['t'] + 0.35)

# 2 — busca (close)
shot(2.5, layout='full', src='search', ss=1.7, speed=1.25, trans='whip',
     cam=[k(0, cam(1.5, 1230, 300)), k(2.5, cam(1.6, 1240, 305))])

# 3 — aula + anotação
s = shot(6.0, layout='laptop', src='lesson', ss=2.4, trans='whip',
         cam=[k(0, full(1.25, 14, 0)), k(1.4, full(1.333)), k(3.0, focus(0.34, 0.62, 1.7)), k(6.0, focus(0.36, 0.66, 1.85))])
say('n3', s['t'] + 0.35)

# 4 — prova (modo estudo)
s = shot(5.0, layout='laptop', src='quiz', ss=8.6, trans='whip',
         cam=[k(0, cam(0.66, 960 - 410 / 0.66, 505, 18, 0)), k(1.9, cam(0.7, 960 - 410 / 0.7, 500, 10, 0)), k(3.0, full(1.333)), k(5.0, focus(0.4, 0.62, 1.55))],
         title={'text': 'Provas e simulados.', 'size': 92, 'xy': (110, 380), 'in': 0.15, 'out': 2.6, 'maxw': 620})
say('n4', s['t'] + 0.4)

# 5 — cards do resultado
shot(3.5, layout='cards', src='result', ss=2.0, trans='fade',
     cards=[{'crop': [0.04, 0.21, 0.745, 0.53], 'src_t': 2.17, 'w': 1180, 'xy': [960, 400], 'in': 0.05},
            {'crop': [0.04, 0.55, 0.96, 0.665], 'src_t': 2.17, 'w': 1320, 'xy': [960, 760], 'in': 0.45, 'drift': 4}])

# 6 — flashcards
s = shot(4.0, layout='laptop', src='flash', ss=4.2, speed=1.5, trans='whip',
         cam=[k(0, full(1.2, -16, 0)), k(1.5, full(1.333)), k(4.0, focus(0.5, 0.55, 1.5))])
say('n5', s['t'] + 0.3)

# 7 — cards do desempenho
shot(3.5, layout='cards', src='desempenho', ss=6.0, trans='fade',
     cards=[{'crop': [0.04, 0.33, 0.96, 0.80], 'src_t': 6.36, 'w': 1240, 'xy': [960, 410], 'in': 0.05},
            {'crop': [0.04, 0.815, 0.96, 0.975], 'src_t': 6.36, 'w': 1420, 'xy': [960, 830], 'in': 0.45, 'drift': 4}])

# 8 — montagem rápida
s = shot(1.5, layout='full', src='agenda', ss=2.4, trans='whip', cam=[k(0, cam(1.05, 960, 540)), k(1.5, cam(1.12, 960, 540))])
say('n6', s['t'] + 0.3)
shot(1.5, layout='full', src='lives', ss=0.8, trans='whip', cam=[k(0, cam(1.12, 960, 520)), k(1.5, cam(1.05, 960, 540))])
shot(1.5, layout='full', src='podcast', ss=1.0, trans='whip', cam=[k(0, cam(1.05, 960, 540)), k(1.5, cam(1.12, 960, 520))])
shot(1.5, layout='full', src='material', ss=3.0, trans='whip', cam=[k(0, cam(1.12, 960, 560)), k(1.5, cam(1.05, 960, 540))])
shot(1.5, layout='full', src='certs', ss=1.0, trans='whip', cam=[k(0, cam(1.05, 960, 540)), k(1.5, cam(1.12, 960, 540))])

# 9 — claro / escuro
shot(3.5, layout='laptop', src='theme', ss=1.7, trans='whip',
     cam=[k(0, full(1.333)), k(3.5, cam(0.72, 960 - 400 / 0.72, 500, 14, 0))],
     title={'text': 'Claro ou escuro.', 'size': 92, 'xy': (110, 400), 'in': 2.0, 'out': 3.6, 'maxw': 600})

# 10 — celular
s = shot(4.5, layout='phone', src='mobile', ss=0.6, trans='whip', bgzoom=True,
         cam=[k(0, cam(0.96, 960 - 380, 540, -30, 0)), k(2.0, cam(1.0, 960 - 380, 540, -10, 0)), k(4.5, cam(1.03, 960 - 380, 535, -4, 0))],
         title={'text': 'No celular, também.', 'size': 92, 'xy': (110, 400), 'in': 0.3, 'out': 4.6, 'maxw': 560})
say('n7', s['t'] + 0.5)
shot(3.0, layout='phone', src='mobile_lesson', ss=0.5, trans='fade',
     cam=[k(0, cam(1.0, 960, 540, 22, 0)), k(3.0, cam(1.06, 960, 530, 6, 0))])

# 11 — encerramento
s = shot(5.0, layout='kinetic', bg='black', trans='fade',
         logo={'t': 0.2, 'w': 620, 'y': 350, 'lines': [{'text': 'Portal do Aluno', 'y': 550, 'size': 64, 'd': 0.4},
                                                        {'text': '[ENDEREÇO DO PORTAL]', 'y': 650, 'size': 32, 'weight': 'Medium', 'color': [200, 200, 205], 'd': 0.9}]})
say('n8', s['t'] + 0.6)

json.dump({'total': round(T, 3), 'shots': shots, 'voice': voice}, open(os.path.join(HERE, 'plan2.json'), 'w'), ensure_ascii=False, indent=1)
print('total', round(T, 2))
for v in voice: print(v['id'], v['t'], '->', round(v['t'] + v['dur'], 2))
