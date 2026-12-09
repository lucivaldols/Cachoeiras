"""Os cinco personagens jogaveis e suas poses de apresentacao."""
from personagem import *
from itens import *

CAB = w_bone('cabeca')


def wear(s, name, parts, M, w=CAB, sub='Acessorios', head=True, only=None):
    for n, g, mt in parts:
        if only and n not in only: continue
        s.add(f'{name}_{n}', [(xf(g, M), mt, w)], sub, 42, head)


def grip(side, g=0., x=.350, k=1.): return T(side*x, g*k, .672) @ R(90, 'X') @ np.diag([k, k, k, 1.])


def uniform(s, color, plate='#1f2a1c', patch=True, name='NOME'):
    """bolsos no peito, plaqueta, emblema e insignia na manga"""
    m1 = mat(f'tecido{color}', color, .85, kind='tecido', tile=.10, bump=.35, vary=.035); pk = [pocket(TORSO, sd*.122, 1.065, .104, .118, .010) for sd in (1, -1)]
    s.add('Bolsos_Peito', [(join([p[0] for p in pk]), m1, w_torso)]); s.add('Bolsos_Peito_Costuras', [(join([p[1] for p in pk]), mat('costura_u' + color, '#%02x%02x%02x' % tuple(int(v*175) for v in hexrgb(color)), .9), w_torso)]); s.add('Bolsos_Peito_Botoes', [(join([p[2] for p in pk]), mat('botao_metal', '#b79a63', .35, .7), w_torso)])
    wh = mat('tinta_branca', '#f7f6f1', .55); a, b = logo(); ins = [(panel(TORSO, -.122, 1.152, .088, .021, .004, .004, .001, (5, 2)), mat('plaqueta' + plate, plate, .4), w_torso), (text(TORSO, name, -.122, 1.1465, .011, .0055, .9), wh, w_torso),
        (decal(TORSO, [[[(-.032, -.004), (.032, -.004), (.036, .018), (.020, .026), (0, .040), (-.020, .026), (-.036, .018)]]], .122, 1.142, 1, .0022, .01), wh, w_torso), (decal(TORSO, a, .122, 1.145, .046, .0034, .01), m('logo'), w_torso), (decal(TORSO, b, .122, 1.145, .046, .0034, .01), m('logo2'), w_torso)]
    if patch:
        S = SLEEVE; v = S.V[9]; g = [panel(S, 0, v, .062, .062, .004, .010, .0015, (4, 4))]; Q = [decal(S, q, 0, v + .014, -.046, .0056, .01) for q in (a, b)]
        ins += [(both(g[0]), wh, w_sleeve)] + [((V, [f[::-1] for f in F] if False else F, t), m(k), w_sleeve) for (V, F, t), k in zip(map(both, Q), ('logo', 'logo2'))]
    s.add('Insignias', ins, 'Acessorios')


def short_hair(s, seed=2, nape=True):
    g = [(cap(.016, wave=lambda u, v, p: .0035*math.cos(u*105 + 9*v) + .002*math.cos(u*47)), s.hair, CAB)]
    if nape:
        rnd = np.random.default_rng(seed); o = []
        for u in np.linspace(.30, .575, 9):
            for sd in (1, -1):
                for z, r in ((1.485 + .02*rnd.random(), .030), (1.435 + .02*rnd.random(), .027)):
                    if u < .34 and z > 1.45: continue
                    p, n = HEAD.at(sd*u, z); o.append(curl(p + n*.010, n, r, rnd, 10, 7))
        for sd in (1, -1):
            for u, z in ((.212, 1.632), (.195, 1.655), (.214, 1.60)): p, n = HEAD.at(sd*u, z); o.append(curl(p + n*.003, n, .019, rnd, 10, 7))
        g.append((join(o), s.hair, CAB))
    s.add('Cabelo', g, 'Cabeca', 70, True)


def guia_cajado():
    s = guia(); wear(s, 'Cajado', staff(), grip(1, .98), w_bone('item.L'), 'Cajado na mao', False); return s


