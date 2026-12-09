"""Monta um personagem: objetos separados, pesos, esqueleto e expressoes."""
from roupas import *


# ---------------- pesos (V em coordenadas do corpo-base)
def side(d, V):
    L = (V[:, 0] >= 0).astype(float); o = {}
    for k, w in d.items(): o[k + '.L'] = w * L; o[k + '.R'] = w * (1 - L)
    return o


def w_bone(b): return lambda V: {b: np.ones(len(V))}
def w_side(b): return lambda V: side({b: np.ones(len(V))}, V)
def w_torso(V):
    h = 1 - sm(.80, .93, V[:, 2]); c = sm(.97, 1.12, V[:, 2]); return {'quadril': h, 'coluna': np.clip(1 - h - c, 0, 1), 'peito': c}
def w_sleeve(V):
    a = sm(.205, .30, np.abs(V[:, 0])); o = side({'braco': a}, V); o['peito'] = 1 - a; return o
def w_arm(V):
    q = V * A([1, 1, 1]); q[:, 0] = np.abs(q[:, 0]); f = sm(-.035, .035, (q - ELB) @ unit(WRI - SHO)); h = sm(-.016, .012, WRI[2] + .004 - q[:, 2])
    return side({'braco': 1 - f, 'antebraco': f * (1 - h), 'mao': f * h}, V)
def w_leg(V):
    z = V[:, 2]; t = 1 - sm(.63, .77, z); s = 1 - sm(.395, .495, z); L = sm(-.02, .02, V[:, 0]); o = {'quadril': 1 - t}
    for n, k in (('.L', L), ('.R', 1 - L)): o['coxa' + n] = t * (1 - s) * k; o['canela' + n] = t * s * k
    return o
def w_boot(V):
    c = sm(.165, .24, V[:, 2]); t = sm(.115, .175, -V[:, 1]) * (1 - c); return side({'canela': c, 'pe': 1 - c - t, 'dedos_pe': t}, V)
def w_finger(P, n):
    P = A(P)
    def f(V):
        q = V.copy(); q[:, 0] = np.abs(q[:, 0]); d = unit(P[-1] - P[0]); s = (q - P[0]) @ d; j = [(p - P[0]) @ d for p in P]
        a, b, c = sm(-.014, .008, s), sm(j[1] - .009, j[1] + .009, s), sm(j[2] - .008, j[2] + .008, s)
        return side({'mao': 1 - a, n + '1': a * (1 - b), n + '2': b * (1 - c), n + '3': b * c}, V)
    return f


FACES = {'Basis': ('aberto', 'aberto', 'n', 'n', 'sorriso'), 'Feliz': ('feliz', 'feliz', 'feliz', 'feliz', 'sorriso'), 'Piscada': ('aberto', 'feliz', 'feliz', 'n', 'sorriso'),
         'Surpresa': ('grande', 'grande', 'grande', 'grande', 'surpresa'), 'Bravo': ('bravo', 'bravo', 'bravo', 'bravo', 'bravo'),
         'Piscar': ('fechado', 'fechado', 'n', 'n', 'sorriso'), 'BocaFechada': ('aberto', 'aberto', 'n', 'n', 'fechada')}


