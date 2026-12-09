"""Cenarios e objetos grandes, em metros (um personagem tem 1,80 m). Parte = (nome, geometria, material[, cores])."""
from bichos import *


def leaf(p, n, d, L, w):
    """folha dobrada ao meio"""
    d = unit(d - n*(d @ n)); x = np.cross(n, d); return [p, p + d*L*.35 + x*w - n*w*.35, p + d*L*.75 + x*w*.7 - n*w*.45, p + d*L - n*w*.5, p + d*L*.75 - x*w*.7 - n*w*.45, p + d*L*.35 - x*w - n*w*.35, p + d*L*.5 + n*w*.1]
LF = [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)]
def leaves(blobs, dens, L, w, seed=0, up=.35):
    """copa: folhas sobre elipsoides (centro, raio); devolve geometria e tom 0..1 por vertice"""
    g = np.random.default_rng(seed); V, F, K = [], [], []
    for c, r in blobs:
        c, r = A(c, float), A(r, float); n = int(dens*(r[0]*r[1] + r[0]*r[2] + r[1]*r[2])/3*12.57)
        for i in range(n):
            z = 1 - 2*(i + .5)/n; a = i*2.39996 + g.uniform(-.25, .25); q = A([math.cos(a)*math.sqrt(1 - z*z), math.sin(a)*math.sqrt(1 - z*z), z]); nn = unit(q/r + Z*up*.5 + g.normal(0, .22, 3)); p = c + q*r*g.uniform(.90, 1.06); d = unit(g.normal(0, .6, 3) + A([q[0], q[1], -.35])); k = len(V)*1
            s = g.uniform(.75, 1.25); V += leaf(p, nn, d, L*s, w*s); F += [tuple(k + j for j in f) for f in LF]; K += [np.clip(.50 + .42*q[2] + g.normal(0, .14), 0, 1)]*7
    V = [tuple(v) for v in V]; return (V, F, boxuv(V, F)), A(K)
def greens(K, a='#2c5a1c', b='#4f8f2a', c='#86b83c'): return lambda P: lay(P, a, (sm(.1, .55, K), b), (sm(.6, 1, K), c))
def mleaf(): return vmat('folhas', .65)


def blade(p, a, L, w, h, n=7):
    """folha comprida arqueada"""
    d = A([math.cos(a), math.sin(a), 0]); s = A([-d[1], d[0], 0]); V = []
    for t in np.linspace(0, 1, n): q = A(p) + d*L*t + Z*h*math.sin(t*2.2)/.81; k = w*math.sin(math.pi*(.12 + .88*t))**.8 + .0008; V += [q - s*k + Z*k*.35, q, q + s*k + Z*k*.35]
    F = [f for i in range(n - 1) for f in ((3*i, 3*i+1, 3*i+4, 3*i+3), (3*i+1, 3*i+2, 3*i+5, 3*i+4))]; return V, F
def plant(p, n=12, L=.35, w=.028, h=.25, seed=0):
    g = np.random.default_rng(seed); V, F, K = [], [], []
    for i in range(n): k = len(V); s = g.uniform(.65, 1.15); v, f = blade(p, i*2.39996 + g.uniform(-.2, .2), L*s, w*s, h*g.uniform(.6, 1.3)); V += v; F += [tuple(k + j for j in q) for q in f]; K += list(np.clip(np.repeat(np.linspace(.15, .95, 7), 3) + g.normal(0, .08), 0, 1))
    V = [tuple(v) for v in V]; return (V, F, boxuv(V, F)), A(K)
def plants(L): G = [plant(*q[:1], **q[1]) for q in L]; return join([g for g, _ in G]), np.concatenate([k for _, k in G])


def mstone(): return mat('pedra_cinza', '#8f8a88', .88, kind='couro', tile=.9, bump=.35, vary=.06)
def mcliff(): return vmat('rocha_paredao', .88)
def ccliff(top=1.):
    return lambda P: lay(P, '#756b78', (.65*sm(-.2, .9, noise(P, 3.1)), '#8f8390'), (.55*sm(.2, .9, noise(P, 5.3, 2)), '#5b5362'), (.35*(1 - sm(0, .5, P[:, 2])), '#4c5546'))