def tourist():
    s = Person(dict(nome='Turista', pele='#d08a5c', cabelo='#2a1b14', colete=True, largura=.93, altura=.97)); s.body(); s.face(.86); short_hair(s)
    wear(s, 'Bone', cap_hat(), T(0, -.006, 1.668) @ R(-3, 'X')); s.shirt('#eceae4', 'camiseta', barra='#e2dfd6'); s.jacket('#e6dfd0', False)
    a, b = logo(); s.add('Camisa_Estampa', [(decal(TORSO, a, 0, 1.19, .10, .002, .012), m('logo'), w_torso), (decal(TORSO, b, 0, 1.19, .10, .002, .012), m('logo2'), w_torso)])
    s.pants('#474a50', True, ('#3c3a30', '#b9a24a'), '#54575e'); s.boots('#ebe5d8', '#f2efe8', '#c08a58', '#b86a35', sock='#f3f1ec'); s.bag('#2b4a80', VEST, '#f2f2f0', '#2c3038')
    k = 1.22; M = T(0, -.232, .995) @ np.diag([k, k, k, 1.]); wear(s, 'Camera', camera(), M, w_bone('peito'), head=False, only=('Corpo', 'Textura', 'Lente', 'Vidro', 'Botoes', 'Cromados', 'Tela', 'Detalhe'))
    bv = s.bvh(); o = []
    for sd in (1, -1):
        Q = catmull([(sd*.100, 0, 1.335), (sd*.104, 0, 1.28), (sd*.100, 0, 1.18), (sd*.088, 0, 1.085)], 6); r = [(p[0], bv.ray_cast(Vector((p[0], -.6, p[2])), Vector((0, 1, 0)))[0].y - .014, p[2]) for p in Q]; r[-1] = (r[-1][0], -.232, r[-1][2]); o.append(sweep(r, [(0, .010, .002), (1, .009, .002)], hint=-Y, n=4).mesh(8))
    s.add('Camera_Alca', [(join(o), m('tinta'), w_torso)], 'Acessorios'); s.add('Pulseira', [(wristband(.006), mat('pulseira', '#3a2c22', .6), w_side('antebraco'))], 'Acessorios'); return s


def tree_print():
    f = [(.072*(1 + .13*math.cos(9*t))*math.cos(t), .012 + .062*(1 + .13*math.cos(9*t))*math.sin(t)) for t in np.linspace(0, 2*np.pi, 91)[:-1]]
    tr = [(-.036, -.092), (-.012, -.078), (-.009, -.045), (-.028, -.020), (-.022, -.016), (-.004, -.034), (.0, -.005), (.006, -.034), (.026, -.014), (.031, -.019), (.010, -.046), (.013, -.078), (.036, -.092)]; return f, tr


def adventurer():
    s = Person(dict(nome='Aventureira', pele='#9c5731', cabelo='#1f1513', largura=.84, altura=.95, olho=1.2, fino=.82, cintura=.90)); s.body(); s.face(.82, True, 1.0)
    gr = lambda u, v, p: .0042*math.cos(math.atan2(p[0], p[1] + .30)*62); top = cap(.013, dv=-.004, wave=gr); s.add('Cabelo', [(top, s.hair, CAB)], 'Cabeca', 70, True)
    s.add('Cabelo_Rabo', [(puff((0, .200, 1.700), (.270, .135, .195), 150, 4, .028, .038), s.hair, CAB), (puff((0, .268, 1.51), (.265, .115, .185), 130, 5, .028, .037), s.hair, CAB), (puff((0, .285, 1.34), (.185, .090, .130), 70, 6, .025, .033), s.hair, CAB)], 'Cabeca', 70, True)
    t = np.linspace(-.06, np.pi + .06, 41); e = 2/3.5; c, sn = np.cos(t), np.sin(t); P = np.stack([np.sign(c)*np.abs(c)**e*.1905, .045 + .02*sn, 1.55 + np.sign(sn)*np.abs(sn)**e*.2165], 1); N_ = unit(np.stack([np.sign(c)*np.abs(c)**(2 - e), 0*t - .12, np.maximum(sn, 0)**(2 - e)], 1))
    s.add('Faixa_Cabelo', [(sweep(P, [(0, .017, .006), (.5, .021, .0075), (1, .017, .006)], hint=N_, n=3.5).mesh(16), mat('faixa_amarela', '#eac02c', .7, kind='tecido', tile=.04, bump=.7), CAB)], 'Cabeca', 60, True)
    er = [xf(tube([(0, .020*math.cos(a)*(1 - .25*math.sin(a)), .027*math.sin(a)) for a in np.linspace(0, 6.283, 25)[:-1]], .0034, 8, True), T(.196, .006, 1.462)), xf(ball((.0055, .0055, .0055), 10, 7), T(.196, .004, 1.497))]; s.add('Brincos', [(both(join(er)), m('ouro'), CAB)], 'Acessorios', 60, True)
    s.shirt('#e3a02c', 'camiseta', barra='#d8942a'); f, tr = tree_print(); s.add('Camisa_Estampa', [(decal(TORSO, [[f]], 0, 1.165, 1.05, .002, .012), mat('arvore_verde', '#2f7d2a', .8), w_torso), (decal(TORSO, [[tr]], 0, 1.165, 1.05, .0034, .012), mat('arvore_tronco', '#4c2f18', .8), w_torso)])
    s.pants('#5f6a35', True, ('#5a3a22', '#d1a637'), '#6a763c'); s.boots('#b0702f', '#8a5626', '#a5662a', '#e0b84a', sock=None); s.bag('#322f40', TORSO, '#f2f2f0', '#3a3028'); s.add('Pulseira', [(wristband(.0055, .826), m('ouro'), w_side('antebraco')), (wristband(.0055, .812), mat('pulseira_verde', '#3f7d3a', .6), w_side('antebraco'))], 'Acessorios'); return s


