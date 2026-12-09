"""Corpo-base Roblox (1,80 m, frente = -Y, lado esquerdo do personagem = +X): cabeca, cabelo, barba, maos."""
from lib import *


def strip(S, uv, w, t, b=None, closed=False):
    """fita em relevo acompanhando uma linha (u, v) da superficie"""
    uv = np.asarray(uv, float); b = b or min(w * .25, .003)
    d = unit(np.roll(uv, -1, 0) - np.roll(uv, 1, 0)) if closed else unit(np.gradient(uv, axis=0))
    nn = np.stack([-d[:, 1], d[:, 0]], 1); xs = A([w/2, w/2, w/2 - b, 0, -w/2 + b, -w/2, -w/2]); hs = A([-.002, t*.65, t, t*1.05, t, t*.65, -.002])
    G = []
    for i, p in enumerate(uv):
        h = hs if closed or 0 < i < len(uv) - 1 else np.full(7, -.002)
        G.append(S.map(p + nn[i] * xs[:, None], h))
    if closed: G.append(G[0])
    G = A(G); m, n = G.shape[:2]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[:, 3], axis=0), axis=1))])
    F = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(m-1) for j in range(n-1)]
    P = G.reshape(-1, 3); k = (m-1)//2; f = F[k*(n-1) + 2]; q = np.cross(P[f[1]] - P[f[0]], P[f[3]] - P[f[0]])
    if q @ S.at(*uv[min(k, len(uv)-1)])[1] < 0: F = [g[::-1] for g in F]
    uvs = np.stack(np.broadcast_arrays(xs[None], L[:, None]), -1).reshape(-1, 2)
    return [tuple(p) for p in P], F, [[uvs[i] for i in f] for f in F]


def line(p, q, n=8): return np.linspace(p, q, n)
def both(g): return join([g, mir(g)])
def vof(S, z): return float(np.interp(z, S.P[:, 180, 2], S.V))
def cum(t):
    t = A(t); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(t, axis=0), axis=1))]); return d / d[-1]


# ---------------- cabeca
_f = np.linspace(-np.pi/2, np.pi/2, 400); _m = 4.2
_k = np.maximum(np.cos(_f), 0) ** (2/_m); _z = np.sign(np.sin(_f)) * np.abs(np.sin(_f)) ** (2/_m)
_d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_k) * .17, np.diff(_z) * .2))]); _q = np.linspace(0, _d[-1], 44)
_k, _z = np.interp(_q, _d, _k), np.interp(_q, _d, _z)
HZ0, HZ1 = 1.338, 1.745
_zz = (HZ0 + HZ1)/2 + _z * (HZ1 - HZ0)/2; _w = 1 + .035 * (1 - sm(1.40, 1.62, _zz))
HEAD = Surf(np.stack([0*_zz, 0*_zz - .008, _zz], 1), X, Y, np.maximum(_k * .170 * _w, 1e-4), np.maximum(_k * .168, 1e-4), 3.3, -90, vref=1.54)


def ss(n): return -np.cos(np.linspace(0, np.pi, n))


def band(S, xc, zc, a, lo, hi, off, ns=17, nt=7, rot=0., smax=1.):
    """faixa entre as curvas lo(s) e hi(s): olho, sobrancelha, boca, dentes, lingua"""
    s = ss(ns) * smax; t = np.linspace(0, 1, nt); L, H = lo(s), hi(s); H = np.maximum(H, L + 2e-4)
    x = np.broadcast_to(s * a, (nt, ns)); y = L + (H - L) * t[:, None]
    e = np.sqrt(np.clip(np.sin(np.pi * t)[:, None] * np.sqrt(np.maximum(1 - (s/smax)**2, 0)), 0, 1))
    c, n = math.cos(rot), math.sin(rot); uv = np.stack([xc + x*c - y*n, zc + x*n + y*c], -1).reshape(-1, 2)
    P = S.map(uv, (off[0] + (off[1] - off[0]) * e).ravel())
    F = [(j*ns+i, j*ns+i+1, (j+1)*ns+i+1, (j+1)*ns+i) for j in range(nt-1) for i in range(ns-1)]
    u = np.stack([x, y], -1).reshape(-1, 2)
    return [tuple(p) for p in P], F, [[u[i] for i in f] for f in F]


def rt(s): return np.sqrt(np.maximum(1 - s*s, 0))
def ell(b): return (lambda s: -b * rt(s)), (lambda s: b * rt(s))
EX, EZ, MZ = .0535, 1.556, 1.437


