"""Acessorios e itens. Cada funcao devolve [(parte, geometria, material)] com a base em z = 0."""
from roupas import *

M_ = dict(
    preto=lambda: mat('borracha_preta', '#1d1c20', .55, kind='plastico', tile=.04, bump=.45), preto2=lambda: mat('plastico_fosco', '#2b2a2f', .42, kind='plastico', tile=.05, bump=.2),
    couro=lambda: mat('couro_fita', '#5a3a24', .5, kind='couro', tile=.05, bump=.5), lona=lambda: mat('lona_chapeu', '#d6bd94', .9, kind='tecido', tile=.10, bump=.4, vary=.03),
    vidro=lambda: mat('lente_azul', '#16357a', .05, .2, coat=1.), cromo=lambda: mat('cromado', '#c9ccd2', .22, 1.), ouro=lambda: mat('ouro', '#e2a42a', .30, .85), latao=lambda: mat('latao', '#c99a45', .32, .9),
    verde=lambda: mat('verde_cantil', '#5d7a2c', .38, coat=.25), branco=lambda: mat('tinta_branca', '#f7f6f1', .55), logo=lambda: mat('logo_verde', '#2f6b1c', .7), logo2=lambda: mat('logo_verde_claro', '#4d9a2a', .7),
    madeira=lambda: mat('madeira', '#a5682f', .72, kind='madeira', tile=.55, bump=.7, vary=.13), madeira2=lambda: mat('madeira_escura', '#74441f', .75, kind='madeira', tile=.55, bump=.8, vary=.14), galho=lambda: mat('galho', '#80512c', .8, kind='madeira', tile=.16, bump=.9, vary=.14),
    prego=lambda: mat('prego', '#4b4744', .45, .8), vermelho=lambda: mat('vermelho_kit', '#d3201f', .32, coat=.4, kind='plastico', tile=.08, bump=.12, vary=0.), amarelo=lambda: mat('amarelo', '#f0a91c', .4, kind='plastico', tile=.05, bump=.2),
    luz=lambda: mat('lampada', '#ffd25a', .3, emit=6.), papel=lambda: mat('papel', '#e9dcc0', .9), tinta=lambda: mat('tinta_preta', '#101214', .5))
def m(k): return M_[k]()


def grain(g, ax):
    """uv com o veio correndo no eixo ax"""
    V = A(g[0]); o = [k for k in range(3) if k != ax]; T_ = []; h = float(V[:, o].sum()) * 7.31 % 1
    for f in g[1]:
        p = V[list(f)]; n = np.abs(np.cross(p[1] - p[0], p[2] - p[0])); k = o[0] if n[o[0]] < n[o[1]] else o[1]
        T_.append([(q[k] + h, q[ax] + h*.7) for q in p])
    return g[0], g[1], T_


def plank(size, ax=0, bev=.006, warp=.0, seed=0):
    g = box(size, bev, 2); return grain(g, ax)


def beam(a, b, w, h=None, bev=.008, up=Z):
    """viga de madeira de a ate b"""
    a, b = A(a, float), A(b, float); d = b - a; L = np.linalg.norm(d); d = d / L; up = up if abs(d @ up) < .95 else Y
    x = unit(np.cross(up, d)); M = np.eye(4); M[:3, 0] = x; M[:3, 1] = np.cross(d, x); M[:3, 2] = d; M[:3, 3] = (a + b) / 2
    return xf(grain(box((w, h or w, L), bev, 2), 2), M)


def nail(p, n=-Y, r=.007): return xf(lathe([(r, -.004), (r, .001), (r*.7, .0035), (r*.2, .0042)], 10), frame(p, n))


def flatlogo(P, u, v, s, off=.0015): a, b = logo(); return decal(P, a, u, v, s, off, .03), decal(P, b, u, v, s, off, .03)


# ---------------- chapeus (z = 0 na aba; a boca veste a cabeca)
def crown(prof, n=2.9, N=48, asp=1.0, caps=(False, True)): return Surf([(0, 0, z) for _, z in prof], X, Y, [r for r, _ in prof], [r*asp for r, _ in prof], n, vref=.05)


