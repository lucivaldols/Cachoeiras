"""O que é rua e onde a rua termina solta: usado pelo vila3d.py (que corrige) e pelo auditoria_ruas.py (que confere).

Rua = todo piso de calçamento (tipo 15 no shader) mais os pisos com nome de via (rua, estrada, travessa, largo, beco,
cruzamento, ramal, caminho, pedra do triângulo), menos calçada, meio-fio e canteiro. Assim o fiscal passa em todas.
"""
import re, numpy as np
from scipy.ndimage import binary_dilation, label, distance_transform_edt
from skimage.morphology import skeletonize

VIA = re.compile(r'^(rua|estrada|caminho|travessa|largo|beco|cruzamento|ramal|pedra do triangulo)\b', re.I)
NAO = re.compile(r'calcada|meio-fio|meios-fios|canteiro|pedras do|calcamento fino', re.I)   # a capa fina conta à parte


def e_rua(nomes, tipo, hz):
    """triângulos de pista (vetor booleano)"""
    via = np.array([bool(VIA.search(n)) and not NAO.search(n) for n in nomes])
    ok = np.array([not NAO.search(n) for n in nomes])
    return hz & (tipo != 14) & (via | ((tipo == 15) & ok))


def e_calcada_pedra(nomes, tipo):
    """rua calçada (precisa de meio-fio): não é de terra, nem estrada de fora"""
    return (tipo == 15) & np.array([not re.match(r'(estrada|caminho|ramal|pedra do triangulo)', n, re.I) and 'terra' not in n.lower() for n in nomes])