def waterfall():
    g = np.random.default_rng(5); R_ = []; H = 4.2
    for sd in (1, -1):
        for i, (x, y, w, d, h) in enumerate(((1.25, .35, .48, .60, 4.25), (1.75, .55, .52, .62, 4.55), (2.25, .75, .50, .55, 3.95), (1.50, -.15, .42, .46, 3.10), (2.05, .10, .46, .48, 2.75), (2.50, .30, .40, .46, 2.20), (1.75, -.55, .40, .40, 1.55), (2.30, -.40, .38, .40, 1.20))):
            h *= g.uniform(.94, 1.06); n = 3 if h > 2.5 else 2
            for k in range(n): hh = h/n; R_.append(rock((sd*x + g.uniform(-.06, .06), y + g.uniform(-.05, .05), hh*(k + .45)), (w*g.uniform(.95, 1.12), d, hh*.66), 100*i + 10*k + sd + 50, 26, .10))
    for x, z, k in ((-.75, 3.35, 1), (0, 3.3, 2), (.75, 3.35, 3), (-.6, 2.0, 4), (.6, 2.0, 5), (0, 1.2, 6), (-.6, .7, 7), (.6, .7, 8)): R_.append(rock((x, .85, z), (.62, .42, .80), 300 + k, 24))
    for x, y, r, k in ((-1.15, -.75, .30, 1), (1.20, -.85, .27, 2), (-1.75, -1.25, .24, 3), (1.75, -1.2, .28, 4), (-.55, -1.75, .16, 5), (.95, -1.65, .18, 6), (-2.3, -.95, .28, 7), (2.35, -.95, .25, 8), (-1.2, -1.6, .13, 9)): R_.append(rock((x, y, r*.45), (r*1.15, r, r*.8), 400 + k, 20))
    rk = join(R_)
    # cortina de agua
    n, k = 70, 61; G, K = [], []
    for j in range(n):
        t = j/(n - 1); row, kk = [], []
        if t < .16: y, z = .95 - t/.16*.50, H - .02
        else: q = (t - .16)/.84; y, z = .45 - .42*q**.55, H - .02 - (H - .05)*q**1.12
        for i in range(k):
            u = -1 + 2*i/(k - 1); w = .74 + .10*t + .04*math.sin(z*3 + u*2); s = .5*math.sin(u*31 + 1.2*math.sin(z*1.7)) + .3*math.sin(u*57 + 2 + .8*math.sin(z*2.3 + 1)) + .2*math.sin(u*97 + z*1.1); row.append((u*w, y + .035*s*min(1, t*5) + .10*u*u*(t > .1), z)); kk.append(.5 + .5*s)
        G.append(row); K.append(kk)
    sh = solid(A(G), .03); K = A(K).ravel(); kf = np.concatenate([K, K, np.full(len(sh[0]) - 2*len(K), .6)]); wt = vmat('agua', .12, coat=.7, emit=.12)
    cw = lambda P: lay(P, '#2f9be0', (sm(.35, .62, kf), '#86cdf3'), (sm(.62, .85, kf), '#f2fbff'), ((1 - sm(.1, 1.0, P[:, 2]))*.75, '#f5fcff'), (sm(4.08, 4.16, P[:, 2])*.5, '#3aa5e6'))
    a = np.linspace(0, 2*np.pi, 97); G = []
    for r in np.linspace(.001, 1, 30): G.append(np.stack([np.cos(a)*r*2.15*(1 + .05*np.cos(3*a)), -.95 + np.sin(a)*r*1.30*(1 + .06*np.cos(5*a)), .085 - .05*r**8 + .012*np.sin(np.hypot(np.cos(a)*r*2.1, np.sin(a)*r*1.3 - .9)*16)*(1 - r)], 1))
    pool = solid(A(G), .07); d = lambda P: np.hypot(P[:, 0], (P[:, 1] - .0)*1.1); cp = lambda P: lay(P, '#1f86cf', (.5*sm(.2, .8, noise(P, 7)), '#3fa6e2'), ((1 - sm(.5, 1.25, d(P) + .12*noise(P, 9))), '#e9f8ff'), (.6*(1 - sm(.03, .12, np.abs(d(P) - 1.55 + .1*noise(P, 6)))), '#a9def7'), (sm(.90, 1., np.hypot(P[:, 0]/2.15, (P[:, 1] + .95)/1.3))*.45, '#8fd3ee'))
    fm = [E((g.uniform(-.85, .85), g.uniform(-.28, .10), g.uniform(.06, .20)), (g.uniform(.09, .19),)*3, N=14, M=9) for _ in range(34)] + [E((g.uniform(-1., 1.), g.uniform(-.5, -.1), g.uniform(.14, .55)), (g.uniform(.012, .030),)*3, N=8, M=6) for _ in range(40)]
    bl, pl = [], []
    for sd in (1, -1):
        bl += [((sd*1.30, .45, 4.50), (.42, .38, .24)), ((sd*1.85, .65, 4.80), (.50, .42, .30)), ((sd*2.35, .80, 4.22), (.42, .38, .26)), ((sd*2.55, .35, 2.45), (.30, .30, .18)), ((sd*2.10, .05, 3.0), (.28, .25, .16)), ((sd*2.45, -.55, 1.35), (.26, .24, .16))]
        pl += [((sd*1.45, -.35, 3.05), dict(n=12, L=.42, h=.18, seed=3 + sd)), ((sd*1.75, -.65, 1.60), dict(n=12, L=.38, h=.20, seed=5 + sd)), ((sd*2.0, -1.35, .02), dict(n=14, L=.42, h=.32, seed=7 + sd)), ((sd*2.65, -.75, .02), dict(n=14, L=.45, h=.35, seed=9 + sd))]
    lv, lk = leaves(bl, 150, .13, .045, 3); pg, pk = plants(pl); return [('Rochas', rk, mcliff(), ccliff()), ('Agua', sh, wt, cw), ('Lago', pool, wt, cp), ('Espuma', join(fm), mat('espuma', '#f7fcff', .6, emit=.15)), ('Folhagem', lv, mleaf(), greens(lk)), ('Plantas', pg, mleaf(), greens(pk))]


