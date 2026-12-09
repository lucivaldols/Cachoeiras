"""Roupas, botas, mochila, cracha e relogio (geometria pura, sem objetos)."""
from corpo import *
from mathutils.bvhtree import BVHTree

TORSO = column([(.74, 0, 0, .214, .134, 3.6), (.80, 0, 0, .221, .139, 3.6), (.95, 0, 0, .231, .147, 3.6), (1.10, 0, 0, .244, .154, 3.6),
                (1.21, 0, 0, .248, .152, 3.5), (1.28, 0, 0, .226, .136, 3.2), (1.32, 0, 0, .165, .108, 2.8), (1.345, 0, 0, .095, .085, 2.2)], 34, vref=1.0)
VEST = column([(.765, 0, 0, .256, .172, 3.8), (.80, 0, 0, .254, .170, 3.8), (.95, 0, 0, .255, .172, 3.8), (1.10, 0, 0, .266, .177, 3.8),
               (1.215, 0, 0, .268, .174, 3.6), (1.285, 0, 0, .246, .156, 3.3), (1.322, 0, 0, .195, .130, 3), (1.336, 0, 0, .155, .112, 2.6)], 40, vref=1.0)
LEG = column([(.243, .176, 0, .117, .122, 2.5), (.285, .172, 0, .126, .130, 2.5), (.335, .165, 0, .115, .122, 2.6), (.45, .150, -.004, .113, .124, 2.7),
              (.56, .135, 0, .113, .131, 2.8), (.665, .118, 0, .112, .137, 2.9)], 34, vref=.45)
SHORT = column([(.395, .160, 0, .124, .132, 2.8), (.45, .152, 0, .122, .133, 2.8), (.56, .136, 0, .116, .133, 2.8), (.665, .118, 0, .112, .137, 2.9)], 22, vref=.45)
BOOT = column([(.045, 0, -.078, .118, .188, 2.8), (.08, 0, -.080, .124, .193, 2.7), (.112, 0, -.072, .120, .184, 2.6), (.138, 0, -.050, .112, .161, 2.5),
               (.162, 0, -.022, .105, .134, 2.4), (.19, 0, -.005, .101, .117, 2.4), (.235, 0, -.002, .101, .114, 2.4), (.285, 0, 0, .103, .114, 2.4)], 34)
FOOT = T(.188, .004, 0) @ R(7, 'Z')
SLEEVE = sweep([(.185, 0, 1.222), (.245, 0, 1.236), (.305, 0, 1.212), (.350, 0, 1.15), (.380, 0, 1.075), (.392, 0, 1.025)],
               [(0, .085, .100), (.2, .108, .121), (.45, .122, .128), (.7, .121, .126), (1, .115, .120)], n=2.3, m=18, ref=0)
LONG = sweep([(.372, 0, 1.10), (.386, .002, 1.04), (.396, .004, .985), (.403, 0, .91), (.405, -.004, .86), (.405, -.005, .838)],
             [(0, .108, .112), (.25, .113, .117), (.45, .112, .116), (.75, .102, .105), (1, .088, .092)], n=2.3, m=24, ref=0)


def cuff(S, t0=.80, t1=1.0, g=.009):
    """barra dobrada no fim da manga"""
    I = range(S.m); i = np.linspace(t0, t1, 4) * (S.m - 1); C = A([[np.interp(k, I, S.C[:, c]) for c in range(3)] for k in i])
    rx, ry = np.interp(i, I, S.RX), np.interp(i, I, S.RY)
    q = [(0, -.002), (0, g*.8), (.4, g), (1.6, g), (2.6, g), (3, g*.75), (3, -.004), (2.2, -.014)]; f = lambda a, k: np.interp(k, range(4), a)
    return Surf([[f(C[:, c], k) for c in range(3)] for k, _ in q], S.AX[-1], S.AY[-1], [f(rx, k) + o for k, o in q], [f(ry, k) + o for k, o in q], 2.3, 0).mesh(32, (False, False))


_CF = [(0, .090, 1.366), (.060, .080, 1.366), (.098, .022, 1.361), (.094, -.045, 1.347), (.066, -.098, 1.322), (.020, -.146, 1.268)]
_CO = [(0, .130, 1.330), (.088, .114, 1.331), (.147, .025, 1.330), (.146, -.068, 1.322), (.118, -.130, 1.290), (.070, -.166, 1.232)]
def collar():
    f, o = catmull(_CF, 5), catmull(_CO, 5); m = A([-1, 1, 1])
    f, o = np.concatenate([f[:0:-1] * m, f]), np.concatenate([o[:0:-1] * m, o]); t = np.linspace(0, 1, 6)[:, None, None]
    G = f * (1 - t) + o * t; b = np.sin(np.pi * t[..., 0]); G[..., 2] += .010 * b; G[..., :2] += unit(G[..., :2]) * (.006 * b)[..., None]
    return solid(G, .009)


