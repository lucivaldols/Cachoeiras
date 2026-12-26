"""Confere a lógica das missões (data/missoes.json) contra os dados do jogo e o mapa do Blender.
Uso: py -I -X utf8 audita_missoes.py   -> lista PROBLEMA/AVISO e o resumo."""
import json, os, numpy as np
from collections import Counter
D = os.path.dirname(os.path.abspath(__file__)); DD = D + '/../Jogo_Godot/data'
ler = lambda a: json.load(open(f'{DD}/{a}', encoding='utf-8'))
MS = ler('missoes.json'); NP = ler('npcs.json'); H = ler('historia.json'); MP = ler('mapa.json'); CH = ler('chefes.json')
LJ = ler('loja.json') if os.path.exists(f'{DD}/loja.json') else {}
G = np.load(f'{D}/v/mundo_glb.npz'); Hg, W, P, T, C = G['H'], G['W'], G['P'], G['T'], G['C']
OX, OZ, PS = float(G['OX']), float(G['OZ']), float(G['PASSO'])
pontos = dict(MP.get('pontos', {})); pontos.update({k: [l['x'], l['y'], l['z']] for k, l in H['lugares'].items()})
npcs = {n['id'] for n in (NP if isinstance(NP, list) else NP.get('npcs', NP.values()))} if not isinstance(NP, dict) or 'npcs' in NP else set(NP)
ids = [m['id'] for m in MS]; probl = []; aviso = []
def P_(s): probl.append(s)
for k, v in Counter(ids).items():
    if v > 1: P_(f'id repetido: {k} ({v}x)')
def cel(x, z): return int((z - OZ) / PS), int((x - OX) / PS)
for m in MS:
    i = m['id']
    for r in [x for x in str(m.get('requer', '')).split(',') if x]:
        if r not in ids: P_(f'{i}: requer "{r}" que não existe')
    if m.get('dono') and npcs and m['dono'] not in npcs: P_(f'{i}: dono "{m["dono"]}" não é NPC')
    for c in ('titulo', 'objetivo', 'oferta'):
        if not str(m.get(c, '')).strip(): P_(f'{i}: sem {c}')
    if int(m.get('total', 1)) < 1: P_(f'{i}: total < 1')
    t = m['tipo']
    if t == 'local':
        alvos = [a for a in str(m['alvo']).split(',') if a]
        if int(m.get('total', 1)) != len(alvos): aviso.append(f'{i}: total {m.get("total")} mas {len(alvos)} lugares')
        for a in alvos:
            if a not in pontos: P_(f'{i}: lugar "{a}" não existe no mapa'); continue
            x, y, z = pontos[a]; j, k = cel(x, z)
            if not (0 <= j < Hg.shape[0] and 0 <= k < Hg.shape[1]): P_(f'{i}: "{a}" fora do mapa ({x:.0f},{z:.0f})'); continue
            ch = float(Hg[j, k])
            if W[j, k] > ch + 1.2: aviso.append(f'{i}: "{a}" dentro d\'água fundo ({W[j,k]-ch:.1f} m) em ({x:.0f},{z:.0f})')
            if abs(y - ch) > 4: aviso.append(f'{i}: "{a}" altura {y:.1f} longe do chão {ch:.1f} em ({x:.0f},{z:.0f})')
            if C[j, k]: aviso.append(f'{i}: "{a}" em cima de construção ({x:.0f},{z:.0f})')
            jj, kk = slice(max(0, j - 10), j + 11), slice(max(0, k - 10), k + 11)
            if not (P[jj, kk].any() or T[jj, kk].any()): aviso.append(f'{i}: "{a}" a mais de 40 m de rua ou trilha ({x:.0f},{z:.0f})')
    elif t == 'chefe':
        if m['alvo'] not in CH: P_(f'{i}: chefe "{m["alvo"]}" não existe em chefes.json')
    elif t == 'compra':
        for a in [x for x in str(m['alvo']).split(',') if x]:
            if LJ and a not in LJ and a != '*': P_(f'{i}: item "{a}" não existe na loja')
# ordem: cada requer precisa vir de missão alcançável (sem ciclo)
pega = {m['id']: [x for x in str(m.get('requer', '')).split(',') if x] for m in MS}; ok = set()
for _ in range(len(MS)):
    for k, r in pega.items():
        if k not in ok and all(x in ok for x in r): ok.add(k)
for k in pega:
    if k not in ok: P_(f'{k}: nunca libera (ciclo ou requer impossível)')
for s in probl: print('PROBLEMA', s)
for s in aviso: print('AVISO   ', s)
print(f'{len(MS)} missões; {len(probl)} problemas; {len(aviso)} avisos; tipos {dict(Counter(m["tipo"] for m in MS))}')