def bridge():
    L, H, W = 3.8, .62, 1.30; z = lambda x: .34 + H*(1 - (x/(L/2))**2); dz = lambda x: -2*H*x/(L/2)**2; pk, bm_, rl, nl = [], [], [], []; N = 21; g = np.random.default_rng(1)
    for i in range(N): x = -L/2 + (i + .5)*L/N; a = -math.degrees(math.atan(dz(x))); pk.append(xf(grain(box((L/N*math.hypot(1, dz(x)) - .014, W + g.uniform(-.03, .05), .050), .008, 2), 1), T(x, 0, z(x)) @ R(a, 'Y') @ R(g.uniform(-.8, .8), 'Z'))); nl += [xf(nail((0, 0, .026), Z, .009), T(x, y, z(x)) @ R(a, 'Y')) for y in (-W/2 + .10, W/2 - .10)]
    for y in (-W/2 + .10, W/2 - .10): X_ = np.linspace(-L/2, L/2, 15); bm_ += [beam((a, y, z(a) - .10), (b + .02, y, z(b) - .10), .09, .14) for a, b in zip(X_, X_[1:])]
    xs = np.linspace(-L/2 + .06, L/2 - .06, 5)
    for y in (-W/2 - .03, W/2 + .03):
        for i, x in enumerate(xs): t = .98 if i in (0, 4) else .86; w = .13 if i in (0, 4) else .10; rl.append(beam((x, y, z(x) - .22), (x, y, z(x) + t), w, w, .014)); rl.append(xf(box((w + .035, w + .035, .035), .010), T(x, y, z(x) + t + .012)))
        for a, b in zip(xs, xs[1:]):
            for h, w in ((.76, .085), (.42, .070)): rl.append(beam((a, y, z(a) + h), (b, y, z(b) + h), w, w*.8, .010)); nl += [nail((a, y*(1 + .072/abs(y)), z(a) + h), Y*np.sign(y), .010)]
    st = [rock((s*(L/2 + .05 + dx), y, r*.5), (r*1.2, r, r*.85), int(60 + 10*i + s), 20) for s in (1, -1) for i, (dx, y, r) in enumerate(((.0, 0, .40), (.02, .52, .32), (.02, -.52, .34), (.28, .72, .20), (.30, -.74, .22), (.36, .2, .15)))]
    pg, pk_ = plants([((s*(L/2 + .25), y, 0), dict(n=12, L=.34, h=.26, seed=int(20 + s + y*3))) for s in (1, -1) for y in (-.95, .95)]); return [('Tabuas', join(pk), m('madeira')), ('Vigas', join(bm_), m('madeira2')), ('Corrimao', join(rl), m('madeira2')), ('Pregos', join(nl), m('prego')), ('Pedras', join(st), mstone()), ('Plantas', pg, mleaf(), greens(pk_))]