def pontas_soltas(RID, PAVE, CASA, S, X0, Z0, maximo=15.0):
    """Ponta de rua calçada que acaba a menos de `maximo` metros de outra rua, sem encostar nela.
    RID: id da rua por pixel (0 = nada); PAVE: pixel de rua calçada; CASA: parede/casa.
    Devolve [(xa, za, xb, zb, largura, id_de, id_para)] em metros do jogo."""
    M = RID > 0
    esq = skeletonize(M)
    viz = lambda E: sum(np.roll(np.roll(E, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)
    for _ in range(8):                       # tira os galhinhos dos cantos (até 4 m)
        n = viz(esq.astype(np.int8)); esq &= ~((n <= 1) & esq)
    n = viz(esq.astype(np.int8)); pontas = np.argwhere(esq & (n == 1))
    larg = distance_transform_edt(M) / S
    H_, W_ = M.shape; out = []
    for i, j in pontas:
        if not PAVE[i, j]: continue
        # direção: do esqueleto 3 m para trás até a ponta
        trilha = [(i, j)]; vis = {(i, j)}
        for _ in range(6):
            ci, cj = trilha[-1]; prox = [(ci + a, cj + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and 0 <= ci + a < H_ and 0 <= cj + b < W_ and esq[ci + a, cj + b] and (ci + a, cj + b) not in vis]
            if not prox: break
            trilha.append(prox[0]); vis.add(prox[0])
        d = np.array([i - trilha[-1][0], j - trilha[-1][1]], float)
        if np.hypot(*d) < 2: continue
        d /= np.hypot(*d); w = float(np.clip(larg[i, j] * 2, 2.5, 7.0)); dono = RID[i, j]; melhor = None
        for ang in np.radians([0, -12, 12, -25, 25]):
            dd = np.array([d[0] * np.cos(ang) - d[1] * np.sin(ang), d[0] * np.sin(ang) + d[1] * np.cos(ang)])
            saiu = None
            for k in range(1, int(maximo * S) + int(6 * S)):
                p = np.round(np.array([i, j]) + dd * k).astype(int)
                if not (0 <= p[0] < H_ and 0 <= p[1] < W_) or CASA[p[0], p[1]]: break
                if saiu is None:
                    if not M[p[0], p[1]]: saiu = p
                    continue
                if M[p[0], p[1]]:
                    if RID[p[0], p[1]] != dono and np.hypot(*(p - saiu)) / S <= maximo and (melhor is None or np.hypot(*(p - saiu)) < melhor[0]):
                        melhor = (np.hypot(*(p - saiu)), saiu, p, RID[p[0], p[1]])
                    break
            if melhor is not None and ang == 0: break
        if melhor is None or melhor[0] / S < 0.6: continue
        _, a, b, para = melhor
        out.append((X0 + (a[1] + .5) / S, Z0 + (a[0] + .5) / S, X0 + (b[1] + .5) / S, Z0 + (b[0] + .5) / S, w, int(dono), int(para)))
    return out


def sobrepostas(masks):
    """pares de ruas que ocupam o mesmo chão: {(a, b): pixels}"""
    ks = list(masks); out = {}
    for x in range(len(ks)):
        for y in range(x + 1, len(ks)):
            n = int((masks[ks[x]] & masks[ks[y]]).sum())
            if n >= 8: out[(ks[x], ks[y])] = n
    return out


def _pixels(t, X0, Z0, S, W_, H_):
    """pixels (i, j) cujo centro cai dentro do triângulo t (3x3) e a altura do plano neles"""
    px = (t[:, 0] - X0) * S; pz = (t[:, 2] - Z0) * S
    j0, j1 = int(max(np.floor(px.min()), 0)), int(min(np.ceil(px.max()), W_ - 1)); i0, i1 = int(max(np.floor(pz.min()), 0)), int(min(np.ceil(pz.max()), H_ - 1))
    if j1 < j0 or i1 < i0: return None
    jj, ii = np.meshgrid(np.arange(j0, j1 + 1) + .5, np.arange(i0, i1 + 1) + .5)
    d = (pz[1] - pz[2]) * (px[0] - px[2]) + (px[2] - px[1]) * (pz[0] - pz[2])
    if abs(d) < 1e-9: return None
    a = ((pz[1] - pz[2]) * (jj - px[2]) + (px[2] - px[1]) * (ii - pz[2])) / d
    b = ((pz[2] - pz[0]) * (jj - px[2]) + (px[0] - px[2]) * (ii - pz[2])) / d
    c = 1 - a - b; m = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
    if not m.any(): return None
    return (ii[m] - .5).astype(int), (jj[m] - .5).astype(int), (a * t[0, 1] + b * t[1, 1] + c * t[2, 1])[m]


def camada_de_cima(tris, X0, Z0, S, W_, H_, folga=0.04):
    """Calçamento em duas camadas (uma rua por cima da outra, ou a mesma rua dobrada): devolve, para cada triângulo,
    quanto ele fica acima da camada mais baixa no mesmo lugar (mediana, em metros). > folga = camada de cima."""
    ZMIN = np.full((H_, W_), np.inf, np.float32); px = []
    for t in tris:
        q = _pixels(t, X0, Z0, S, W_, H_); px.append(q)
        if q is not None: i, j, y = q; np.minimum.at(ZMIN, (i, j), y.astype(np.float32))
    acima = np.zeros(len(tris), np.float32)
    for k, (t, q) in enumerate(zip(tris, px)):
        if q is None:                                     # triângulo menor que um pixel: usa o centro
            cx, cz, cy = t[:, 0].mean(), t[:, 2].mean(), t[:, 1].mean(); i, j = int((cz - Z0) * S), int((cx - X0) * S)
            if 0 <= i < H_ and 0 <= j < W_ and np.isfinite(ZMIN[i, j]): acima[k] = cy - ZMIN[i, j]
        else:
            i, j, y = q; acima[k] = float(np.median(y - ZMIN[i, j]))
    return acima, ZMIN


def cobertura(tris, X0, Z0, S, W_, H_):
    """pixels (0,5 m) cujo centro está coberto por algum triângulo, e a altura mais baixa ali"""
    Z = np.full((H_, W_), np.inf, np.float32)
    for t in tris:
        q = _pixels(t, X0, Z0, S, W_, H_)
        if q is not None: i, j, y = q; np.minimum.at(Z, (i, j), y.astype(np.float32))
    return np.isfinite(Z), Z