def hat(lona=None, fita=None, brim=.335, lg=True):
    lona = lona or m('lona'); fita = fita or m('couro')
    C = crown([(.203, -.012), (.205, .0), (.203, .04), (.196, .09), (.186, .128), (.172, .142), (.150, .146), (.10, .138), (.05, .136), (.002, .136)])
    G = []
    for r in np.linspace(0, 1, 9):
        a = np.linspace(0, 2*np.pi, 73); rr = .200 + (brim - .200)*r; e = 2/(2.9 - .8*r); c, s = np.cos(a), np.sin(a)
        G.append(np.stack([np.sign(c)*np.abs(c)**e*rr, np.sign(s)*np.abs(s)**e*rr, .002 - .012*r + .024*r*r*np.abs(c)**2 - .010*r*r*np.abs(s)], -1))
    br = solid(A(G)[::-1], .009); ring = crown([(.203, .004), (.2085, .006), (.209, .020), (.2075, .036), (.2, .039)]).mesh(56, (False, False)); st = []
    BS = lambda r: A(G)[int(r*8)]
    for r in (6, 7): st.append(tube(A(G)[r][:-1] + A([0, 0, .0052]), .0012, 4, True))
    o = [('Copa', C.mesh(56, (False, True)), lona), ('Aba', br, lona), ('Fita', ring, fita), ('Costura', join(st), mat('costura_clara', '#a98558', .9))]
    if lg: a, b = logo(); o += [('Logo', join([decal(C, a, 0, .062, .105, .0015, .012)]), m('logo')), ('Logo2', decal(C, b, 0, .062, .105, .0015, .012), m('logo2'))]
    return o


def cap_hat():
    lona = m('lona'); C = crown([(.199, -.03), (.201, .0), (.202, .04), (.196, .085), (.178, .120), (.145, .143), (.095, .156), (.04, .161), (.002, .162)], 2.7); G = []
    for r in np.linspace(0, 1, 9):
        a = np.linspace(-1, 1, 33); x = a * .168; y0 = -.1985*(1 - np.abs(a*.168/.201)**2.7)**(1/2.7); y = y0 - .150*r*np.sqrt(np.maximum(1 - np.abs(a)**2.6, 0)); G.append(np.stack([x, y, -.006 - .016*r - .030*a*a*1.0 + .010*r*(1 - a*a)], -1))
    v = solid(A(G), .010); seam = [strip(C, [(u*float(np.interp(z, C.V, C.L)), z) for z in np.linspace(0, C.V[-1] - .02, 18)], .004, .0015) for u in (-.333, -.167, .167, .333, .4999)]
    btn = xf(ball((.012, .012, .007), 12, 7), T(0, 0, .163)); a, b = logo(); st = [tube(A(G)[r][1:-1] + A([0, 0, .0058]), .001, 4) for r in (2, 4, 6)]
    return [('Copa', C.mesh(56, (False, True)), lona), ('Aba', v, lona), ('Gomos', join(seam + [btn]), lona), ('Costura', join(st), mat('costura_clara', '#a98558', .9)), ('Logo', decal(C, a, 0, .058, .125, .0015, .012), m('logo')), ('Logo2', decal(C, b, 0, .058, .125, .0015, .012), m('logo2'))]


def helmet():
    c = mat('capacete', '#f08a12', .28, coat=.5, kind='plastico', tile=.08, bump=.08, vary=0.); C = crown([(.210, -.03), (.212, .0), (.211, .05), (.202, .10), (.180, .142), (.143, .172), (.095, .189), (.04, .196), (.002, .197)], 2.5); G = []
    for r in np.linspace(0, 1, 6):
        a = np.linspace(0, 2*np.pi, 73); fr = np.maximum(-np.sin(a), 0); rr = .209 + r*(.026 + .062*fr**1.6); e = 2/2.5; co, s = np.cos(a), np.sin(a)
        G.append(np.stack([np.sign(co)*np.abs(co)**e*rr, np.sign(s)*np.abs(s)**e*rr, -.026 - .012*r - .006*r*fr], -1))
    rim = solid(A(G)[::-1], .010); top = C.V[-1]; rid = [strip(C, [(u0 * max(.1, 1 - (z/top)**3), z) for z in np.linspace(.075, top - .015, 16)], .030, .008) for u0 in (0, )]
    rid += [strip(C, [(sd*.085*max(.2, 1 - (z/top)**4*.5), z) for z in np.linspace(.085, top - .045, 14)], .016, .006) for sd in (1, -1)]
    pl = decal(C, [[[(-.042, -.032), (.042, -.032), (.048, .02), (.028, .030), (0, .046), (-.028, .030), (-.048, .02)]]], 0, .052, 1, .0102, .012); a, b = logo()
    return [('Casco', C.mesh(56, (False, True)), c), ('Aba', rim, c), ('Nervuras', join(rid), c), ('Placa', pl, m('branco')), ('Logo', decal(C, a, 0, .034, .062, .0115, .012), m('logo')), ('Logo2', decal(C, b, 0, .034, .062, .0115, .012), m('logo2'))]