def lookout():
    b, t, zf, zt = .92, .72, 2.30, 3.55; leg = lambda s, u, z: A([s*(b + (t - b)*z/zf), u*(b + (t - b)*z/zf), z]) if z <= zf else A([s*t, u*t, z]); W, D, Rr, N_ = [], [], [], []; c = [(1, 1), (1, -1), (-1, -1), (-1, 1)]
    for s, u in c: W += [beam(leg(s, u, 0), leg(s, u, zf + .01), .14, .14, .014), beam(leg(s, u, zf), leg(s, u, zt), .12, .12, .012)]
    for (s, u), (p, q) in zip(c, c[1:] + c[:1]):
        for a, e in ((.12, 1.18), (1.18, 2.20)): W += [beam(leg(s, u, a), leg(p, q, e), .075, .05), beam(leg(p, q, a), leg(s, u, e), .07, .05)]
        W += [beam(leg(s, u, 1.18), leg(p, q, 1.18), .085, .085), beam(leg(s, u, zt - .04), leg(p, q, zt - .04), .10, .10)]; o = A([s + p, u + q, 0])/2; k = .98; P0, P1 = A([s*k, u*k, 0]), A([p*k, q*k, 0])
        for h, w in ((.80, .075), (.45, .055)): 
            if u == q == -1: continue_ = [(0, .30), (.70, 1)]
            else: continue_ = [(0, 1)]
            for a, e in continue_: W.append(beam(P0 + (P1 - P0)*a + Z*(zf + h), P0 + (P1 - P0)*e + Z*(zf + h), w, w))
        for f in (0, .30, .70) if u == q == -1 else (0, .25, .5, .75): W.append(beam(P0 + (P1 - P0)*f + Z*(zf + .02), P0 + (P1 - P0)*f + Z*(zf + .86), .07 if f else .09))
        W.append(beam(P0*1.0 + Z*(zf - .04), P1 + Z*(zf - .04), .10, .12))
    n = 13
    for i in range(n): D.append(xf(grain(box((2.06, 2.0/n - .012, .05), .007), 0), T(0, -1 + (i + .5)*2.0/n, zf + .03)))
    # telhado de duas aguas com telhas
    e, h, l = 1.15, .70, 1.16; a = math.degrees(math.atan2(h, e)); S = math.hypot(e, h); tile = []
    for s in (1, -1):
        D.append(xf(box((S, 2*l - .05, .03), .004), T(s*e/2, 0, zt + .0 + h/2) @ R(s*a, 'Y')))
        for r in range(6):
            for k in range(10): x = (r + .5)/6; tile.append(xf(xf(sweep([(-.125, 0, 0), (.125, 0, .020)], [(0, .120, .030), (1, .108, .026)], hint=Z, n=2).mesh(12), R(0 if s < 0 else 180, 'Z')), T(s*e*(1 - x), -l + (k + .5)*2*l/10, zt + h*x + .035) @ R(s*a, 'Y')))
    tile.append(xf(sweep([(0, -l - .03, 0), (0, l + .03, 0)], [(0, .09, .06), (1, .09, .06)], hint=Z, n=2).mesh(14), T(0, 0, zt + h + .045))); 
    for y in (-l + .10, l - .10): W += [beam((-e*.93, y, zt + .0), (0, y, zt + h - .05), .08), beam((e*.93, y, zt + .0), (0, y, zt + h - .05), .08), beam((-t, y*.7, zt), (t, y*.7, zt), .08)]
    W += [beam((0, y, zt - .02), (0, y, zt + h - .04), .07) for y in (-l + .10, l - .10)]; R2 = lambda x, y, t_: A([x, -1.0 - .62*(1 - t_) - .02, (zf + .05)*t_]); ld = [beam(R2(x, 0, 0), R2(x, 0, 1.0), .07) for x in (-.24, .24)] + [beam(R2(-.26, 0, q), R2(.26, 0, q), .05) for q in np.linspace(.09, .94, 9)]
    st = [rock((s*b, u*b, .06), (.22, .22, .14), 700 + s + 3*u, 18) for s, u in c]; return [('Estrutura', join(W), m('madeira2')), ('Piso', join(D), m('madeira')), ('Telhas', join(tile), mat('telha_barro', '#a5573a', .8, kind='couro', tile=.25, bump=.4, vary=.10)), ('Escada', join(ld), m('madeira')), ('Pedras', join(st), mstone())]


