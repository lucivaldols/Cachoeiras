"""Ruas com medida padrao: leito de paralelepipedo 10 cm abaixo da calcada, guia de concreto dos dois lados.

As linhas das ruas (OpenStreetMap) e as casas (Microsoft) nao batem: a rua passava por dentro de casas.
As casas ficam onde estao (sao o desenho real da vila); a rua anda para o meio entre elas e,
onde nao cabe, a casa perde o pedaco que invade a calcada.
"""
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from scipy.ndimage import gaussian_filter1d

# meia largura do leito e largura da calcada, em metros
PRINCIPAL = (3.5, 1.5)      # rua principal: leito de 7 m + calcadas de 1,5 m
SECUNDARIA = (2.75, 1.2)    # rua secundaria: leito de 5,5 m + calcadas de 1,2 m
TERRA = 0.0                 # rua de terra: sem calcada nem guia
DEGRAU = 0.10               # a calcada fica 10 cm acima do leito
GUIA = 0.12                 # largura da guia de concreto
FOLGA = 0.3                 # espaco livre entre a calcada e a parede


def medida(w, terra):
    meia, calc = PRINCIPAL if w > 4 else SECUNDARIA
    return meia, (TERRA if terra else calc)


def _juncoes(linhas):
    """pontos onde uma rua encontra outra (cruzamento ou ponta encostada)"""
    J = []
    for i, a in enumerate(linhas):
        for j, b in enumerate(linhas):
            if j <= i:
                continue
            x = a.intersection(b)
            J += [np.array(g.coords[0]) for g in getattr(x, 'geoms', [x]) if not x.is_empty and g.geom_type == 'Point']
        for p in (a.coords[0], a.coords[-1]):
            for j, b in enumerate(linhas):
                if j != i and b.distance(Point(p)) < 1.5:
                    J.append(np.array(p))
    return J


def _raio(p, n, casas, ate=14.0):
    """distancia ate a parede mais perto na direcao n (ou None)"""
    r = LineString([p + n * 0.05, p + n * ate]).intersection(casas)
    if r.is_empty:
        return None
    return min(Point(p).distance(Point(c)) for g in getattr(r, 'geoms', [r]) for c in g.coords)