# ---------------- acessorios
def bottle():
    P = [(.030, 0), (.041, .002), (.045, .008), (.045, .165), (.043, .178), (.036, .190), (.031, .194), (.031, .200)]; S = Surf([(0, 0, z) for _, z in P], X, Y, [r for r, _ in P], [r for r, _ in P], 2, vref=.09); lg = [decal(S, g, 0, .075, .062, .0008, .01) for g in logo()]
    lid = [lathe([(.0345, .198), (.036, .200), (.036, .226), (.034, .229), (.016, .231), (.014, .233), (.014, .250), (.017, .252), (.017, .262), (.014, .265)], 32)] + [xf(box((.003, .004, .022), .001, 1), R(a, 'Z') @ T(.0362, 0, .213)) for a in np.arange(0, 360, 15)]
    h = tube(catmull([(-.030, 0, .222), (-.052, 0, .226), (-.066, 0, .212), (-.068, 0, .19), (-.064, 0, .165), (-.054, 0, .152), (-.043, 0, .150)], 5), .0062, 9); st = lathe([(.0452, .142), (.0472, .144), (.0472, .156), (.0452, .158)], 32, (False, False))
    return [('Corpo', S.mesh(40, (True, True)), m('verde')), ('Tampa', join(lid), m('preto')), ('Alca', join([h, st]), m('preto')), ('Logo', join(lg), m('branco'))]


def binocular():
    o, gl, rub, mt = [], [], [], []
    for s in (1, -1):
        M = T(s*.043, 0, .040) @ R(s*3, 'Z') @ R(90, 'X')
        rub.append(xf(lathe([(.026, -.055), (.027, -.045), (.030, -.01), (.0365, .035), (.039, .050), (.039, .078), (.036, .082), (.0335, .082), (.0325, .070)], 32, (True, False)), M)); gl.append(xf(lathe([(.033, .069), (.020, .073), (.001, .075)], 28, (False, True)), M))
        for z in (.052, .060, .068): rub.append(xf(lathe([(.039, z), (.0402, z + .001), (.0402, z + .004), (.039, z + .005)], 32, (False, False)), M))
        N = T(s*.036, .052, .052) @ R(-90, 'X'); rub.append(xf(lathe([(.0205, -.02), (.0205, .010), (.0225, .012), (.0225, .030), (.019, .034), (.015, .034), (.014, .026)], 26, (True, False)), N)); gl.append(xf(lathe([(.0142, .026), (.001, .028)], 20, (False, True)), N))
        rub.append(xf(box((.030, .045, .045), .012, 3), T(s*.040, .030, .046)))
    mt += [xf(lathe([(.010, -.03), (.012, -.028), (.012, .028), (.010, .03)], 20), T(0, .012, .056) @ R(90, 'X')), xf(box((.062, .020, .012), .004), T(0, -.030, .046)), xf(box((.062, .018, .012), .004), T(0, .034, .050))]
    mt += [xf(box((.0022, .002, .016), 0), T(0, .012, .056) @ R(a, 'Y') @ T(.0122, 0, 0) @ R(90, 'X')) for a in np.arange(0, 360, 20)]
    cord = tube(catmull([(-.066, .03, .060), (-.085, .06, .030), (-.06, .10, .004), (0, .115, .004), (.06, .10, .004), (.085, .06, .030), (.066, .03, .060)], 6), .0025, 6)
    return [('Corpo', join(rub), m('preto')), ('Ponte_Foco', join(mt), m('preto2')), ('Lentes', join(gl), m('vidro')), ('Cordao', cord, m('tinta'))]


def camera():
    b = [xf(box((.135, .052, .085), .009, 3), T(0, 0, .0435)), xf(box((.052, .050, .034), .008, 3, .72), T(.004, -.002, .098)), xf(box((.030, .028, .076), .011, 3), T(-.056, -.032, .042))]
    tx = [panel(Plane((-.056, -.0462, .042)), 0, 0, .022, .060, .0012, .006, .001, (3, 4)), panel(Plane((.052, -.026, .040)), 0, 0, .026, .062, .0012, .006, .001, (3, 4))]
    L = T(.010, -.024, .046) @ R(90, 'X'); ln = [xf(lathe([(.033, 0), (.034, .004), (.034, .014), (.0365, .016), (.0365, .040), (.0345, .042), (.0345, .050), (.0375, .052), (.0375, .072), (.035, .075), (.032, .075), (.029, .062)], 40, (False, False)), L)]
    ln += [xf(box((.0016, .0020, .020), 0), L @ R(a, 'Z') @ T(.0368, 0, .028)) for a in np.arange(0, 360, 9)]
    gl = [xf(lathe([(.0295, .062), (.018, .067), (.001, .069)], 32, (False, True)), L)]; ch = [xf(lathe([(.0352, .0445), (.0357, .045), (.0357, .047), (.0352, .0475)], 40, (False, False)), L)]
    d = lambda x, y, r, h, z=.086: xf(lathe([(r, 0), (r, h - .001), (r - .001, h)], 20), T(x, y, z)); dial = [d(-.046, .002, .012, .010), d(.046, .004, .013, .009), d(.046, .004, .007, .012), d(-.056, -.030, .008, .007, .080)]
    ch += [d(-.056, -.030, .0055, .0105, .080), xf(box((.022, .016, .003), .001, 1), T(.004, .004, .1165))]
    scr = [xf(box((.074, .002, .050), .002, 1), T(-.004, .0268, .042))]; red = [xf(box((.004, .0012, .012), 0), T(-.0415, -.0462, .060))]
    lug = [xf(tube([(math.cos(a)*.006, 0, math.sin(a)*.006) for a in np.linspace(0, 6.28, 11)[:-1]], .0012, 5, True), T(s*.071, 0, .072)) for s in (1, -1)]
    sp = catmull([(-.071, 0, .072), (-.095, .02, .045), (-.10, .06, .006), (-.04, .105, .004), (.05, .10, .004), (.10, .06, .006), (.095, .02, .045), (.071, 0, .072)], 6)
    strap = sweep(sp, [(0, .007, .0012), (1, .007, .0012)], hint=unit(np.stack([sp[:, 0], sp[:, 1] - .03, sp[:, 2]*0 + .02], 1)), n=4).mesh(8)
    return [('Corpo', join(b), m('preto2')), ('Textura', join(tx), m('preto')), ('Lente', join(ln), m('preto')), ('Vidro', join(gl), m('vidro')), ('Botoes', join(dial), m('preto')), ('Cromados', join(ch + lug), m('cromo')), ('Tela', join(scr), mat('tela', '#0c1018', .08, coat=1.)), ('Detalhe', join(red), m('vermelho')), ('Alca', strap, m('tinta'))]