def signpost():
    ps = [beam((0, .05, 0), (0, .05, 2.10), .13, .11, .016), xf(box((.17, .15, .05), .015), T(0, .05, 2.11))]; B, tx, nl = [], [], []
    for i, (t, z, s, a) in enumerate((('CACHOEIRA', 1.82, 1, -2.5), ('TRILHA', 1.42, 1, 1.5), ('COMUNIDADE', 1.02, -1, -1.5))):
        w, h = 1.10, .28; q = [(-w/2, -h/2), (w/2 - .16, -h/2), (w/2, 0), (w/2 - .16, h/2), (-w/2, h/2), (-w/2 + .035, .03), (-w/2 + .01, -.04)]; q = [(s*x, y) for x, y in q][::s]; M = T(s*.04, -.032, z) @ R(a, 'Y'); B.append(xf(grain(prism(q, .050, .008), 0), M)); P = Plane((0, -.0250, 0)); h_ = .098; V, F = text2d(t); wd = (V[:, 0].max() - V[:, 0].min())*h_; k = min(1, .74/wd); tx.append(xf(extr(P, t, -s*.045, -.038, h_, .006, k), M)); nl += [xf(nail((x, -.026, y), r=.012), M) for x in (-s*.04 - .035, -s*.04 + .035) for y in (-.105, .105)]
    st = [rock((x, y, r*.4), (r*1.2, r, r*.8), 800 + i, 18) for i, (x, y, r) in enumerate(((.16, -.05, .13), (-.15, .0, .14), (.05, .19, .12), (-.05, -.14, .09)))]; pg, pk = plants([((.30, .05, 0), dict(n=12, L=.26, h=.22, seed=1)), ((-.32, .10, 0), dict(n=12, L=.28, h=.24, seed=2))]); return [('Poste', join(ps), m('madeira2')), ('Tabuas', join(B), m('madeira')), ('Textos', join(tx), m('branco')), ('Pregos', join(nl), m('prego')), ('Pedras', join(st), mstone()), ('Plantas', pg, mleaf(), greens(pk))]