def neckskin(): return decal(TORSO, [[[(-.052 + .052*t, 1.345 - .113*t) for t in np.linspace(0, 1, 16)] + [(.052*t, 1.232 + .113*t) for t in np.linspace(0, 1, 16)[1:]]]], 0, 0, 1, .003, .008)
def crew():
    t = np.linspace(0, 2*np.pi, 40, endpoint=False)
    return tube(np.stack([.112*np.cos(t), -.004 + .100*np.sin(t), 1.336 + .012*np.sin(t)], 1), .0115, 10, True)


def button(S, u, v, off=.004, r=1.):
    p, n = S.at(u, v); return xf(lathe([(.0066*r, -.002), (.0068*r, .0015), (.0058*r, .0028), (.003*r, .0022), (.0012*r, .0020)], 12), frame(p + n*off, n))


def placket(v0=.82, v1=1.232, n=5):
    return strip(TORSO, line((0, v0), (0, v1), 14), .034, .0035), join([button(TORSO, 0, z) for z in np.linspace(v0 + .05, v1 - .02, n)])


def gapx(z): return float(np.interp(z, [.76, .95, 1.12, 1.20, 1.28, 1.36], [.080, .072, .072, .082, .105, .120]))


def vest():
    G = []
    for v in np.linspace(VEST.V[0], VEST.V[-1], 34):
        L = np.interp(v, VEST.V, VEST.L); g = min(gapx(v), L * .15); u = np.linspace(g, L - g, 65); G.append(VEST.map(np.stack([np.where(u > L/2, u - L, u), np.full(65, v)], 1)))
    g = solid(A(G), .011); trim, st = [], []
    for s in (1, -1):
        e = [(s * (gapx(v) + .010), v) for v in np.linspace(VEST.V[0] + .004, VEST.V[-1] - .012, 30)]; trim.append(strip(VEST, e, .022, .0085))
        for k in (.007, -.007): st.append(stitches(VEST, [(u + s*k, v) for u, v in e], .0098))
        st.append(stitches(VEST, [(s*u, 1.232) for u in np.linspace(.095, .29, 12)], .0062))
    v = VEST.V[0] + .012; L = float(np.interp(v, VEST.V, VEST.L))
    for s in (1, -1):
        h = [(s*a, v) for a in np.linspace(.085, L/2 - .001, 30)]; trim.append(strip(VEST, h, .022, .0085)); st.append(stitches(VEST, [(a, b + .0075) for a, b in h], .0098))
    return g, join(trim), join(st)


def pocket(S, u, v, w, h, t=.018, flap=.34, pleat=True, r=.010):
    """bolso com tampa, prega, botao e costura"""
    fh = h * flap; sh = lambda g: g + np.stack([0*g[:, 0], np.where(g[:, 1] < 0, -.20*fh*(1 - np.abs(g[:, 0])*2/w), 0)], 1)
    b = [panel(S, u, v - h*.04, w, h*.92, t, r, .004, (6, 6), .006), panel(S, u, v + h/2 - fh/2 + .003, w + .012, fh, t + .0115, r*.8, .0035, (6, 3), .003, shape=sh)]
    if pleat: b.append(strip(S, line((u, v - h*.46), (u, v + h*.2), 8), w*.20, t + .0085))
    st = [stitches(S, rrect(u, v - h*.04, w, h*.92, r, .007), t + .0035), stitches(S, rrect(u, v + h/2 - fh/2 + .003, w + .012, fh, r*.8, .006), t + .0125)]
    return join(b), join(st), button(S, u, v + h/2 - fh*.80, t + .0135)