def compass():
    case = [lathe([(.030, 0), (.034, .003), (.036, .008), (.036, .016), (.034, .019), (.0315, .0185), (.0305, .0155)], 40, (True, False))]; M = T(0, .038, .017) @ R(-72, 'X') @ T(0, .036, 0) @ R(180, 'X') @ T(0, 0, 0)
    M = T(0, .0375, .019) @ R(78, 'X') @ T(0, .036, 0); case.append(xf(lathe([(.034, -.004), (.036, -.002), (.036, .003), (.034, .006), (.0315, .006), (.0305, .003)], 40, (True, False)), M)); ins = xf(lathe([(.0306, .003), (.001, .003)], 32, (False, True)), M)
    case += [xf(lathe([(.003, -.009), (.003, .009)], 10), T(0, .038, .018) @ R(90, 'Y')), xf(tube([(a, 0, b) for a, b in rrect(0, 0, .015, .013, .004)[:-1]], .0016, 7, True), T(0, -.0385, .012) @ R(90, 'X')), xf(box((.010, .005, .007), .0015), T(0, -.036, .011))]
    case.append(xf(tube([(a, b, 0) for a, b in rrect(0, 0, .016, .012, .004)[:-1]], .0016, 7, True), M @ T(0, .041, .001)))
    dial = lathe([(.0306, .0150), (.001, .0150)], 32, (False, True)); P = Plane((0, 0, .0152), X, Y); star = []
    for k in range(8):
        a = k*math.pi/4 + math.pi/2; l = .0195 if k % 2 == 0 else .012; w = .0030; c, s = math.cos(a), math.sin(a); star.append(decal(P, [[[(c*l, s*l), (-s*w, c*w), (s*w, -c*w)]]], 0, 0, 1, .0002, .05))
    star += [xf(box((.0035, .0007, .0003), 0), R(a, 'Z') @ T(.0282, 0, .0154)) for a in np.arange(0, 360, 15)]
    for t, a in (('N', 90), ('L', 0), ('S', 270), ('O', 180)): star.append(text(P, t, .0238*math.cos(math.radians(a)), .0238*math.sin(math.radians(a)) - .0025, .0052, .0003))
    q = lambda a: xf(([(0, .019, 0), (-.0026, 0, 0), (.0026, 0, 0), (0, 0, .0012)], [(0, 1, 3), (0, 3, 2), (1, 2, 3)], [[(0, 0)]*3]*3), R(a, 'Z') @ T(0, 0, .0166)); pin = lathe([(.0022, .015), (.0022, .018), (.001, .0186)], 12)
    return [('Caixa', join(case), m('latao')), ('Forro', ins, mat('forro', '#2a211d', .8)), ('Mostrador', dial, m('tinta')), ('Rosa_dos_Ventos', join(star), m('branco')), ('Agulha_Norte', q(-35), m('vermelho')), ('Agulha_Sul', q(145), m('branco')), ('Pino', pin, m('latao'))]