def tent():
    L, W, H = 1.35, 1.10, 1.70; lo = mat('lona_laranja', '#e8811c', .8, kind='tecido', tile=.22, bump=.3, vary=.03); lo2 = mat('lona_laranja_escura', '#c96512', .8, kind='tecido', tile=.22, bump=.3, vary=.03); ol = mat('lona_oliva', '#6b6a32', .85, kind='tecido', tile=.22, bump=.3); dk = mat('tenda_dentro', '#4a2a14', .9)
    def roof(y0=-L, y1=L, out=0., z0=0.):
        G = []
        for t in np.linspace(0, 1, 25): y = y0 + (y1 - y0)*t; sag = .07*math.sin(math.pi*(y + L)/(2*L)); G.append([(s*(W + out)*q + (-s*.05*math.sin(math.pi*q)*(1 + sag*4)), y, (H - sag)*(1 - q) + z0*q + out*.4) for s, Q in ((-1, np.linspace(1, 0, 12)), (1, np.linspace(0, 1, 12)[1:])) for q in Q])
        return solid(A(G), .022)
    rf = roof(); base = []
    for s in (1, -1): base.append(solid(A([[(s*(W*q + .020 - .05*math.sin(math.pi*q)), y, H*(1 - q) + .012) for q in np.linspace(.865, 1.0, 4)] for y in np.linspace(-L - .012, L + .012, 20)])[::s], .012))
    edge = [tube([(s*(W*q - .05*math.sin(math.pi*q)), y, H*(1 - q) + .012) for q in np.linspace(0, 1, 14)], .020, 8) for s in (1, -1) for y in (-L, L)]; back = prism([(-W + .06, .02), (W - .06, .02), (0, H - .06)], .02, 0); back = xf(back, T(0, L - .06, 0)); fl = []
    for s in (1, -1):   # abas da porta enroladas
        Q = []
        for v in np.linspace(0, 1, 12): z = .02 + (H - .10)*v; o = s*(W*(1 - v) - .06); i = s*(.43*(1 - v)**.75 + .02*math.sin(v*9)); i = i if abs(i) < abs(o) else o*.9; Q.append([(o + (i - o)*u, -L + .05 + .030*math.sin(u*7 + v*3)*u, z) for u in np.linspace(0, 1, 8)])
        fl.append(solid(A(Q)[::-s], .014)); fl.append(tube([(s*(.43*(1 - v)**.75 + .02*math.sin(v*9)), -L + .02, .02 + (H - .10)*v) for v in np.linspace(0, .93, 14)], [.045, .02] if False else .032, 10))
    inn = xf(prism([(-W + .10, .02), (W - .10, .02), (0, H - .12)], .01, 0), T(0, -L + .38, 0)); gr = xf(box((2*W + .04, 2*L + .04, .03), .010), T(0, 0, .016)); pole = [tube([(0, y, 0), (0, y, H + .10)], .024, 10) for y in (-L - .035, L + .035)] + [tube([(0, -L - .08, H + .025), (0, L + .08, H + .025)], .022, 10)]; rp, sk = [], []
    for s in (1, -1):
        for y in (-L, 0, L): a = A([s*W*.42, y, H*.58 + .02]); b = A([s*(W + .52), y*1.22, .03]); rp.append(tube([a, b], .007, 6)); sk.append(beam(b + A([s*.04, 0, -.03]), b + A([-s*.02, 0, .13]), .035))
    for y in (-1, 1): b = A([0, y*(L + .80), .03]); rp.append(tube([(0, y*(L + .05), H + .04), b], .007, 6)); sk.append(beam(b + A([0, y*.04, -.03]), b + A([0, -y*.02, .13]), .035))
    return [('Lona', rf, lo), ('Barra', join(base), ol), ('Bordas', join(edge), lo2), ('Fundo', back, lo), ('Porta', join(fl), lo), ('Interior', inn, dk), ('Piso', gr, ol), ('Mastros', join(pole), m('madeira2')), ('Cordas', join(rp), mat('corda', '#e2d3ac', .9)), ('Estacas', join(sk), m('madeira'))]