def legs(short=False, seed=0):
    S = SHORT if short else LEG; K = 20; w = K + 1
    P = column([(.655, 0, 0, .224, .143, 3.1), (.70, 0, 0, .225, .145, 3.2), (.75, 0, 0, .222, .143, 3.3), (.795, 0, 0, .218, .139, 3.4)], 10)
    rows = [A([[np.interp(a, P.U[i], P.P[i, :, c]) for c in range(3)] for a in np.linspace(0, P.L[i]/2, w)]) for i in range(P.m - 1, -1, -1)]
    c0, c1 = rows[-1][0], rows[-1][-1]; q = np.linspace(0, 1, 9)[1:-1]
    cr = np.stack([0*q, c1[1]*(1-q) + c0[1]*q, .655 - .012*np.sin(np.pi*q)], 1); r0 = np.concatenate([rows[-1], cr]); n = len(r0); R2 = []; I = range(S.m)
    z1 = S.C[0, 2]
    for z in np.concatenate([np.linspace(.64, .54, 7), np.linspace(.54, z1, 24 if not short else 12)[1:]]):
        i = np.interp(z, S.C[:, 2], I); L = np.interp(i, I, S.L); u = np.concatenate([np.linspace(-.15, .65, w), np.linspace(.65, .85, 9)[1:-1]]) * L
        t = float(1 - sm(.55, .655, z)); tg = S.map(np.stack([np.where(u > L/2, u - L, u), np.full(n, np.interp(i, I, S.V))], 1)); tg[:, 2] = z
        base = r0.copy(); base[:, 2] -= .655 - z; ring = base*(1 - t) + tg*t; ring[:, 0] = np.maximum(ring[:, 0], .0015 + .012*t)
        if not short:
            d = ring - A([np.interp(z, S.C[:, 2], S.C[:, 0]), 0, z]); d[:, 2] = 0; a = np.arctan2(d[:, 1], d[:, 0])
            amp = .0042 * (np.exp(-((z - .30)/.045)**2) + .75*np.exp(-((z - .455)/.05)**2) + .5*np.exp(-((z - .62)/.04)**2))
            ring += unit(d) * (amp * np.sin(z*175 + 1.6*np.sin(a*2 + seed) + 1.1*np.cos(a*3 + z*20)))[:, None]
        R2.append(ring)
    last = R2[-1]; c = last.mean(0)
    for s, dz in ((.965, -.004), (.90, .002), (.86, .022)): R2.append((last - c) * A([s, s, 1]) + c + A([0, 0, dz]))
    V = np.concatenate(rows + [cr] + R2); uv = []
    for r in rows: uv += [(k/K*.40, r[0, 2]) for k in range(w)]
    uv += [(.40 + .02*(k+1), .655) for k in range(7)]
    for r in R2: uv += [(k*.02, r[k, 2]) for k in range(n)]
    uv = A(uv); F = [(i*w + j, (i+1)*w + j, (i+1)*w + j+1, i*w + j+1) for i in range(len(rows) - 1) for j in range(K)]; T_ = [[uv[i] for i in f] for f in F]
    b = (len(rows) - 1)*w; prev = list(range(b, b + w + 7)); o = b + w + 7
    for k in range(len(R2)):
        cur = list(range(o + k*n, o + (k+1)*n))
        for j in range(n):
            e = (j+1) % n; f = (prev[j], cur[j], cur[e], prev[e]); F.append(f); t = [uv[i].copy() for i in f]
            if e == 0: t[2][0] = t[3][0] = n*.02
            T_.append(t)
        prev = cur
    return both(([tuple(p) for p in V], F, T_))


BELT = Surf([(0, 0, z) for z in (.75, .79, .83)], X, Y, .2335, .1535, 3.3, vref=.79)
def belt():
    q = [(.770, .222, .142), (.770, .2315, .1515), (.773, .2335, .1535), (.809, .2325, .1525), (.812, .2305, .1505), (.812, .218, .138)]
    return Surf([(0, 0, z) for z, _, _ in q], X, Y, [a for _, a, _ in q], [b for *_, b in q], 3.3).mesh(56, (False, False))
def buckle(w=.056, h=.046):
    o = tube([(x, y, 0) for x, y in rrect(0, 0, w, h, .008)[:-1]], .0046, 8, True); pin = tube([(-w/2, 0, .003), (w*.1, 0, .005), (w/2, 0, .004)], .0026, 8)
    p, n = BELT.at(0, .791); return xf(join([o, pin]), frame(p + n*.005, n))
def loops(): return join([strip(BELT, line((u, .762), (u, .820), 6), .016, .005) for u in (-.36, -.22, -.105, .105, .22, .36, -.55, .55)])