def flashlight():
    M = T(0, 0, .050) @ R(90, 'X'); r = lambda p, N=32, c=(False, False): xf(lathe(p, N, c), M)
    hd = Surf([(0, -y, .050) for y in (.020, .050, .085, .112, .118, .118, .108, .085)], X, Z, A([.030, .038, .046, .050, .050, .044, .043, .036]), A([.030, .036, .042, .046, .046, .040, .039, .033]), 5, ref=-90).mesh(36, (False, False))
    body = [r([(.022, -.14), (.024, -.138), (.024, -.118), (.0205, -.114), (.0205, -.02), (.024, -.012), (.027, .0), (.030, .020), (.031, .030)], 32, (True, False))] + [r([(.0205, z), (.0232, z + .002), (.0232, z + .007), (.0205, z + .009)]) for z in (-.012, .0)]
    ye = r([(.0206, -.110), (.0222, -.108), (.0222, -.030), (.0206, -.028)]); rib = [xf(box((.004, .0022, .070), .001, 1), M @ R(a, 'Z') @ T(.0222, 0, -.069) @ R(90, 'Z')) for a in np.arange(0, 360, 30)]
    refl = r([(.032, .085), (.020, .070), (.013, .064)]); lamp = r([(.0135, .064), (.012, .074), (.006, .080), (.001, .081)], 24, (False, True)); sw = [xf(box((.014, .022, .006), .0025), T(0, .010, .0765)), xf(tube(catmull([(0, -.085, .090), (0, -.080, .108), (0, -.055, .110), (0, -.045, .086)], 5), .0040, 8), np.eye(4))]
    return [('Corpo', join([hd] + body), m('preto')), ('Empunhadura', join([ye]), m('amarelo')), ('Frisos', join(rib), m('preto2')), ('Refletor', refl, m('cromo')), ('Lampada', lamp, m('luz')), ('Botao_Alca', join(sw), m('preto2'))]


def staff(L=1.30):
    rnd = np.random.default_rng(5); z = np.linspace(0, L, 46); P = np.stack([.010*np.sin(z*5) + .006*np.sin(z*13 + 1), .008*np.sin(z*6.3 + 2), z], 1); r = .017 + .006*z/L + .0022*np.sin(z*23) + .0015*np.sin(z*51 + 2) + .006*np.exp(-((z - L*.80)/.035)**2) + .005*np.exp(-((z - L*.97)/.02)**2)
    r[0] *= .75; S = sweep(P, list(zip(z/L, r, r*.94)), hint=Y, n=2.2); k = P[37]; br = sweep(catmull([k, k + A([.030, 0, .045]), k + A([.062, .004, .085]), k + A([.074, .004, .112])], 6), [(0, .019, .019), (.5, .0165, .016), (.9, .0185, .018), (1, .015, .015)], hint=Y, n=2.2).mesh(14)
    kn = [xf(ball((.010, .008, .015), 10, 7), T(*(P[i] + A([c*r[i]*.8, s*r[i]*.8, 0])))) for i, c, s in ((10, .7, -.7), (19, -.9, -.4), (28, .4, .9), (33, -.6, -.8))]
    top = [xf(lathe([(.020, 0), (.016, .003), (.001, .004)], 14), T(*P[-1]))]; f = lambda g: (g[0], g[1], [[(q[0], q[1]) for q in t] for t in g[2]])
    return [('Madeira', f(join([S.mesh(16), br] + kn)), m('galho')), ('Corte', join(top), mat('corte_madeira', '#c99a63', .8))]


def map_img(n=512):
    y, x = np.mgrid[0:n, 0:n] / n; h = fft(2.2, 1, 24, seed=21); h2 = fft(1.8, 1, 60, seed=22); col = lambda c: hexrgb(c)[None, None]
    im = np.where((h > .9)[..., None], col('#cdb88c'), np.where((h > .1)[..., None], col('#8fb05a'), np.where((h > -.8)[..., None], col('#6f9a48'), col('#567f3c')))); im = im * (1 + .03*h2[..., None])
    c = (np.abs(np.roll(h, 1, 0) - h) + np.abs(np.roll(h, 1, 1) - h)); lv = np.abs((h*3) % 1 - .5) < .03 + c*2; im[lv] *= .90
    rx = .12 + .75*y + .07*np.sin(y*9) + .03*np.sin(y*23); d = np.abs(x - rx); im[d < .050] = hexrgb('#e4d9b5'); im[d < .042] = hexrgb('#3f8fd0'); im[d < .020] = hexrgb('#57a6e2')
    for a, b, f, w in ((.25, .35, 8, .006), (.62, -.25, 11, .006), (.80, .1, 14, .005)): t = np.abs(y - (a + b*x + .04*np.sin(x*f))); im[t < w] = hexrgb('#efe0b4');
    q = np.hypot(x - .84, y - .78); im[(q < .035)] = hexrgb('#c9302a'); im[q < .016] = hexrgb('#ffffff');
    for g in (.25, .5, .75): im[np.abs(x - g) < .0025] *= .85; im[np.abs(y - g) < .0025] *= .93
    e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); im[e < .035] = hexrgb('#efe4c8'); return im