def tree():
    p = [C([(0, 0, .02), (.03, 0, .55), (-.05, .02, 1.15), (.02, 0, 1.75)], [.30, .20, .175, .17], 8)]; br = [((.02, 0, 1.65), (.45, -.10, 2.15), (1.05, -.15, 2.55)), ((-.02, 0, 1.55), (-.50, -.05, 2.05), (-1.10, .05, 2.50)), ((.02, 0, 1.7), (.10, .30, 2.3), (.25, .75, 2.75)), ((0, 0, 1.7), (-.12, -.25, 2.35), (-.25, -.65, 2.75)), ((.02, 0, 1.7), (.05, .02, 2.4), (0, 0, 3.1))]
    p += [C(b, [.13, .085, .045], 6) for b in br] + [C([(math.cos(a)*.10, math.sin(a)*.10, .30), (math.cos(a)*.30, math.sin(a)*.30, .10), (math.cos(a)*r, math.sin(a)*r, -.01)], [.12, .10, .035], 5) for a, r in ((.2, .62), (1.5, .55), (2.6, .65), (3.9, .58), (5.2, .63))]
    P, N_, F = remesh(p, .030, 3); a = np.arctan2(P[:, 1], P[:, 0]); P = P + N_*(.012*np.sin(a*11 + 2*np.sin(P[:, 2]*4)))[:, None]; g = (P, F, boxuv(P, F)); tc = lambda Q: lay(Q, '#80502c', (.8*sm(0, .9, np.sin(a*11 + 2*np.sin(P[:, 2]*4))), '#9a6538'), (.8*sm(0, .9, -np.sin(a*11 + 2*np.sin(P[:, 2]*4))), '#593419'))
    bl = [((1.10, -.15, 2.75), (.68, .60, .40)), ((-1.15, .05, 2.72), (.70, .62, .42)), ((.25, .85, 2.92), (.72, .62, .42)), ((-.25, -.80, 2.90), (.72, .60, .42)), ((0, 0, 3.42), (.88, .80, .50)), ((.70, .40, 3.18), (.62, .58, .42)), ((-.68, .45, 3.20), (.62, .58, .42)), ((.62, -.52, 3.15), (.60, .55, .40)), ((-.75, -.42, 3.12), (.60, .55, .40))]
    core = join([E(c, A(r)*.90, N=18, M=11) for c, r in bl]); lv, k = leaves(bl, 130, .17, .060, 4); return [('Tronco', g, vmat('casca_arvore', .85), tc), ('Copa_Miolo', core, mat('copa_escura', '#2a541b', .9)), ('Copa_Folhas', lv, mleaf(), greens(k))]


def boulder():
    R_ = [rock((0, 0, .46), (1.0, .82, .80), 901, 34, .08), rock((-.95, -.35, .20), (.34, .30, .27), 902, 22), rock((.92, -.45, .16), (.30, .27, .22), 903, 22), rock((.55, -.80, .08), (.17, .15, .12), 904, 18), rock((-.55, -.82, .07), (.14, .13, .10), 905, 18), rock((1.15, .15, .12), (.20, .2, .16), 906, 18)]
    pg, pk = plants([((-1.15, .05, 0), dict(n=14, L=.36, h=.30, seed=1)), ((.85, .35, 0), dict(n=14, L=.36, h=.32, seed=2)), ((.15, -.92, 0), dict(n=10, L=.22, h=.18, seed=3))]); return [('Rocha', R_[0], mstone()), ('Pedras', join(R_[1:]), mstone()), ('Plantas', pg, mleaf(), greens(pk))]


