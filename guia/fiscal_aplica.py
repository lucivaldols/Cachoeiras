# Aplica o que o agente fiscal achou e dá para mudar nos dados do jogo (25/12/2026):
# placa ou objeto de missão dentro de casa ou em cima da via, e pessoa parada no meio da rua -> vai para o ponto livre mais perto.
# Ponto de missão (gatilho invisível) não muda. Uso: py -I fiscal_aplica.py fiscal/fiscal_jogo.json
import json, sys, os, shutil
J = json.load(open(sys.argv[1], encoding='utf-8'))
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Jogo_Godot', 'data')
H = json.load(open(os.path.join(D, 'historia.json'), encoding='utf-8')); N = json.load(open(os.path.join(D, 'npcs.json'), encoding='utf-8'))
mud = []
for m in J.get('mover', []):
    if not m.get('novo'): continue
    x, y, z = m['novo']
    if m['tipo'] == 'coisa':
        c = H['lugares'][m['id']]['coisas'][m['j']]; c['x'], c['y'], c['z'] = x, y, z; mud.append(f"{m['id']} {c['m']} -> {x}, {z}")
    elif m['tipo'] == 'npc':
        n = N[m['id']]; n['x'], n['z'] = x, z
        if 'y' in n: n['y'] = y
        mud.append(f"pessoa {m['id']} -> {x}, {z}")
if mud:
    for f, d in (('historia.json', H), ('npcs.json', N)):
        bk = os.path.join(D, '..', '..', 'guia', 'v', 'antes_' + f)
        if not os.path.exists(bk): shutil.copy(os.path.join(D, f), bk)
        json.dump(d, open(os.path.join(D, f), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('\n'.join(mud) or 'nada a mover')