def map_(w=.40, h=.28, stand=True):
    mm = mat('mapa', '#ffffff', .85, img=map_img()); n, k = 25, 9; xs = np.linspace(0, 1, n); zig = np.abs(((xs*2) % 1) - .5) * -.10 * 1; zig = np.where(xs == 1, -.05, zig)
    G = np.stack(np.broadcast_arrays((xs - .5)*w*.93, zig, (np.linspace(0, 1, k)*h)[:, None]), -1).copy(); G[..., 1] += .012*np.sin(G[..., 2]*9); V = [tuple(p) for p in G.reshape(-1, 3)]; F = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(k-1) for i in range(n-1)]
    uv = np.stack(np.broadcast_arrays(xs, np.linspace(0, 1, k)[:, None]), -1).reshape(-1, 2); back = ([(a, b + .0016, c) for a, b, c in V], [f[::-1] for f in F], [[uv[i] for i in f[::-1]] for f in F])
    return [('Frente', (V, F, [[uv[i] for i in f] for f in F]), mm), ('Verso', back, m('papel'))]


def tablet():
    return [('Corpo', xf(box((.205, .012, .285), .005, 3), T(0, 0, .1425)), m('preto2')), ('Tela', xf(box((.186, .002, .262), .001, 1), T(0, -.0062, .1425)), mat('tela', '#0c1018', .08, coat=1.)), ('Camera', xf(lathe([(.008, 0), (.008, .002), (.006, .003)], 18), T(.075, .006, .255) @ R(-90, 'X')), m('vidro')), ('Logo', join(flatlogo(Plane((0, .0062, .14), -X, Z), 0, 0, .07, .0006)), mat('logo_cinza', '#6d7078', .4, .6))]


def radio():
    b = [xf(box((.052, .034, .120), .007, 3), T(0, 0, .060)), xf(lathe([(.0075, 0), (.0075, .012), (.0055, .016), (.0050, .125), (.0030, .130)], 14), T(-.015, .002, .118)), xf(lathe([(.008, 0), (.008, .012), (.007, .014)], 14), T(.014, .002, .118)), xf(box((.006, .016, .050), .002), T(-.0275, 0, .075))]
    g = [xf(box((.034, .002, .003), .0008, 1), T(0, -.0178, z)) for z in np.linspace(.018, .052, 7)]
    return [('Corpo', join(b), m('preto')), ('Grade', join(g), m('preto2')), ('Visor', xf(box((.034, .002, .022), .001, 1), T(0, -.0172, .088)), mat('visor', '#8fb7a0', .2, emit=.4)), ('Botoes', join([xf(box((.009, .002, .006), .001, 1), T(x, -.0175, .066)) for x in (-.012, 0, .012)]), m('amarelo'))]


def lantern():
    f = lambda p, N=32, c=(True, True): lathe(p, N, c); mt = [f([(.060, 0), (.064, .004), (.064, .030), (.058, .040), (.040, .050), (.036, .058), (.036, .066)]), xf(f([(.036, 0), (.052, .004), (.054, .012), (.040, .022), (.034, .040), (.038, .046), (.028, .058), (.014, .064)]), T(0, 0, .170))]
    for s in (1, -1): mt += [tube(catmull([(s*.058, 0, .030), (s*.070, 0, .060), (s*.070, 0, .170), (s*.056, 0, .205), (s*.030, 0, .212)], 6), .0065, 10), tube([(s*.062, 0, .020), (s*.074, 0, .020)], .006, 8)]
    mt += [tube(catmull([(-.070, 0, .165), (-.078, 0, .23), (-.045, 0, .285), (0, 0, .298), (.045, 0, .285), (.078, 0, .23), (.070, 0, .165)], 6), .0028, 8), xf(lathe([(.007, 0), (.007, .018), (.011, .02), (.011, .026)], 12), T(.0, -.060, .018) @ R(90, 'X'))]
    for z in (.085, .145): mt.append(tube([(math.cos(a)*.047, math.sin(a)*.047, z) for a in np.linspace(0, 6.283, 29)[:-1]], .0016, 6, True))
    fl = lathe([(.006, .062), (.013, .078), (.013, .090), (.008, .108), (.002, .122)], 16); gl = f([(.034, .064), (.046, .090), (.048, .115), (.044, .140), (.034, .168)], 32, (False, False))
    return [('Estrutura', join(mt), mat('ferro_lampiao', '#3b2f2a', .42, .7)), ('Chama', fl, m('luz')), ('Vidro', gl, mat('vidro_lampiao', '#ffe9b0', .05, alpha=.22, coat=1.))]