def cactus():
    """mandacaru: colunas com gomos e espinhos nas quinas"""
    n = 9; G, K, S_ = [], [], []; g = np.random.default_rng(2)
    def col(P, r):
        P = catmull(P, 9); t = cum(P); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); w = np.linspace(0, 1.5, 10)[1:]; d = unit(P[-1] - P[-2]); q = r*np.interp(t*L, [0, .12, .3], [.82, .95, 1]); P = np.concatenate([P, P[-1] + np.sin(w)[:, None]*d*r*1.05]); q = np.concatenate([q, q[-1]*np.cos(w)]); D = unit(np.gradient(P, axis=0)); x = unit(np.cross(Y, D) if abs(D[0][1]) < .9 else np.cross(X, D)); rows = []
        a = np.linspace(0, 2*np.pi, n*8 + 1)
        for p, d, rr in zip(P, D, q): u = unit(np.cross(Y, d)); v = np.cross(d, u); k = rr*(.80 + .26*np.abs(np.cos(a*n/2))**.8); rows.append(p + np.cos(a)[:, None]*u*k[:, None] + np.sin(a)[:, None]*v*k[:, None])
        rows = A(rows); m_, w = rows.shape[:2]; V = rows[:, :-1].reshape(-1, 3); w -= 1; F = [(i*w + j, i*w + (j+1) % w, (i+1)*w + (j+1) % w, (i+1)*w + j) for i in range(m_-1) for j in range(w)]; V = np.concatenate([V, [P[-1] + D[-1]*.004]]); F += [((m_-1)*w + j, (m_-1)*w + (j+1) % w, len(V) - 1) for j in range(w)]; G.append(([tuple(v) for v in V], F, boxuv(V, F))); K.append(np.concatenate([np.tile(np.abs(np.cos(a[:-1]*n/2)), m_), [1]]))
        s = 0
        for i in range(1, m_ - 2):
            s += np.linalg.norm(P[i] - P[i-1])
            if s < .085: continue
            s = 0
            for j in range(n):
                b = rows[i][j*8]; o = unit(b - P[i])
                for _ in range(4): e = unit(o + g.normal(0, .45, 3)); h = unit(np.cross(e, X if abs(e[0]) < .8 else Y))*.0035; h2 = np.cross(e, h); S_.append(([tuple(b + h), tuple(b - h*.5 + h2*.87), tuple(b - h*.5 - h2*.87), tuple(b + e*.050)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], [[(0, 0)]*3]*3))
    col([(0, 0, 0), (.01, 0, 1.0), (0, 0, 2.0), (0, 0, 2.95)], .21); col([(.12, 0, 1.02), (.42, 0, 1.02), (.60, 0, 1.22), (.62, 0, 1.65), (.61, 0, 2.25)], .145); col([(-.12, 0, 1.30), (-.36, 0, 1.32), (-.52, 0, 1.50), (-.53, 0, 1.80), (-.52, 0, 2.15)], .135)
    K = np.concatenate(K); st = [rock((x, y, r*.4), (r*1.2, r, r*.8), 950 + i, 18) for i, (x, y, r) in enumerate(((.30, -.15, .13), (-.28, -.12, .11), (.05, .30, .12)))]; pg, pk = plants([((-.36, .10, 0), dict(n=12, L=.26, h=.22, seed=1)), ((.42, .08, 0), dict(n=10, L=.24, h=.2, seed=2))]); return [('Corpo', join(G), vmat('cacto', .6), lambda P: lay(P, '#2a6424', (sm(.3, .8, K), '#4a9436'), (sm(.9, 1, K), '#86bb55'))), ('Espinhos', join(S_), mat('espinho_cacto', '#efe6bf', .6)), ('Pedras', join(st), mstone()), ('Plantas', pg, mleaf(), greens(pk))]


def cena(name, parts, at=(0, 0, 0), where='Cenarios'):
    e = bpy.data.objects.new(name, None); e.empty_display_size = .3; coll(f'{where}/{name}').objects.link(e); obs = []
    for q in parts:
        o = make(f'{name}_{q[0]}', (q[1], q[2]), f'{where}/{name}', 80 if q[0] in ('Agua', 'Lago', 'Espuma', 'Tronco', 'Corpo') else 30 if 'edra' in q[0] or 'Roch' in q[0] else 45, e); obs.append(o)
        if len(q) > 3: Bicho.paint(None, o, q[3](A(q[1][0])))
    e.location = at; return e, obs


CENARIOS = [('Cachoeira', waterfall), ('Ponte', bridge), ('Mirante', lookout), ('Placa', signpost), ('Barraca', tent), ('Arvore', tree), ('Pedra', boulder), ('Cacto', cactus)]