def eye(side, st, k=1.):
    if st == 'aberto': return band(HEAD, side*EX, EZ, .0165*k, *ell(.0285*k), (-.0006, .0055), 15, 9)
    if st == 'grande': return band(HEAD, side*EX, EZ + .003, .0180*k, *ell(.0315*k), (-.0006, .0055), 15, 9)
    if st == 'bravo': return band(HEAD, side*EX, EZ - .003, .0175*k, ell(.0265)[0], lambda s: np.minimum(.0265*rt(s), .010 + side*s*.010), (-.0006, .0055), 15, 9)
    if st == 'feliz': th = lambda s: .0046 * rt(s)**.6; c = lambda s: .004 - .019*s*s
    else: th = lambda s: .0040 * rt(s)**.6; c = lambda s: -.012 + .008*s*s
    return band(HEAD, side*EX, EZ, .0225, lambda s: c(s) - th(s), lambda s: c(s) + th(s), (-.0006, .0048), 15, 9)


def glint(side, st):
    k = {'aberto': 1, 'grande': 1.1, 'bravo': .8}.get(st, .01); dz = -.010 if st == 'bravo' else 0; on = k > .1
    big = band(HEAD, side*EX + .0045, EZ + .0115 + dz, .0056*k, *ell(.0082*k), (.0040, .0068) if on else (-.004, -.004), 9, 5)
    sml = band(HEAD, side*EX - .0060, EZ - .0125, .0026*k, *ell(.0036*k), (.0040, .0062) if on else (-.004, -.004), 7, 5)
    return join([big, sml])


def brow(side, st, thick=1.):
    dz, rot, arch = {'bravo': (-.017, .42, .002), 'grande': (.013, .06, .009), 'feliz': (.006, -.02, .009)}.get(st, (0, -.04, .007))
    c = lambda s: arch * (1 - s*s); th = lambda s: .0086 * thick * (1 - .35*(side*s + 1)/2) * np.maximum(1 - np.abs(s)**5, 0) ** .5
    return band(HEAD, side*.0565, 1.612 + dz, .031, lambda s: c(s) - th(s), lambda s: c(s) + th(s), (-.001, .0085), 15, 7, rot * side)


MOUTH = {'sorriso': (.066, lambda s: .016 + .011*s*s, lambda s: .027 - .064*np.maximum(1 - np.abs(s)**2.3, 0)),
         'surpresa': (.034, lambda s: -.004 + .030*rt(s), lambda s: -.004 - .038*rt(s)),
         'fechada': (.050, lambda s: .0015 + .012*s*s + .0022*rt(s), lambda s: .0015 + .012*s*s - .0022*rt(s)),
         'bravo': (.056, lambda s: .014*np.maximum(1 - s**6, 0)**.5 - .004*s*s - .004, lambda s: -.022*np.maximum(1 - s**6, 0)**.5 - .004*s*s - .004)}


def mouth(st, part, k=1.):
    a, hi, lo = MOUTH[st]; a *= k; h = lambda s: hi(s) * k; l = lambda s: lo(s) * k
    if part == 'boca': return band(HEAD, 0, MZ, a, l, h, (-.0005, .0016), 25, 9)
    if part == 'dentes':
        if st == 'bravo': return band(HEAD, 0, MZ, a, lambda s: l(s) + .0035, lambda s: h(s) - .003, (.0012, .0052), 25, 5, smax=.95)
        e = .017 * k if st != 'fechada' else 0; w = .93 if st != 'surpresa' else .72
        off = (.0012, .0052) if st != 'fechada' else (-.003, -.003)
        return band(HEAD, 0, MZ, a, lambda s: np.minimum(np.maximum(l(s) + .003, h(s) - .0015 - e), h(s) - .0012), lambda s: h(s) - .001, off, 25, 5, smax=w)
    g = .023 * k if st in ('sorriso', 'surpresa') else 0; off = (.0012, .0058) if g else (-.003, -.003)
    return band(HEAD, 0, MZ, a, lambda s: l(s) + .002, lambda s: np.minimum(l(s) + .002 + g * rt(s/.62), h(s) - .019*k), off, 17, 5, smax=.62)


def gap_line(st):
    """riscos entre os dentes cerrados (so aparecem na cara brava)"""
    w = .0011; f = (.0035, .0062) if st == 'bravo' else (-.004, -.004)
    o = [band(HEAD, 0, MZ, .050, lambda s: 0*s - .0045 - w, lambda s: 0*s - .0045 + w, f, 17, 3)]
    for x in (-.034, -.017, 0, .017, .034): o.append(band(HEAD, x, MZ - .005, w*.7, lambda s: 0*s - .0135, lambda s: 0*s + .0135, f, 3, 5))
    return join(o)