def ringcol(S, g, n=2.4, N=40):
    """anel em volta de uma coluna: g = (z, afastamento)"""
    I = range(S.m); j = [np.interp(z, S.C[:, 2], I) for z, _ in g]
    return Surf([(np.interp(k, I, S.C[:, 0]), np.interp(k, I, S.C[:, 1]), z) for k, (z, _) in zip(j, g)], X, Y, [np.interp(k, I, S.RX) + o for k, (_, o) in zip(j, g)],
                [np.interp(k, I, S.RY) + o for k, (_, o) in zip(j, g)], n).mesh(N, (False, False))


def boot(low=False):
    S = BOOT; vz = lambda z: vof(S, z); up = S.mesh(40, (False, True))
    q = [(.012, -.004), (.016, .002), (.030, .002), (.033, -.001), (.036, .002), (.047, .002), (.052, -.002), (.053, -.018)]
    sole = Surf([(0, -.079, z) for z, _ in q], X, Y, [.130 + o for _, o in q], [.203 + o for _, o in q], 2.9).mesh(48)
    SS = Surf([(0, -.079, z) for z in (0, .01, .02)], X, Y, .118, .191, 2.9, vref=.01); lug = []
    for u in np.linspace(-.5, .5, 23)[:-1] * SS.L[0]: p, n = SS.at(u, .008); lug.append(xf(box((.030, .020, .030), .003, 1), frame(p - n*.003, n)))
    for y in np.linspace(-.22, .06, 7): lug.append(xf(box((.15, .020, .016), .003, 1), T(0, y, .009)))
    gola = ringcol(S, [(.206, 0), (.208, .010), (.222, .0155), (.240, .0155), (.256, .012), (.262, .003), (.262, -.02)])
    tongue = panel(S, 0, (vz(.140) + vz(.283)) / 2, .088, vz(.283) - vz(.140), .0175, .018, .005, (5, 9), .004)
    zf = list(enumerate(np.linspace(.128, .204, 9))); facing = [strip(S, [(s*(.062 + .0012*k), vz(z)) for k, z in zf], .030, .011) for s in (1, -1)]
    tc = lambda o, w: [(u, vz(.106) - .9*u*u + o) for u in np.linspace(-w, w, 24)]; toe = strip(S, tc(0, .17), .010, .0045)
    st = [stitches(S, tc(-.010, .17), .0012), stitches(S, tc(.010, .15), .0012)] + [stitches(S, [(s*(.073 + .0012*k), vz(z)) for k, z in zf], .0118) for s in (1, -1)]
    zs = [.134, .152, .170, .188, .214, .238]; E = {}; ey = []
    for i, z in enumerate(zs):
        for s in (1, -1):
            p, n = S.at(s*(.056 + .002*i), vz(z)); h = .0155 if i < 4 else .021; E[i, s] = p + n*h
            ey.append(xf(tube([(math.cos(a)*.0058, math.sin(a)*.0058, 0) for a in np.linspace(0, 6.283, 11)[:-1]], .0019, 5, True), frame(p + n*(h - .003), n)))
    lace = []; mid = lambda z, l: (lambda q: q[0] + q[1]*l)(S.at(0, vz(z)))
    for i in range(5):
        for s in (1, -1):
            a, b = E[i, s], E[i+1, -s]; m = mid((zs[i] + zs[i+1])/2, .027 + .002*s); lace.append(tube(catmull([a, (a + m)/2 + A([0, -.004, .003]), m, (b + m)/2 + A([0, -.004, .003]), b], 3), .0027, 6))
    lace.append(tube(catmull([E[0, 1], mid(zs[0], .026), E[0, -1]], 5), .0027, 6)); k = mid(.240, .029); lace.append(xf(ball((.008, .007, .007), 10, 6), T(*k)))
    for s in (1, -1):
        lace.append(tube(catmull([k, k + A([s*.022, -.012, .010]), k + A([s*.040, -.010, -.004]), k + A([s*.026, -.012, -.014]), k], 5), .0025, 6))
        lace.append(tube(catmull([k, k + A([s*.014, -.012, -.014]), k + A([s*.022, -.016, -.036])], 4), .0025, 6))
    f = lambda *g: both(xf(join(g), FOOT))
    return dict(couro=f(up, toe, *facing), sola=f(sole, *lug), gola=f(gola, tongue), costura=f(*st), ilhos=f(*ey), cadarco=f(*lace))


PACK = column([(.700, 0, .258, .150, .050, 4), (.708, 0, .258, .186, .080, 4.5), (.74, 0, .258, .204, .098, 4.6), (1.0, 0, .258, .207, .100, 4.6), (1.22, 0, .255, .200, .097, 4.4),
               (1.315, 0, .248, .180, .084, 4), (1.352, 0, .245, .145, .060, 3.6), (1.362, 0, .243, .09, .035, 3)], 44, ref=90, vref=1.0)