def recentrar(RUAS, casas_polys, passo=2.0, limite=4.0):
    casas = shapely.union_all([c.buffer(0) for c in casas_polys])
    linhas = [LineString(q) for q, *_ in RUAS]
    J = _juncoes(linhas)
    novas, mudou = [], []
    for (q, w, terra, nome), L in zip(RUAS, linhas):
        meia, calc = medida(w, terra)
        quer = meia + calc + FOLGA
        n = max(int(L.length // passo), 2)
        P = np.array([L.interpolate(t * L.length / n).coords[0] for t in range(n + 1)])
        T = np.gradient(P, axis=0)
        T /= np.hypot(*T.T)[:, None] + 1e-9
        N = np.c_[-T[:, 1], T[:, 0]]
        s = np.zeros(len(P))
        for k, (p, nn) in enumerate(zip(P, N)):
            de, dd = _raio(p, nn, casas), _raio(p, -nn, casas)
            if de is not None and dd is not None and de + dd < 2 * quer:
                s[k] = (de - dd) / 2                       # nao cabe: fica no meio
            elif de is not None and de < quer:
                s[k] = -(quer - de) if dd is None else -min(quer - de, max(dd - quer, 0))
            elif dd is not None and dd < quer:
                s[k] = (quer - dd) if de is None else min(quer - dd, max(de - quer, 0))
        s = np.clip(gaussian_filter1d(s, 2.0, mode='nearest'), -limite, limite)
        if J:   # perto dos cruzamentos a rua nao se mexe, para continuar ligada
            dj = np.array([min(np.hypot(*(p - j)) for j in J) for p in P])
            s *= np.clip((dj - 5.0) / 9.0, 0, 1) ** 2 * (3 - 2 * np.clip((dj - 5.0) / 9.0, 0, 1))
        Q = P + N * s[:, None]
        novas.append((Q, meia, terra, nome))
        mudou.append(float(np.abs(s).max()))
    # as pontas que encostavam em outra rua voltam a encostar (e passam 30 cm, para o cruzamento fechar)
    novas_l = [LineString(q) for q, *_ in novas]
    for i, ((q, *_), L) in enumerate(zip(novas, linhas)):
        for ponta, dentro in ((0, 1), (-1, -2)):
            p0 = Point(L.coords[ponta])
            outros = [j for j, b in enumerate(linhas) if j != i and b.distance(p0) < 1.5]
            if not outros:
                continue
            j = min(outros, key=lambda j: linhas[j].distance(p0))
            alvo = novas_l[j].interpolate(novas_l[j].project(Point(q[ponta])))
            a = np.array(alvo.coords[0])
            d = a - q[dentro]
            q[ponta] = a + d / (np.hypot(*d) + 1e-9) * 0.3
    return novas, mudou


def encostar(RUAS, x, z, g, longe=4.0, cenario=False):
    """carro parado perto da rua: vai para o leito, encostado na guia, na direcao da rua"""
    o = np.array([x, z], float)
    q, m, t, _ = min(RUAS, key=lambda r: LineString(r[0]).distance(Point(o)))
    L = LineString(q)
    if L.distance(Point(o)) > m + longe:
        return x, z, g
    d = L.project(Point(o))
    a, b = np.array(L.interpolate(d - 2).coords[0]), np.array(L.interpolate(d + 2).coords[0])
    u = (b - a) / np.hypot(*(b - a))
    n = np.array([-u[1], u[0]])
    c = np.array(L.interpolate(d).coords[0])
    lado = 1 if (o - c) @ n > 0 else -1
    p = c + n * lado * (m - 1.15)
    e = float(np.degrees(np.arctan2(-u[1], u[0]) if cenario else np.arctan2(u[0], u[1])))   # cenario: angulo do casas.carro
    for cand in (e, e + 180):      # o eixo do carro do cenario segue g; fica o sentido mais parecido
        if abs(((g - cand + 180) % 360) - 180) < 90:
            e = cand
    return float(p[0]), float(p[1]), e


def corredor(RUAS):
    """leito (sem calcada) e leito + calcada"""
    leito = shapely.union_all([LineString(q).buffer(m) for q, m, t, _ in RUAS])
    tudo = shapely.union_all([LineString(q).buffer(m + medida(8.4 if m > 3 else 6, t)[1]) for q, m, t, _ in RUAS])
    return leito, tudo


def aparar(polis, tudo, minimo=9.0):
    """tira de cada casa o pedaco que entra na calcada; devolve polis novo e quantas mexeu"""
    livre = tudo.buffer(FOLGA, join_style='mitre')
    novo, cortadas, tiradas = {}, 0, 0
    for i, P in polis.items():
        if not P.intersects(livre):
            novo[i] = P
            continue
        R = P.difference(livre)
        partes = sorted(getattr(R, 'geoms', [R]), key=lambda g: -g.area)
        if partes and partes[0].area >= max(minimo, P.area * 0.4):
            novo[i] = partes[0].simplify(0.05)
            cortadas += 1
        else:
            tiradas += 1
    return novo, cortadas, tiradas


def malha(M, K, RUAS, leito, at, extra=None, fora=None, cor_calcada='#d3ccbf', cor_guia='#ecebe4'):
    """calcada (topo + guia) como malha e colisao; devolve a area da calcada"""
    calc = shapely.union_all([LineString(q).buffer(m + medida(8.4 if m > 3 else 6, t)[1]) for q, m, t, _ in RUAS if not t])
    if extra is not None:
        calc = calc.union(extra)
    calc = calc.difference(leito)
    if fora is not None:
        calc = calc.difference(fora)
    pedacos = [g for g in getattr(calc, 'geoms', [calc]) if g.area > 0.5]
    tri = 0
    for P in pedacos:
        P = shapely.segmentize(P.simplify(0.05), 1.0)
        T = shapely.constrained_delaunay_triangles(P)
        for t in T.geoms:
            c = np.array(t.exterior.coords)[:3]
            pts = np.array([[x, at(x, z) + DEGRAU, z] for x, z in c])
            n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
            if n[1] < 0:
                pts = pts[[0, 2, 1]]
                n = -n
            n /= np.linalg.norm(n) + 1e-9
            k = M.chave(*pts[:, [0, 2]].mean(0))
            M.poe(k, pts, n, pts[:, [0, 2]] * 0.5, [0, 2, 1], cor_calcada, K.CIMENTO)
            M.bate(k, pts)
            tri += 1
        # guia: face de pe onde a calcada encosta no leito, com uma faixa de concreto em cima
        for anel in [P.exterior] + list(P.interiors):
            C = np.array(anel.coords)
            for a, b in zip(C[:-1], C[1:]):
                m = (a + b) / 2
                if leito.distance(Point(m)) > 0.05:
                    continue
                L = np.hypot(*(b - a))
                if L < 1e-3:
                    continue
                u = (b - a) / L
                lado = np.array([-u[1], u[0]])
                if not leito.contains(Point(m + lado * 0.2)):   # o eixo v do Quadro tem de apontar para o leito
                    a, b, u = b, a, -u
                ya, yb = at(*a), at(*b)
                base = min(ya, yb)
                z = K.Quadro(M, m, u, base)
                hy = max(ya, yb) - base
                z.caixa(-L / 2 - .01, L / 2 + .01, -GUIA, 0.0, -.08, DEGRAU + hy + .012, cor_guia, K.CIMENTO, 'ft')
                z.bate_caixa(-L / 2, L / 2, -GUIA, 0.0, -.08, DEGRAU + hy, rampa=.12)
    return calc, tri
