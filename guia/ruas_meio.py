"""Caminho pelo MEIO de cada rua modelada (grade R do Blender: 1 = rua), para o teste ruas3.gd.
Cada rua do OSM só dá o começo e o fim; o caminho é o mais longe possível das bordas (A* com custo alto perto do meio-fio)."""
import json, heapq, numpy as np, os
from scipy.ndimage import distance_transform_edt
D = os.path.dirname(os.path.abspath(__file__))
G = np.load(f'{D}/v/mundo_glb.npz'); R = G['R']; FO = float(G['FO']); N = R.shape[0]
rua = R == 1
if os.path.exists(f'{D}/v/bloqueio.bin'):      # tg/obstaculos.gd: o que tem colisão em pé na rua (canteiro, poste, degrau)
    from scipy.ndimage import binary_dilation
    bl = np.fromfile(f'{D}/v/bloqueio.bin', np.uint8).reshape(N, N).astype(bool); rua &= ~binary_dilation(bl, iterations=1)
edt = distance_transform_edt(rua)
custo = np.where(rua, 1.0 + 6.0 / (edt + .5), np.inf)
def perto(x, z):
    i0, j0 = int(round(x - FO)), int(round(z - FO)); jj, ii = np.nonzero(rua[max(0, j0 - 15):j0 + 16, max(0, i0 - 15):i0 + 16])
    if not len(jj): return None
    k = np.argmin((jj + max(0, j0 - 15) - j0) ** 2 + (ii + max(0, i0 - 15) - i0) ** 2); return (jj[k] + max(0, j0 - 15), ii[k] + max(0, i0 - 15))
def astar(a, b):
    dist = {a: 0.0}; prev = {}; q = [(0.0, a)]
    while q:
        _, u = heapq.heappop(q)
        if u == b: break
        for dj, di, w in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            v = (u[0] + dj, u[1] + di)
            if not (0 <= v[0] < N and 0 <= v[1] < N) or not rua[v]: continue
            nd = dist[u] + w * custo[v]
            if nd < dist.get(v, 1e18): dist[v] = nd; prev[v] = u; heapq.heappush(q, (nd + np.hypot(v[0] - b[0], v[1] - b[1]), v))
    if b not in prev: return None
    p = [b]
    while p[-1] != a: p.append(prev[p[-1]])
    return p[::-1]
osm = json.load(open(f'{D}/v/ruas_osm.json', encoding='utf-8')); out = []
for r in osm:
    f = r['p']; a = perto(f[0], f[1]); b = perto(f[-2], f[-1])
    p = astar(a, b) if a is not None and b is not None and a != b else None
    if not p or len(p) < 10: out.append(dict(nome=r['nome'] + ' (linha OSM)', p=r['p'], folga=-1)); continue
    pts = []
    for j, i in p[::2]: pts += [round(FO + i, 1), round(FO + j, 1)]
    out.append(dict(nome=r['nome'], p=pts, folga=round(float(min(edt[j, i] for j, i in p)), 1)))
json.dump(out, open(f'{D}/v/_teste_ruas.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ruas pelo meio:', len(out), 'de', len(osm), '; mais estreitas:', sorted((o['folga'], o['nome']) for o in out)[:5])