class Person:
    def __init__(s, c):
        s.c = c; s.n = c['nome']; s.k = c.get('largura', 1.); s.h = c.get('altura', 1.); s.col = 'Personagens/' + s.n; s.obs = []; s.arm = None; s.m = {}
        s.skin = mat(s.n + '_pele', c['pele'], .42, sss=.06, coat=.12); s.hair = mat('cabelo' + c['cabelo'], c['cabelo'], .58, kind='cabelo', tile=.09, bump=.55, vary=.10)

    def warp(s, V, full=False):
        V = np.array(V, float).reshape(-1, 3); f = s.c.get('fino', 1.); c = s.c.get('cintura', 1.)
        if not full and f != 1:
            a = np.abs(V[:, 0]); k = sm(.26, .33, a)*sm(.60, .66, V[:, 2]); z = np.clip((SHO[2] - V[:, 2])/(SHO[2] - WRI[2]), 0, 1); ax = SHO[0] + (WRI[0] - SHO[0])*z; ay = SHO[1] + (WRI[1] - SHO[1])*z; q = 1 + (f - 1)*k; V[:, 0] = np.sign(V[:, 0])*(ax + (a - ax)*q - .012*k); V[:, 1] = ay + (V[:, 1] - ay)*q
        if not full and c != 1: w = 1 + (c - 1)*np.exp(-((V[:, 2] - .90)/.13)**2)*(1 - sm(.24, .32, np.abs(V[:, 0]))); V[:, 0] *= w
        if not full and s.k != 1: f = s.k + (1 - s.k) * sm(1.32, 1.375, V[:, 2]); V[:, 0] *= f; V[:, 1] *= (1 + f) / 2
        return V * s.h

    def add(s, name, parts, sub='Roupas', sharp=42, head=False):
        """parts: (geometria, material, pesos)"""
        raw = np.concatenate([A(g[0]).reshape(-1, 3) for g, _, _ in parts]); W = {}; o = 0
        for g, _, w in parts:
            n = len(g[0])
            for b, v in w(A(g[0]).reshape(-1, 3).copy()).items(): W.setdefault(b, np.zeros(len(raw)))[o:o+n] = v
            o += n
        ob = make(f'{s.n}_{name}', [((list(map(tuple, s.warp(g[0], head))), g[1], g[2]), m) for g, m, _ in parts], f'{s.col}/{s.n} {sub}', sharp)
        for b, v in W.items():
            if v.max() < .004: continue
            vg = ob.vertex_groups.new(name=b)
            for q in np.unique(np.round(v, 3)):
                if q > .003: vg.add(np.nonzero(np.round(v, 3) == q)[0].tolist(), float(q), 'REPLACE')
        s.obs.append(ob); return ob

    # ---------------- rosto com expressoes
    def face(s, k=1., lashes=False, thick=1.45):
        blk = mat('olho', '#0b0808', .12, coat=.6); wht = mat('branco_brilho', '#ffffff', .3, emit=.35); tee = mat('dentes', '#f6f2ea', .25, coat=.3)
        din = mat('boca_dentro', '#2a0d0c', .6); tng = mat('lingua', '#c9403f', .4); bh = mat('barba' + s.c['cabelo'], s.c.get('corbarba', '#15100e'), .62, kind='cabelo', tile=.05, bump=.5)
        def geo(e):
            r, l, br, bl, m = FACES[e]; k2 = k if m in ('sorriso', 'fechada') else 1
            p = [(eye(-1, r, s.c.get('olho', 1.12)), blk), (eye(1, l, s.c.get('olho', 1.12)), blk), (glint(-1, r), wht), (glint(1, l), wht), (brow(-1, br, thick), s.hair if thick < 1.2 else bh), (brow(1, bl, thick), s.hair if thick < 1.2 else bh),
                 (mouth(m, 'boca', k2), din), (mouth(m, 'dentes', k2), tee), (mouth(m, 'lingua', k2), tng), (gap_line(m), din)]
            if lashes:
                for sd, st in ((-1, r), (1, l)):
                    for q, (x, z) in enumerate(((.018, .020), (.021, .011))): a = (.0045, .0065) if st != 'fechado' else (.003, .005); p.append((band(HEAD, sd*(EX + x), EZ + z - (.022 if st == 'fechado' else 0), .0075, lambda t: -.0016*rt(t), lambda t: .0016*rt(t), a, 7, 4, sd*(.55 - .3*q)), blk))
            return p
        w = w_bone('cabeca'); ob = s.add('Rosto', [(g, m, w) for g, m in geo('Basis')], 'Cabeca', 60, True); obs = [(ob, geo)]
        if s.c.get('barba'): obs.append((s.add('Barba', [(beard(), bh, w)], 'Cabeca', 70, True), lambda e: [(beard(FACES[e][4]), bh)]))
        for o, f in obs:
            o.shape_key_add(name='Basis')
            for e in list(FACES)[1:]:
                kb = o.shape_key_add(name=e, from_mix=False); kb.value = 0; kb.data.foreach_set('co', s.warp(np.concatenate([A(g[0]) for g, _ in f(e)]), True).ravel())
        if len(obs) > 1:
            for e in list(FACES)[1:]:
                d = obs[1][0].data.shape_keys.key_blocks[e].driver_add('value').driver; d.type = 'SUM'; v = d.variables.new(); v.targets[0].id_type = 'KEY'
                v.targets[0].id = ob.data.shape_keys; v.targets[0].data_path = f'key_blocks["{e}"].value'
        s.rosto = ob

    def body(s):
        c = s.c; w = w_bone('cabeca')
        s.add('Cabeca', [(head_skin(), s.skin, lambda V: (lambda n: {'cabeca': n, 'pescoco': 1 - n})(sm(1.325, 1.352, V[:, 2])))], 'Cabeca', 60, True)
        gl = c.get('luva'); hm = mat('luva' + gl, gl, .55, kind='couro', tile=.05, bump=.5) if gl else s.skin; palm, web, fs, th = hand()
        s.add('Maos', [(both(palm), hm, w_arm), (both(web), hm, w_side('mao'))] + [(both(f), hm, w_finger(finger_pts(i), FN[i])) for i, f in enumerate(fs)] + [(both(th), hm, w_finger(THUMB, 'polegar'))], 'Corpo', 60)
        if gl: s.add('Luvas_Punho', [(both(ringcol(Surf([(.405, -.005, z) for z in (.78, .82, .88)], X, Y, .064, .068, 2.2), [(.790, -.004), (.790, .008), (.796, .012), (.838, .015), (.845, .012), (.845, -.006)], 2.2, 28)), hm, w_side('antebraco'))], 'Roupas')
        s.add('Bracos', [(both(ARM.mesh(28, (False, False))), s.skin, w_arm)], 'Corpo', 60)

    # ---------------- camisa, colete, calca, botas
    def shirt(s, color, style='polo', sleeve=None, barra=None, longa=False, pockets=False, extra=None, rough=.85):
        f = lambda n, h: mat(f'tecido{h}', h, rough, kind='tecido', tile=.10, bump=.35, vary=.035)
        m = f('c', color); ms = f('s', sleeve or color); mb = f('b', barra or sleeve or color); sh = SLEEVE
        P = [(TORSO.mesh(56, (True, True)), m, w_torso), (both(SLEEVE.mesh(36, (True, True))), ms, w_sleeve)]
        if longa: P += [(both(LONG.mesh(36, (False, True))), ms, w_arm), (both(cuff(LONG, .84)), mb, w_side('antebraco'))]
        else: P.append((both(cuff(SLEEVE)), mb, w_sleeve))
        if style == 'polo':
            pl, bt = placket(); P += [(collar(), m, w_bone('peito')), (pl, m, w_torso)]; s.add('Camisa', P, 'Roupas', 50)
            s.add('Camisa_Botoes', [(bt, mat('botao', '#d9d2bf', .35, coat=.3), w_torso)]); s.add('Pescoco_V', [(neckskin(), s.skin, w_bone('peito'))], 'Corpo')
        else: P.append((crew(), mb, w_bone('peito'))); s.add('Camisa', P, 'Roupas', 50)

    def jacket(s, color, badge_logo=True, name='Colete'):
        m = mat('colete' + color, color, .88, kind='tecido', tile=.10, bump=.22, vary=.015); st = mat('costura_clara', '#a98558' if color < '#f' else '#b8ab98', .9); bt = mat('botao_metal', '#b79a63', .35, .7)
        g, tr, sw = vest(); s.add(name, [(g, m, w_torso), (tr, m, w_torso)]); pk = [pocket(VEST, -.143, 1.112, .100, .138), pocket(VEST, -.176, .888, .138, .158, .024), pocket(VEST, .176, .888, .138, .158, .024)]
        s.add(name + '_Bolsos', [(join([p[0] for p in pk]), m, w_torso)]); s.add(name + '_Costuras', [(join([sw] + [p[1] for p in pk]), st, w_torso)]); s.add(name + '_Botoes', [(join([p[2] for p in pk]), bt, w_torso)])
        if badge_logo:
            lg = mat('logo_verde', '#2f6b1c', .7); lt = mat('logo_verde_claro', '#4d9a2a', .7); a, b = logo()
            s.add(name + '_Logo', [(decal(VEST, a, .145, 1.118, .094, .0075, .012), lg, w_torso), (decal(VEST, b, .145, 1.118, .094, .0075, .012), lt, w_torso), (text(VEST, 'ITAITU', .145, 1.084, .025, .0075, .86), lg, w_torso)])

    def pants(s, color, short=False, belt_=('#3a2419', '#9a9a98'), barra=None, knee=None, refl=False, cargo=True):
        m = mat('calca' + color, color, .88, kind='tecido', tile=.10, bump=.5, vary=.05); dk = mat('costura' + color, '#%02x%02x%02x' % tuple(int(v*190) for v in hexrgb(color)), .9); S = SHORT if short else LEG
        ob = s.add('Short' if short else 'Calca', [(legs(short), m, w_leg)], 'Roupas', 60);
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(ob.data); bm.free()
        q = float(np.interp(.5, S.C[:, 2], S.L)) / 4; z0, z1 = (.42, .62) if short else (.275, .63)
        sm_ = [strip(S, [(q, z) for z in np.linspace(z0, z1, 24)], .007, .003)]; st = [stitches(S, [(q + d, z) for z in np.linspace(z0, z1, 24)], .0012) for d in (.010,)]; bt = []
        if cargo: g, t, b = pocket(S, q - .004, .545 if not short else .525, .128, .165 if not short else .145, .022); sm_.append(g); st.append(t); bt.append(b)
        if knee:
            mk = mat('joelho' + knee, knee, .9, kind='tecido', tile=.10, bump=.5); s.add('Joelheiras', [(both(panel(LEG, -.004, .455, .135, .125, .009, .025, .005, (6, 6), .010)), mk, w_leg)]); st.append(stitches(LEG, rrect(-.004, .455, .135, .125, .025, .010), .0115))
        else:
            if not short: st += [stitches(LEG, [(u, .515 - .5*u*u) for u in np.linspace(-.10, .10, 14)], .003), stitches(LEG, [(u, .405 + .4*u*u) for u in np.linspace(-.10, .10, 14)], .003)]
        s.add('Calca_Bolsos', [(both(join(sm_)), m, w_leg), (loops(), m, w_bone('quadril'))]); s.add('Calca_Costuras', [(both(join(st)), dk, w_leg)])
        if bt: s.add('Calca_Botoes', [(both(join(bt)), mat('botao_escuro', '#3b3322', .5), w_leg)])
        fly = strip(BELT, [(0, z) for z in np.linspace(.752, .768, 3)], .01, .001)
        if barra:
            B = [(.246, .004), (.244, .014), (.250, .018), (.300, .018), (.306, .014), (.306, 0)] if not short else [(.397, .002), (.395, .010), (.400, .013), (.428, .013), (.433, .010), (.433, 0)]
            s.add('Calca_Barra', [(both(ringcol(S, B, 2.6, 40)), mat('barra' + barra, barra, .9, kind='tecido', tile=.10, bump=.5), w_leg)])
        if refl:
            r = mat('refletivo', '#e9ecef', .25, .35); P = []
            for z in (.520 if not short else .5, .345): P.append(both(ringcol(LEG, [(z - .017, .0005), (z - .016, .0075), (z + .016, .0075), (z + .017, .0005)], 2.7, 48)))
            s.add('Faixas_Refletivas', [(g, r, w_leg) for g in P])
        s.add('Cinto', [(belt(), mat('cinto' + belt_[0], belt_[0], .5, kind='couro', tile=.06, bump=.5), w_bone('quadril'))]); s.add('Cinto_Fivela', [(buckle(), mat('metal' + belt_[1], belt_[1], .28, .9), w_bone('quadril'))])
        if short:
            lg = sweep([(.135, 0, .58), (.150, -.004, .46), (.166, 0, .36), (.182, .004, .25), (.186, .006, .20)], [(0, .098, .105), (.35, .100, .106), (.5, .094, .100), (.75, .092, .098), (1, .084, .09)], hint=Y, n=2.3, m=22).mesh(30, (False, False))
            s.add('Pernas', [(both(lg), s.skin, w_leg)], 'Corpo', 60)

    def boots(s, color, sole='#33282a', gola=None, lace='#c9a24b', low=False, sock=None):
        b = boot(); lt = lambda h: mat('couro' + h, h, .48, kind='couro', tile=.07, bump=.55, vary=.06)
        s.add('Botas', [(b['couro'], lt(color), w_boot)], 'Botas', 50); s.add('Botas_Sola', [(b['sola'], mat('sola' + sole, sole, .85, kind='plastico', tile=.05, bump=.4), w_boot)], 'Botas', 35)
        s.add('Botas_Gola', [(b['gola'], lt(gola or color), w_boot)], 'Botas', 50); s.add('Botas_Costuras', [(b['costura'], mat('costura_bota' + lace, lace, .8), w_boot)], 'Botas')
        s.add('Botas_Cadarcos', [(b['cadarco'], mat('cadarco' + lace, lace, .8), w_boot), (b['ilhos'], mat('ilhos', '#b08d4a', .3, .9), w_boot)], 'Botas', 60)
        if sock: s.add('Meias', [(both(ringcol(Surf([(.188, .006, z) for z in (.22, .30, .36)], X, Y, [.106, .110, .112], [.112, .116, .118], 2.3, vref=.3), [(.235, .0), (.24, .006), (.315, .007), (.322, .011), (.340, .011), (.345, .006), (.345, -.01)], 2.3, 36)), mat('meia' + sock, sock, .95, kind='tecido', tile=.05, bump=.7), w_boot)], 'Botas')

    def bag(s, color, S, logo_='#f2f2f0', fitas=None, peito=True):
        b = backpack(); f = lambda h, n: mat(n + h, h, .72, kind='tecido', tile=.07, bump=.5, vary=.07); m = f(color, 'mochila'); t = f(fitas or color, 'fita'); w = w_bone('mochila')
        s.add('Mochila', [(b['corpo'], m, w)], 'Mochila', 50); s.add('Mochila_Fitas', [(b['fitas'], t, w)], 'Mochila', 50); s.add('Mochila_Costuras', [(b['costura'], mat('costura_mochila', '#6b5650', .9), w)], 'Mochila')
        s.add('Mochila_Fivelas', [(b['metal'], mat('fivela', '#6a5b4c', .35, .7), w)], 'Mochila', 60)
        if logo_: s.add('Mochila_Logo', [(b['logo'], mat('logo_branco', logo_, .6), w)], 'Mochila')
        bv = s.bvh(); g, mt = straps(bv, S); s.add('Mochila_Alcas', [(g, t, w_torso)], 'Mochila', 50); s.add('Mochila_Alcas_Fivelas', [(mt, mat('fivela', '#6a5b4c', .35, .7), w_torso)], 'Mochila', 60)

    def bvh(s):
        """superficie do tronco sem deformacao, para apoiar alcas e cordao"""
        G = [TORSO.mesh(56), both(SLEEVE.mesh(36)), collar()]
        if s.c.get('colete'): G.append(vest()[0])
        V, F, _ = join(G); return BVHTree.FromPolygons([tuple(map(float, v)) for v in V], F)

    def tag(s, cord='#8fae2e', txt='GUIA', ht=.017):
        b = badge(); w = w_bone('cracha'); blk = mat('plastico_preto', '#17161a', .4, kind='plastico', tile=.05, bump=.3)
        if txt != 'GUIA': b['texto'] = text(Plane((BADGE[0], BADGE[1] - .004, BADGE[2] - .083), X, Z), txt, 0, -.050, ht, .0012, .85)
        s.add('Cracha', [(b['cartao'], mat('cartao', '#f1f2f6', .3, coat=.4), w), (b['borda'], mat('cartao_borda', '#c3c8d8', .3), w), (b['escuro'], mat('logo_escuro', '#12402c', .5), w), (b['verde'], mat('logo_petroleo', '#1f7d6a', .5), w), (b['texto'], mat('tinta_preta', '#101214', .5), w), (b['clipe'], blk, w)], 'Acessorios')
        s.add('Cracha_Cordao', [(lanyard(s.bvh()), mat('cordao' + cord, cord, .8), w_torso)], 'Acessorios')

    def watch(s):
        b = watch(); w = w_bone('antebraco.L'); s.add('Relogio', [(b['preto'], mat('plastico_preto', '#17161a', .4, kind='plastico', tile=.05, bump=.3), w), (b['mostrador'], mat('mostrador', '#1c2a1e', .2, coat=.8), w), (b['marcas'], mat('marcas_relogio', '#b9e04a', .4, emit=.6), w), (b['ponteiro'], mat('ponteiro', '#e8632c', .4, emit=.5), w)], 'Acessorios')

    # ---------------- esqueleto
    def rig(s, at=(0, 0, 0)):
        ad = bpy.data.armatures.new(s.n + '_Esqueleto'); ob = bpy.data.objects.new(s.n + '_Rig', ad); coll(f'{s.col}/{s.n} Rig').objects.link(ob); s.arm = ob
        bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT'); eb = ad.edit_bones
        def b(n, h, t, par=None, z=-Y, con=False, deform=True, head=False):
            e = eb.new(n); e.head, e.tail = Vector(s.warp([h], head)[0]), Vector(s.warp([t], head)[0]); e.align_roll(Vector(z)); e.use_deform = deform
            if par: e.parent = eb[par]; e.use_connect = con
        b('raiz', (0, 0, 0), (0, .25, 0), z=Z, deform=False)
        b('quadril', (0, 0, .74), (0, 0, .86), 'raiz'); b('coluna', (0, 0, .86), (0, 0, 1.04), 'quadril', con=True); b('peito', (0, 0, 1.04), (0, .004, 1.30), 'coluna', con=True)
        b('pescoco', (0, .004, 1.30), (0, 0, 1.365), 'peito', con=True); b('cabeca', (0, 0, 1.365), (0, 0, 1.75), 'pescoco', con=True, head=True)
        b('mochila', (0, .16, 1.28), (0, .16, .95), 'peito'); b('cracha', tuple(BADGE + A([0, 0, .035])), tuple(BADGE - A([0, 0, .12])), 'peito')
        for sd, q in (('.L', 1), ('.R', -1)):
            M = A([q, 1, 1]); f = lambda p: tuple(A(p) * M); inn = A([-q, 0, 0])
            b('ombro' + sd, f((.06, 0, 1.27)), f(SHO), 'peito'); b('braco' + sd, f(SHO), f(ELB), 'ombro' + sd); b('antebraco' + sd, f(ELB), f(WRI), 'braco' + sd, con=True); b('mao' + sd, f(WRI), f((.404, -.004, .70)), 'antebraco' + sd, inn, con=True)
            for i in range(4):
                P = finger_pts(i)
                for k in range(3): b(f'{FN[i]}{k+1}{sd}', f(P[k]), f(P[k+1]), f'{FN[i]}{k}{sd}' if k else 'mao' + sd, inn, con=k > 0)
            for k in range(3): b(f'polegar{k+1}{sd}', f(THUMB[k]), f(THUMB[k+1]), f'polegar{k}{sd}' if k else 'mao' + sd, unit(inn + A([0, .7, 0])), con=k > 0)
            b('item' + sd, f((.352, -.004, .672)), f((.352, -.13, .672)), 'mao' + sd, Z)
            b('coxa' + sd, f(HIP), f(KNE), 'quadril'); b('canela' + sd, f(KNE), f(ANK), 'coxa' + sd, con=True); b('pe' + sd, f(ANK), f((.205, -.14, .045)), 'canela' + sd, Z, con=True); b('dedos_pe' + sd, f((.205, -.14, .045)), f((.215, -.27, .04)), 'pe' + sd, Z, con=True)
            b('ik_pe' + sd, f(ANK), f(ANK + A([0, -.2, 0])), 'raiz', Z, deform=False); b('ik_joelho' + sd, f(KNE + A([0, -.5, 0])), f(KNE + A([0, -.6, 0])), 'raiz', Z, deform=False)
        bpy.ops.object.mode_set(mode='OBJECT'); ob['IK_pernas'] = 0.; ob.id_properties_ui('IK_pernas').update(min=0., max=1., description='0 = FK (animacoes do jogo), 1 = IK nos pes')
        for p in ob.pose.bones: p.rotation_mode = 'XYZ'
        for sd in ('.L', '.R'):
            k = ob.pose.bones['canela' + sd].constraints.new('IK'); k.target = ob; k.subtarget = 'ik_pe' + sd; k.pole_target = ob; k.pole_subtarget = 'ik_joelho' + sd; k.chain_count = 2; k.pole_angle = math.radians(-90)
            d = k.driver_add('influence').driver; d.type = 'SUM'; v = d.variables.new(); v.targets[0].id = ob; v.targets[0].data_path = '["IK_pernas"]'
        for nm, test, pal in (('Tronco', lambda n: n in ('raiz', 'quadril', 'coluna', 'peito', 'pescoco', 'cabeca'), 'THEME09'), ('Bracos', lambda n: n[:-2] in ('ombro', 'braco', 'antebraco', 'mao'), 'THEME03'),
                              ('Pernas', lambda n: n[:-2] in ('coxa', 'canela', 'pe', 'dedos_pe'), 'THEME04'), ('Controles IK', lambda n: n.startswith('ik_'), 'THEME01'), ('Dedos', lambda n: n[:-3] in FN + ['polegar'], 'THEME06'), ('Itens', lambda n: n[:4] == 'item' or n in ('mochila', 'cracha'), 'THEME07')):
            bc = ad.collections.new(nm)
            for x in ad.bones:
                if test(x.name): bc.assign(x); x.color.palette = pal
        ob.show_in_front = True; ad.display_type = 'STICK'
        for o in s.obs: o.parent = ob; m = o.modifiers.new('Esqueleto', 'ARMATURE'); m.object = ob
        ob.location = at; return ob