def backpack():
    S = PACK; body = [S.mesh(64)]; st, trim, metal = [], [], []; ring = lambda w, h, r: tube([(a, b, 0) for a, b in rrect(0, 0, w, h, .005)[:-1]], r, 6, True)
    arch = catmull([(-.185, .735), (-.188, .95), (-.183, 1.18), (-.150, 1.285), (-.07, 1.318), (0, 1.322), (.07, 1.318), (.150, 1.285), (.183, 1.18), (.188, .95), (.185, .735)], 6)
    trim.append(strip(S, arch, .013, .007)); st.append(stitches(S, [(u*.94, (v - 1)*.975 + .998) for u, v in arch], .0015))
    top = (0, 1.150, .300, .215); body.append(panel(S, *top, .024, .035, .007, (8, 7), .010)); st.append(stitches(S, rrect(*top, .035, .012), .0275)); trim.append(strip(S, line((-.118, 1.062), (.118, 1.062), 12), .011, .0325))
    low = (0, .872, .318, .215); body += [panel(S, *low, .048, .030, .008, (8, 7), .014), panel(S, 0, .955, .332, .088, .066, .020, .007, (8, 4), .012)]
    st += [stitches(S, rrect(*low, .030, .013), .054), stitches(S, rrect(0, .955, .332, .088, .020, .010), .072)]
    for x in (-.088, .088): trim.append(strip(S, line((x, .985), (x, .835), 12), .024, .080)); p, n = S.at(x, .900); metal.append(xf(ring(.034, .026, .0028), frame(p + n*.083, n)))
    for s in (1, -1):
        u = s * .282; body += [panel(S, u, .835, .135, .190, .042, .028, .008, (6, 6), .010), panel(S, u, .915, .143, .060, .052, .016, .006, (6, 3), .006)]
        st.append(stitches(S, rrect(u, .835, .135, .19, .028, .012), .0475)); trim.append(strip(S, line((u, .94), (u, .862), 7), .020, .061))
        p, n = S.at(u, .890); metal.append(xf(ring(.030, .022, .0026), frame(p + n*.064, n)))
        trim.append(strip(S, line((s*.205, 1.10), (s*.370, 1.10), 10), .020, .006)); p, n = S.at(s*.282, 1.10); metal.append(xf(box((.030, .030, .010), .003), frame(p + n*.008, n)))
    h = catmull([(-.052, .215, 1.345), (-.055, .215, 1.385), (-.035, .215, 1.405), (.035, .215, 1.405), (.055, .215, 1.385), (.052, .215, 1.345)], 6); trim.append(tube(h, .0105, 10))
    lg = [decal(S, g, 0, 1.118, .145, .0362, .012) for g in logo()]
    return dict(corpo=join(body), fitas=join(trim), costura=join(st), metal=join(metal), logo=join(lg))


def straps(bvh, S, off=.006):
    """alcas: sobem das costas, passam no ombro e voltam por baixo do braco"""
    pts, nn = [], []
    for ph in np.linspace(150, 4, 30):
        a = math.radians(ph); d = A([0, -math.cos(a), math.sin(a)]); c = A([np.interp(ph, [4, 60, 90, 150], [.226, .212, .190, .140]), 0, 1.12])
        hit, n, *_ = bvh.ray_cast(Vector(c + d*.6), Vector(-d)); n = A(n); n = n if n @ d > 0 else -n; pts.append(A(hit)); nn.append(unit(n*A([.35, 1, 1]) + d*.5))
    for u, v in zip([.250, .268, .298, .340, .392, .45, .51, .57, .63], [1.085, 1.045, 1.0, .955, .915, .88, .855, .835, .82]): p, n = S.at(u, v); pts.append(p); nn.append(n)
    P, N_ = A(pts), A(nn)
    for _ in range(5): P[1:-1] = P[1:-1]*.5 + (P[:-2] + P[2:])*.25; N_[1:-1] = unit(N_[1:-1]*.5 + (N_[:-2] + N_[2:])*.25)
    P += N_ * off; t = np.linspace(0, 1, len(P)); w = np.interp(t, [0, .1, .74, .80, 1], [.030, .032, .031, .015, .014]); h = np.interp(t, [0, .74, .80, 1], [.0085, .0085, .004, .004])
    g = sweep(P, list(zip(cum(P), w, h)), hint=N_, n=4.5).mesh(20); met = []
    for q, sz in ((22, (.074, .030)),):
        M = np.eye(4); M[:3, 2] = N_[q]; y = P[q-1] - P[q+1]; M[:3, 1] = unit(y - N_[q]*(y @ N_[q])); M[:3, 0] = np.cross(M[:3, 1], M[:3, 2]); M[:3, 3] = P[q] + N_[q]*.0115
        met.append(xf(join([tube([(a, b, 0) for a, b in rrect(0, 0, *sz, .006)[:-1]], .0035, 8, True), box((sz[0], .006, .005), .0015, 1)]), M))
    return both(g), both(join(met))