_beard = None
def beard(st='sorriso'):
    global _beard
    if _beard is None:
        out = [(.240, 1.612), (.239, 1.52), (.232, 1.43), (.205, 1.362), (.13, 1.322), (.05, 1.312)]
        inn = [(.010, 1.491), (.040, 1.499), (.078, 1.488), (.097, 1.463), (.104, 1.430), (.122, 1.405), (.155, 1.414), (.190, 1.452), (.205, 1.53), (.209, 1.612)]
        r = [(0, 1.490)] + inn + out; o = catmull(r + [(0, 1.311)] + [(-x, z) for x, z in r[:0:-1]], 5, True)
        hh = [(0, 1.463), (.035, 1.468), (.068, 1.476), (.081, 1.462), (.077, 1.425), (.060, 1.392), (.036, 1.376), (.021, 1.379), (.013, 1.393)]
        _beard = fill2d([o, catmull(hh + [(0, 1.395)] + [(-x, z) for x, z in hh[:0:-1]], 5, True)], .0085)
    P, F, d = _beard; Q = P.copy(); r = P - A([0, MZ - .012]); near = 1 - sm(.06, .13, np.hypot(r[:, 0], r[:, 1])); dn = r[:, 1] < 0
    if st == 'surpresa': Q[:, 0] -= r[:, 0] * .34 * near; Q[:, 1] += np.where(dn, -.012, .006) * near
    if st == 'bravo': Q[:, 1] += np.where(dn, .004, 0) * near
    if st == 'fechada': Q[:, 1] += np.where(dn, .020, -.006) * near; Q[:, 0] -= r[:, 0] * .10 * near
    h = -.001 + .0115 * np.sqrt(np.clip(d / .012, 0, 1)) + .0008 * np.sin(P[:, 0]*420) * np.sin(P[:, 1]*380)
    return [tuple(p) for p in HEAD.map(Q, h)], F, [[P[i] for i in f] for f in F]


def ear():
    V, F, T_ = ball((.021, .036, .050), 18, 13); V = A(V)
    d = np.hypot((V[:, 1] + .002) / .022, (V[:, 2] - .004) / .032); k = V[:, 0] > 0
    V[k, 0] -= .015 * (1 - sm(.35, 1.0, d[k])); V[:, 1] *= 1 - .25 * sm(0, .05, -V[:, 2])
    return xf((V, F, T_), T(.176, .012, 1.545) @ R(-14, 'Z') @ R(-6, 'X'))


def head_skin():
    nose = xf(ball((.0225, .019, .0155), 16, 10), T(0, -.183, 1.508)); V = A(nose[0]); V[:, 2] -= np.abs(V[:, 0]) * .12
    neck = sweep([(0, .006, 1.29), (0, .004, 1.33), (0, 0, 1.37)], [(0, .098, .088), (.5, .084, .080), (1, .086, .082)], m=6).mesh(24, (False, False))
    return join([HEAD.mesh(48), (V, nose[1], nose[2]), neck, both(ear())])


# ---------------- cabelos
def hairline(u):
    return np.interp(np.abs(u), [0, .10, .150, .185, .205, .236, .25, .31, .345, .40, .6], [1.668, 1.662, 1.645, 1.625, 1.598, 1.592, 1.606, 1.606, 1.50, 1.425, 1.415])


def cap(off=.012, line_=hairline, dv=0., m=16, wave=None):
    """touca de cabelo rente a cabeca"""
    nu, G = 64, []; L0 = HEAD.L[22]
    for k in np.linspace(0, 1, m):
        r = []
        for q in np.linspace(-.5, .5, nu + 1)[:-1]:
            u = q * L0; z0 = float(line_(u)) + dv; v = z0 + (HEAD.V[-1] - .002 - z0) * k; p, n = HEAD.at(q * np.interp(v, HEAD.V, HEAD.L), v)
            r.append(p + n * ((off + (wave(u, v, p) if wave else 0)) * min(1, .05 + k * 8)))
        G.append(r)
    UV = np.stack(np.meshgrid(np.linspace(0, 1.2, nu+1), np.linspace(0, .4, m)), -1)
    return tube_grid(A(G), UV, (False, True))


def curl(p, n, r, rnd, N=12, M=8):
    g = ball((1, 1, 1), N, M); V = A(g[0]); ph = rnd.random(3) * 6.28
    k = 1 + .10*np.sin(2.2*V[:, 0] + ph[0]) * np.sin(2.4*V[:, 1] + ph[1]) + .06*np.sin(5*np.arctan2(V[:, 1], V[:, 0]) + 3*V[:, 2] + ph[2]) * np.sqrt(np.clip(1 - V[:, 2]**2, 0, 1))
    V = V * k[:, None] * r * A([1 + .28*rnd.random(), .92 + .12*rnd.random(), .88])
    return xf((V, g[1], [[q * r for q in f] for f in g[2]]), frame(p, n, unit(rnd.normal(size=3))))