def pose(arm, P):
    """P: osso -> (x, y, z) graus; nome sem .L/.R vale para os dois lados"""
    for pb in arm.pose.bones: pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
    for n, r in P.items():
        for k in ([n] if n in arm.pose.bones else [n + '.L', n + '.R']):
            q = (r[0], -r[1], -r[2]) if k.endswith('.R') else r; arm.pose.bones[k].rotation_euler = [math.radians(v) for v in q]


def fist(sd, a=(78, 92, 62), thumb=(20, 35, 30)):
    o = {f'{f}{k+1}{sd}': (a[k], 0, 0) for f in FN for k in range(3)}; o.update({f'polegar{k+1}{sd}': (thumb[k], 0, 0) for k in range(3)}); return o


RELAX = {**fist('', (26, 38, 26), (8, 14, 12))}


def guia():
    c = dict(nome='Guia', pele='#b9683a', cabelo='#1c1412', barba=True, colete=True); s = Person(c); s.body(); s.face()
    s.add('Cabelo', [(cap(), s.hair, w_bone('cabeca')), (curls(), s.hair, w_bone('cabeca'))], 'Cabeca', 70, True)
    s.shirt('#546733'); s.jacket('#d3b88f'); s.pants('#69603c'); s.boots('#744a30', '#3a2d2b', '#4a2b1d', '#a8915a'); s.bag('#3b2d2c', VEST); s.tag(); s.watch()
    return s