BADGE = A([.004, -.202, 1.052])
def badge():
    x, y, z = BADGE; P = Plane((x, y - .004, z - .083), X, Z); a, b = logo()
    clip = join([xf(box((.022, .012, .040), .003), T(x, y, z + .018)), xf(box((.030, .009, .012), .002), T(x, y - .001, z - .004)), xf(lathe([(.005, 0), (.005, .003), (.003, .004)], 12), T(x, y - .006, z + .022) @ R(90, 'X'))])
    return dict(cartao=xf(box((.108, .0075, .160), .0035, 2), T(x, y, z - .083)), borda=strip(P, rrect(0, 0, .100, .152, .010)[:-1], .003, .0012, closed=True),
                escuro=decal(P, a, 0, .006, .078, .0012, .02), verde=decal(P, b, 0, .006, .078, .0012, .02), texto=text(P, 'GUIA', 0, -.052, .027, .0012, .92), clipe=clip)


def lanyard(bvh):
    o = []
    for s in (1, -1):
        Q = catmull([(s*.092, 0, 1.335), (s*.080, 0, 1.28), (s*.052, 0, 1.19), (s*.020, 0, 1.11), (BADGE[0] + s*.002, 0, 1.085)], 6); r = []
        for p in Q: h = bvh.ray_cast(Vector((p[0], -.6, p[2])), Vector((0, 1, 0)))[0]; r.append((p[0], (h.y if h else -.1) - .005, p[2]))
        r = A(r)
        for _ in range(3): r[1:-1, 1] = np.minimum(r[1:-1, 1], (r[:-2, 1] + r[2:, 1])/2)
        r[-1, 1] = BADGE[1]; o.append(sweep(r, [(0, .0045, .002), (1, .0045, .002)], hint=-Y, n=4).mesh(8))
    return join(o)


def wristband(r=.010, z=.822, w=.0):
    t = np.linspace(0, 2*np.pi, 28, endpoint=False); return tube(np.stack([.405 + .068*np.cos(t), -.005 + .0715*np.sin(t), z + 0*t], 1), r, 8, True)


def watch():
    q = [(.800, 0), (.800, .006), (.803, .0075), (.829, .0075), (.832, .006), (.832, 0)]
    st = Surf([(.405, -.005, z) for z, _ in q], X, Y, [.0655 + o for _, o in q], [.0690 + o for _, o in q], 2.2).mesh(36, (False, False))
    M = frame((.477, -.005, .816), X); case = xf(lathe([(.026, -.008), (.030, -.004), (.031, .004), (.029, .010), (.0265, .0115), (.0245, .0115), (.0235, .0085)], 28), M)
    kn = [xf(box((.009, .006, .010), .002, 1), M @ R(a, 'Z') @ T(.0295, 0, .004)) for a in np.arange(0, 360, 30)]
    kn += [xf(lathe([(.0035, 0), (.0035, .006), (.003, .007)], 8), M @ R(a, 'Z') @ T(.031, 0, .002) @ R(90, 'Y')) for a in (20, -20, 160)]
    mk = [xf(box((.005 if a % 90 else .0075, .0016, .0008), 0), M @ R(a, 'Z') @ T(.0185, 0, .0094)) for a in np.arange(0, 360, 30)]
    mk += [xf(box((.017, .0018, .0008), 0), M @ R(52, 'Z') @ T(.007, 0, .0102)), xf(box((.013, .0024, .0008), 0), M @ R(140, 'Z') @ T(.005, 0, .0098))]
    return dict(preto=join([st, case] + kn), mostrador=xf(lathe([(.0238, .0080), (.0238, .0088)], 28), M), marcas=join(mk), ponteiro=xf(box((.022, .0009, .0006), 0), M @ R(-60, 'Z') @ T(.007, 0, .0107)))