# ---------------- itens interativos
def clue():
    o = [grain(xf(box((.085, .060, .80), .012, 2), T(0, .03, .40)), 2)]; B = []
    for k, (z, w) in enumerate(((.62, .56), (.44, .56))):
        c = .035; pr = [(-w/2 + c, -.085), (w/2 - c, -.085), (w/2, -.085 + c), (w/2, .085 - c), (w/2 - c, .085), (-w/2 + c, .085), (-w/2, .085 - c), (-w/2, -.085 + c)]; B.append(xf(prism(pr, .036), T(0, -.012, z) @ R((-1, 1.2)[k], 'Y')))
    P = Plane((0, -.0305, .53)); return [('Poste', join(o), m('madeira2')), ('Tabuas', grain(join(B), 0), m('madeira')), ('Interrogacao', extr(P, '?', 0, -.105, .21, .012), m('branco')), ('Pregos', join([nail((x, -.030, z)) for x in (-.235, .235) for z in (.655, .40)] + [nail((0, -.0025, .77))]), m('prego'))]


def prism(poly, t, bev=.006):
    """poligono XZ com espessura em Y e quinas chanfradas"""
    bm = bmesh.new(); vs = [bm.verts.new((x, -t/2, z)) for x, z in poly]; f = bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, t, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=2, profile=.5, affect='EDGES')
    bm.verts.index_update(); V = [tuple(v.co) for v in bm.verts]; F = [tuple(v.index for v in q.verts) for q in bm.faces]; bm.free(); return V, F, boxuv(V, F)


def extr(P, s, u, v, h, t, wide=1.):
    """texto em relevo"""
    V, F = text2d(s); Q = V*A([h*wide, h]) + A([u, v]); n = len(V); W = np.concatenate([P.map(Q, t), P.map(Q, -.001)]); E = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]): E[a, b] = 1
    G = list(F) + [(b, a, a + n, b + n) for a, b in E if (b, a) not in E]; W = [tuple(p) for p in W]; return W, G, boxuv(W, G)


def chest():
    w, d, h = .56, .36, .24; wd, go = [], []; N = 4
    for k in range(N): z = (k + .5)*h/N; wd.append(xf(grain(box((w - .02, d - .02, h/N - .004), .004, 2), 0), T(0, 0, z + .01)))
    zt = h + .012; r = d/2 - .012
    for k in range(7):
        a = (k + .5)*180/7; wd.append(xf(grain(box((w - .02, 2*r*math.sin(math.radians(90/7)) - .003, .020), .004, 2), 0), T(0, 0, zt) @ R(a - 90, 'X') @ T(0, 0, r)))
    half = lambda s, R_: [(math.cos(t)*R_, math.sin(t)*R_) for t in np.linspace(0, math.pi, 17)]
    for s in (1, -1): e = prism(half(1, r - .006), .012, .002); wd.append(xf(e, T(s*(w/2 - .018), 0, zt) @ R(90, 'Z')))
    for x in (-w/2 + .025, w/2 - .025):
        P = [(x, math.cos(t)*(d/2 + .004), zt + math.sin(t)*(d/2 + .004)) for t in np.linspace(0, math.pi, 21)]; go.append(sweep(P, [(0, .030, .010), (1, .030, .010)], hint=[(0, math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi, 21)], n=6).mesh(16))
        for y in (-1, 1): go.append(xf(box((.058, .018, h + .01), .005), T(x, y*(d/2 - .002), h/2 + .005)))
    for y in (-1, 1): go += [xf(box((w + .016, .022, .040), .006), T(0, y*(d/2 - .002), z)) for z in (.022, h - .014, h + .030)]
    for s in (-1, 1): go += [xf(box((.022, d + .01, .040), .006), T(s*(w/2 - .002), 0, z)) for z in (.022, h - .014, h + .030)]
    lock = [xf(box((.085, .026, .060), .008, 3), T(0, -d/2 - .010, h + .028)), xf(box((.085, .028, .070), .010, 3), T(0, -d/2 - .011, h - .040))]; rv = [nail((x, -d/2 - .013, z), r=.008) for x in (-w/2 + .025, w/2 - .025) for z in (.022, h - .014, h + .030)] + [nail((0, -d/2 - .023, h + .030), r=.010)]
    key = [xf(prism([(-.009, .009), (-.009, -.009), (.009, -.009), (.009, .009)], .004, .001), T(0, -d/2 - .026, h - .035)), xf(box((.007, .004, .022), .001, 1), T(0, -d/2 - .026, h - .050))]
    return [('Madeira', join(wd), m('madeira2')), ('Ferragens', join(go), m('ouro')), ('Fechadura', join(lock), m('ouro')), ('Rebites', join(rv), m('prego')), ('Buraco_Chave', join(key), m('tinta'))]