def firefighter():
    s = Person(dict(nome='Brigadista', pele='#a9613a', cabelo='#18110f', barba=True, luva='#1d1c1f', largura=1.02, altura=1.01)); s.body(); s.face(.95); short_hair(s, 4); wear(s, 'Capacete', helmet(), T(0, -.004, 1.672) @ R(-2, 'X'))
    c = '#e2641b'; s.shirt(c, 'polo', barra='#ee8a24', longa=True); uniform(s, c, '#2a2320', name='ITAITU'); s.pants(c, False, ('#1b1a1d', '#d9a92f'), refl=True); s.boots('#232124', '#161517', '#2c2a2e', '#57525a')
    rf = mat('refletivo', '#e9ecef', .25, .35); L = LONG; i = 14; st = Surf(L.C[i-2:i+3], L.AX[i-2:i+3], L.AY[i-2:i+3], L.RX[i-2:i+3] + A([0, .004, .004, .004, 0]), L.RY[i-2:i+3] + A([0, .004, .004, .004, 0]), 2.3, 0).mesh(32, (False, False)); s.add('Faixas_Manga', [(both(st), rf, w_arm)])
    S = BELT; bk = m('preto'); pc = [panel(S, u, .770, .085, .105, .040, .014, .005, (5, 5), .004) for u in (-.255, .255)] + [panel(S, u, .800, .092, .045, .048, .010, .004, (5, 3), .003) for u in (-.255, .255)] + [panel(S, u, .775, .060, .085, .034, .012, .004, (4, 4), .004) for u in (-.42, .42)]
    s.add('Cinto_Pochetes', [(join(pc), bk, w_bone('quadril'))], 'Acessorios'); wear(s, 'Radio', radio(), grip(-1, .050, .352, 1.15), w_bone('item.R'), head=False)
    return s