def curls(seed=3, line_=hairline, rmin=.027, rmax=.039, off=.36, n=9000, gap=.60, N=12, M=8, keep=None):
    rnd = np.random.default_rng(seed); pts = []
    for _ in range(n):
        u, v = rnd.uniform(-.62, .62), rnd.uniform(1.42, HEAD.V[-1] - .001); L = np.interp(v, HEAD.V, HEAD.L)
        if abs(u) > L/2 or v < line_(u) + .010: continue
        p, nn = HEAD.at(u, v)
        if keep and not keep(p): continue
        r = rnd.uniform(rmin, rmax) * (1.14 if p[1] < -.06 and p[2] > 1.64 else 1)
        if v < 1.60: r = min(r, .030)
        if any(np.linalg.norm(p - q) < gap * (r + s) for q, _, s in pts): continue
        pts.append((p, nn, r))
    return join([curl(p + nn * r * off, nn, r, rnd, N, M) for p, nn, r in pts])


def puff(c, R3, n, seed, rmin=.026, rmax=.036):
    """tufo ou coque: cachos sobre um elipsoide"""
    rnd = np.random.default_rng(seed); o = [xf(ball(A(R3) * .88, 16, 10), T(*c))]; P = []
    for _ in range(6000):
        if len(P) >= n: break
        d = unit(rnd.normal(size=3)); p = A(c) + d * A(R3); r = rnd.uniform(rmin, rmax)
        if all(np.linalg.norm(p - q) > .72 * (r + s) for q, s in P): P.append((p, r)); o.append(curl(p, unit(d / A(R3)), r, rnd, 10, 7))
    return join(o)


# ---------------- juntas e maos (lado +X; palma virada para o corpo)
SHO, ELB, WRI = A([.245, 0, 1.222]), A([.395, .004, .985]), A([.405, -.005, .80])
HIP, KNE, ANK = A([.115, 0, .70]), A([.150, -.006, .445]), A([.185, .012, .13])
FY = [-.063, -.021, .021, .061]; FN = ['indicador', 'medio', 'anelar', 'minimo']; FL = [.104, .112, .106, .090]; FZ = [.702, .697, .700, .708]


def finger_pts(i):
    b = A([.404, FY[i] - .004, FZ[i]]); d = unit([-.10, FY[i] * .7, -1]); L = FL[i]; return [b, b + d*L*.40, b + d*L*.72, b + d*L]


THUMB = [A([.388, -.062, .772]), A([.372, -.098, .742]), A([.364, -.122, .712]), A([.360, -.139, .684])]


def finger(P, r):
    P = A(P); d = unit(P[-1] - P[-2]); a = unit(P[1] - P[0])
    t = [P[0] - a*.022, P[0], P[0]*.5 + P[1]*.5, P[1] - a*.006, P[1] + a*.006, P[1]*.5 + P[2]*.5, P[2] - d*.005, P[2] + d*.005, P[3] - d*r*.9, P[3] - d*r*.45, P[3] - d*r*.12, P[3]]
    k = [.92, 1.0, 1.0, .99, .99, .97, .96, .96, .93, .80, .50, .06]
    return sweep(t, [(q, r*x, r*x) for q, x in zip(cum(t), k)], hint=X, n=2.3).mesh(12)


def hand():
    palm = column([(.688, .404, -.002, .024, .070, 2.8), (.696, .404, -.002, .034, .083, 3), (.72, .404, -.002, .039, .086, 3), (.755, .404, -.003, .042, .080, 2.8),
                   (.785, .405, -.004, .050, .066, 2.4), (.81, .405, -.005, .058, .062, 2.2), (.83, .405, -.005, .062, .064, 2.2)], 16).mesh(28, (True, False))
    web = xf(ball((.030, .040, .034), 14, 9), T(.390, -.062, .762) @ R(30, 'X'))
    return palm, web, [finger(finger_pts(i), .0235 if i < 3 else .021) for i in range(4)], finger(THUMB, .0255)


ARM = sweep([(.372, 0, 1.10), (.386, .002, 1.04), (.396, .004, .985), (.403, 0, .91), (.405, -.004, .85), (.405, -.005, .805)],
            [(0, .094, .096), (.25, .098, .100), (.45, .099, .101), (.68, .090, .092), (.87, .070, .074), (1, .060, .064)], n=2.2, m=18, ref=180)
