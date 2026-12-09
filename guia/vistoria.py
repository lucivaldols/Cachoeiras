"""Vistoria: placas, objetos, lugares e pessoas em cima da rua de pedra, da estrada de terra ou da trilha.
Uso: python vistoria.py   (sai com 1 se achar algo)"""
import json, os, sys, numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); J = os.path.join(D, '..', 'Jogo_Godot')
ler = lambda n: json.load(open(f'{J}/data/{n}.json', encoding='utf-8'))
M = ler('mapa'); H = ler('historia'); N = ler('npcs')
o = np.array(M['origem'], float); tam = (np.array(M['celulas'], float) - 1) * M['passo']
piso = np.asarray(Image.open(f'{J}/textures/piso.png').convert('RGB'), float) / 255
pint = np.asarray(Image.open(f'{J}/textures/pintura.png').convert('RGB'), float) / 255
def px(img, x, z):
    u = (np.array([x, z]) - o) / tam; h, w = img.shape[:2]
    i, j = int(u[1] * h), int(u[0] * w)
    return img[min(max(i, 0), h - 1), min(max(j, 0), w - 1)]
cam = np.array(M['caminho'], float)
def dist_trilha(x, z):
    a, b = cam[:-1], cam[1:]; d = b - a; t = np.clip(((np.array([x, z]) - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
    return float(np.min(np.linalg.norm(a + d * t[:, None] - [x, z], axis=1)))
def onde(x, z, folga=1.2):
    """o que há embaixo (rua, estrada, trilha) olhando o ponto e um anel em volta"""
    achou = set()
    for dx, dz in [(0, 0)] + [(folga * np.cos(a), folga * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)]:
        q = px(piso, x + dx, z + dz); m = px(pint, x + dx, z + dz)
        if q[0] > .5 and q[1] < .5 and q[2] < .5: achou.add('rua de pedra')
        if m[0] > .6 and q.sum() < .5 and dx == 0: achou.add('terra (estrada?)')
    if dist_trilha(x, z) < 1.6: achou.add('trilha')
    return achou
def livre(x, z, folga):
    return not onde(x, z, folga)
def calcada(x, z):
    q = px(piso, x, z); return q[1] > .5 and q[2] < .5
def afastar(x, z, folga=1.0, longe=9.0):
    """ponto livre mais perto: primeiro calçada/laje (rua da vila), senão chão comum (trilha, estrada)"""
    if livre(x, z, folga): return x, z
    for so_calcada in (True, False):
        for r in np.arange(.5, longe + .01, .5):
            for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):
                cx, cz = round(x + r * np.cos(a), 1), round(z + r * np.sin(a), 1)
                if livre(cx, cz, folga) and (calcada(cx, cz) or not so_calcada): return cx, cz
    return x, z
def vistoria():
    M, H, N = ler('mapa'), ler('historia'), ler('npcs'); itens = []
    for p in M['props']:
        if p['m'] != 'cenarios/Ponte': itens.append((p['m'], p['x'], p['z']))
    for p in M['placas']: itens.append(('placa ' + p['t'], p['x'], p['z']))
    for k, l in H['lugares'].items():
        for c in l['coisas']: itens.append((f"{k}: {c.get('m', c.get('t', '?'))}", c['x'], c['z']))
    for k, n in N.items(): itens.append(('pessoa ' + k, n['x'], n['z']))
    ruins = [(n, x, z, onde(x, z)) for n, x, z in itens]
    ruins = [r for r in ruins if r[3] and not (r[3] == {'terra (estrada?)'})]
    for n, x, z, a in ruins: print(f'{n:40s} ({x:7.1f},{z:7.1f})  em: {", ".join(sorted(a))}')
    print(len(itens), 'itens,', len(ruins), 'em cima do caminho')
    return ruins
if __name__ == '__main__':
    sys.exit(1 if vistoria() else 0)