def ranger():
    s = Person(dict(nome='Ambientalista', pele='#dc9d72', cabelo='#2b1a12', largura=.95, altura=.99)); s.body(); s.face(.86, thick=1.3); short_hair(s, 6)
    gh = mat('chapeu_verde', '#5b6b33', .9, kind='tecido', tile=.10, bump=.3, vary=.02); H = hat(gh, mat('fita_clara', '#a58a4c', .8, kind='tecido', tile=.04, bump=.6), .340); H = [(n, g, m('branco') if n.startswith('Logo') else mt) for n, g, mt in H]; wear(s, 'Chapeu', H, T(0, -.004, 1.668) @ R(-3, 'X'))
    fr = [tube([(x + sd*.0585, -.2045 + .10*max(0, abs(x + sd*.0585) - .075)**1.2, 1.553 + z) for x, z in rrect(0, 0, .090, .068, .020, k=5)[:-1]], .0075, 9, True) for sd in (1, -1)]
    fr += [tube(catmull([(-.0145, -.205, 1.562), (0, -.2075, 1.567), (.0145, -.205, 1.562)], 4), .0048, 8)] + [tube(catmull([(sd*.103, -.199, 1.566), (sd*.165, -.186, 1.568), (sd*.184, -.130, 1.568), (sd*.184, -.02, 1.566)], 6), 0.0065, 8) for sd in (1, -1)]
    s.add('Oculos', [(join(fr), mat('armacao', '#141216', .25, coat=.6), CAB)], 'Acessorios', 60, True)
    c = '#47603a'; s.shirt(c); uniform(s, c, '#b8913c', name='ITAITU'); s.pants('#6b7045', False, ('#5b3a22', '#d1a637'), knee='#5d6b34'); s.boots('#4f4128', '#2f2a20', '#463a25', '#7d6c40'); s.bag('#2a2a2c', TORSO); s.tag('#20221f', 'AMBIENTAL', .012)
    k = 1.12; wear(s, 'Tablet', tablet(), T(.338, -.115, .625) @ R(90, 'X') @ R(90, 'Z') @ np.diag([k, k, k, 1.]) @ T(0, 0, -.1425), w_bone('item.L'), head=False); s.add('Pulseira', [(mir(wristband(.0055)), mat('pulseira_verde', '#3f7d3a', .6), w_side('antebraco'))], 'Acessorios'); return s


TU = dict(thumb=(-42, -10, -6)); HOLD = (62, 72, 48)
POSES = {
    'Guia': {**RELAX, 'braco.R': (35, -10, 20), 'antebraco.R': (95, 0, 0), 'mao.R': (0, 0, 0), **fist('.R', **TU), 'braco.L': (20, 0, 10), 'antebraco.L': (66, 0, 0), **fist('.L', HOLD, (25, 30, 20)), 'cabeca': (0, -8, 3), 'peito': (0, -4, 0), 'coxa.L': (4, 0, 4), 'coxa.R': (-3, 0, 3)},
    'Turista': {**RELAX, 'braco.R': (22, 38, 4), 'antebraco.R': (80, 0, 0), **fist('.R', (45, 55, 35), (10, 20, 15)), 'cabeca': (0, -8, 2), 'peito': (0, -3, 0)},
    'Aventureira': {**RELAX, 'braco.L': (-4, 0, 6), 'braco.R': (4, 0, 6), 'cabeca': (-3, 10, -3), 'peito': (0, 4, 0), 'coxa.L': (5, 0, 2)},
    'Brigadista': {**RELAX, 'braco.L': (22, -28, 36), 'antebraco.L': (84, 0, 0), **fist('.L', **TU), 'braco.R': (16, 25, 6), 'antebraco.R': (78, 0, 0), **fist('.R', HOLD, (25, 30, 20)), 'cabeca': (0, 8, 2)},
    'Ambientalista': {**RELAX, 'braco.L': (28, 45, 6), 'antebraco.L': (85, 0, 0), **fist('.L', (30, 40, 30), (5, 10, 8)), 'braco.R': (10, 0, 6), 'antebraco.R': (45, 0, 0), **fist('.R', (50, 60, 40)), 'cabeca': (2, 8, 0)}}
ELENCO = dict(Guia=guia_cajado, Turista=tourist, Aventureira=adventurer, Brigadista=firefighter, Ambientalista=ranger)


def prumo(arm, sd='.L'):
    """deixa o item da mao (cajado) na vertical"""
    bpy.context.view_layer.update(); pb = arm.pose.bones['item' + sd]; M = pb.matrix.copy(); z = M.to_3x3().col[1].normalized(); r = z.rotation_difference(Vector((0, 0, 1)) if z.z > 0 else Vector((0, 0, -1))).to_matrix().to_4x4(); t = Matrix.Translation(M.translation); pb.matrix = t @ r @ t.inverted() @ M; bpy.context.view_layer.update()


def posar(s):
    pose(s.arm, POSES[s.n])
    if s.n == 'Guia': prumo(s.arm)