def medal():
    c = .155; M = T(0, 0, c) @ R(90, 'X'); rim = [xf(lathe([(.120, -.018), (.146, -.018), (.152, -.012), (.152, .012), (.146, .018), (.130, .018), (.124, .010)], 64, (True, False)), M)]; face = xf(lathe([(.1245, .010), (.001, .010)], 56, (False, True)), M)
    lp = [xf(tube([(a, 0, b) for a, b in rrect(0, 0, .085, .052, .014)[:-1]], .0085, 10, True), T(0, 0, c + .186)), xf(box((.050, .024, .022), .006), T(0, 0, c + .156))]; P = Plane((0, -.0102, c)); mt = [(-.085, 0), (0, .115), (.085, 0)]
    dk = [(-.088, -.045), (-.052, .012), (-.036, -.004), (0, .062), (.030, .006), (.045, .022), (.088, -.045)]; gr = [(-.076, -.039), (-.045, -.008), (-.030, -.018), (0, .030), (.024, -.012), (.042, .000), (.076, -.039)]
    ex = lambda q, t: xf(prism(q, t*2, .001), T(0, -.010, c)); rv = [nail((math.cos(a)*.137, -.0175, c + math.sin(a)*.137), r=.005) for a in np.radians([45, 135, 225, 315])]
    tk = [xf(box((.010, .002, .004), 0), T(0, -.0108, c) @ R(a, 'Y') @ T(.108, 0, 0)) for a in np.arange(0, 360, 30)]
    return [('Aro', join(rim + lp), m('ouro')), ('Face', face, mat('ouro_fosco', '#d28f1c', .45, .7)), ('Montanha_Contorno', ex(dk, .003), mat('logo_escuro', '#12402c', .5)), ('Montanha_Verde', ex(gr, .0045), mat('verde_medalha', '#2f7d25', .45)), ('Detalhes', join(rv + tk), m('latao'))]


def sos():
    b = [xf(box((.36, .130, .250), .022, 4), T(0, 0, .127))]; lid = [xf(box((.372, .140, .016), .007, 3), T(0, 0, .172))]; cl = [xf(box((.046, .020, .050), .007, 3), T(x, -.066, .176)) for x in (-.115, .115)]
    ft = [xf(box((.050, .020, .022), .006), T(x, -.060, .022)) for x in (-.125, .125)]; hd = tube(catmull([(-.065, 0, .250), (-.065, 0, .290), (-.052, 0, .306), (0, 0, .308), (.052, 0, .306), (.065, 0, .290), (.065, 0, .250)], 6), .0115, 12); cs = [xf(box((.020, .03, .016), .005), T(x, 0, .254)) for x in (-.065, .065)]
    w, l = .023, .066; cr = [(-w, -l), (w, -l), (w, -w), (l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w)]
    return [('Maleta', join(b + lid + ft), m('vermelho')), ('Fechos', join(cl), m('vermelho')), ('Alca', join([hd] + cs), m('preto')), ('Cruz', xf(prism(cr, .012, .002), T(0, -.066, .108)), m('branco'))]


def pack_item():
    b = backpack(); f = lambda n: mat(n + '#3b2d2c', '#3b2d2c', .72, kind='tecido', tile=.07, bump=.5, vary=.07); M = R(180, 'Z') @ T(0, -.258, -.70); st = []
    for s in (1, -1):
        P = catmull([(s*.10, .175, 1.31), (s*.115, .12, 1.32), (s*.125, .085, 1.20), (s*.135, .080, 1.02), (s*.145, .10, .86), (s*.150, .165, .78)], 8); st.append(sweep(P, [(0, .030, .0085), (.7, .030, .0085), (.8, .014, .004), (1, .014, .004)], hint=-Y*1. + Z*.2, n=4.5).mesh(20))
    return [('Corpo', xf(b['corpo'], M), f('mochila')), ('Fitas', xf(join([b['fitas']] + st), M), f('fita')), ('Costuras', xf(b['costura'], M), mat('costura_mochila', '#6b5650', .9)), ('Fivelas', xf(b['metal'], M), mat('fivela', '#6a5b4c', .35, .7)), ('Logo', xf(b['logo'], M), mat('logo_branco', '#f2f2f0', .6))]


# ---------------- objeto com partes separadas
def asset(name, parts, where, at=(0, 0, 0), rot=0., scale=1., sharp=42):
    e = bpy.data.objects.new(name, None); e.empty_display_type = 'PLAIN_AXES'; e.empty_display_size = .1; coll(f'{where}/{name}').objects.link(e)
    for n, g, mt in parts: make(f'{name}_{n}', (g, mt), f'{where}/{name}', sharp, e)
    e.location = at; e.rotation_euler.z = math.radians(rot); e.scale = (scale,)*3; return e


ITENS = [('Mochila', pack_item), ('Chapeu', hat), ('Binoculo', binocular), ('Camera', camera), ('Cantil', bottle), ('Mapa', map_), ('Bussola', compass), ('Cajado', staff), ('Lanterna', flashlight), ('Lampiao', lantern), ('Tablet', tablet), ('Radio', radio)]
INTER = [('Pista', clue), ('Bau', chest), ('Medalha', medal), ('Kit_SOS', sos)]
