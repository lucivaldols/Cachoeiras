"""Animais, mobs e riscos ambientais. Frente = -Y, pes em z = 0."""
from itens import *


# ---------------- volumes organicos
def E(c, r, rx=0, ry=0, rz=0, N=20, M=13): return xf(ball((1, 1, 1), N, M), T(*c) @ R(rz, 'Z') @ R(ry, 'Y') @ R(rx, 'X') @ np.diag([*r, 1.]))
def S2(f): return [f(1), f(-1)]
def C(P, r, sub=6, flat=None, hint=None, N=16):
    """membro: caminho suave com raios; flat = (kx, ky)"""
    P = catmull(P, sub) if len(P) > 2 else np.linspace(P[0], P[1], sub + 1); t = cum(P); q = pchip(np.linspace(0, 1, len(r)), A(r, float), t); kx, ky = flat or (1, 1); d = unit(P[-1] - P[0]); h = hint if hint is not None else (X if abs(d[0]) < .9 else Z)
    da, db = unit(P[0] - P[1]), unit(P[-1] - P[-2]); w = np.radians([80, 58, 30]); a = [P[0] + da*q[0]*.9*math.sin(i) for i in w]; b = [P[-1] + db*q[-1]*.9*math.sin(i) for i in w[::-1]]; ca, cb = q[0]*np.cos(w), q[-1]*np.cos(w[::-1]); P = np.concatenate([a, P, b]); q = np.concatenate([ca, q, cb])
    return sweep(P, list(zip(cum(P), q*ky, q*kx)), hint=h, n=2).mesh(N)


def ear(c, w, h, tilt=0, lean=0, yaw=0, t=.35, sd=1):
    z = np.linspace(0, 1, 8); P = np.stack([0*z, -.10*h*np.sin(z*np.pi*.9), z*h], 1); r = w*np.array([.80, .98, 1, .92, .76, .55, .32, .10])/2
    g = sweep(P, list(zip(z, r, r*t)), hint=Y, n=2).mesh(16); return xf(g, T(*c) @ R(yaw, 'Z') @ R(tilt, 'Y') @ R(lean, 'X'))


def remesh(parts, vox, smooth=4, dec=None):
    V, F, _ = join(parts); me = bpy.data.meshes.new('tmp'); me.from_pydata([tuple(map(float, v)) for v in V], [], F); o = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; s = o.modifiers.new('s', 'SMOOTH'); s.iterations = smooth; s.factor = .5
    if dec: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = dec
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = A([tuple(v.co) for v in e.vertices]); N_ = A([tuple(v.normal) for v in e.vertices]); F = [tuple(p.vertices) for p in e.polygons]; bpy.data.objects.remove(o); return P, N_, F


def vmat(name, rough=.6, emit=0., alpha=1., coat=0.):
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, '#ffffff', rough, coat=coat, alpha=alpha); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Cor'; nt.links.new(c.outputs[0], b.inputs['Base Color'])
    if emit: nt.links.new(c.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m


class Proj(Surf):
    """projeta desenhos 2D (u, v) numa malha, olhando de 'o' na direcao 'd'"""
    def __init__(s, bvh, o, d=Y, up=Z, far=2.): s.b = bvh; s.d = unit(d); s.x = unit(np.cross(s.d, up)); s.y = np.cross(s.x, s.d); s.o = A(o, float) - s.d*far
    def at(s, u, v, e=0):
        for k in (1, .97, .9, .8):
            h, n, *_ = s.b.ray_cast(Vector(s.o + s.x*u*k + s.y*v*k), Vector(s.d))
            if h: return A(h), unit(A(n)*.5 - s.d*.5)
        return s.o + s.x*u + s.y*v + s.d*2, -s.d
    def pos(s, u, v): return s.at(u, v)[0]


def lay(P, base, *L):
    """camadas de cor: (mascara 0..1, '#hex')"""
    c = np.repeat(hexrgb(base)[None], len(P), 0)
    for k, h in L: k = np.clip(k, 0, 1)[:, None]; c = c*(1 - k) + hexrgb(h)*k
    return c


def spots(P, n, r, seed, sel, soft=.25):
    g = np.random.default_rng(seed); c = P[sel]; c = c[g.choice(len(c), min(n, len(c)), False)]; k = np.zeros(len(P))
    for q in c: k = np.maximum(k, 1 - sm(1 - soft, 1 + soft, np.linalg.norm(P - q, axis=1)/(r*g.uniform(.7, 1.25))))
    return k


def noise(P, f=20, s=0): return (np.sin(P[:, 0]*f + s) + np.sin(P[:, 1]*f*1.13 + 2*s + 1.7) + np.sin(P[:, 2]*f*.91 + 3*s + P[:, 0]*f*.6))/3


class Bicho:
    def __init__(s, name, where): s.n = name; s.w = f'{where}/{name}'; s.obs = []; s.rigid = {}; s.bones = []; s.arm = None
    def skin(s, parts, vox, color, name='Corpo', rough=.6, smooth=4, m=None, disp=None, sharp=80):
        P, N_, F = remesh(parts, vox, smooth)
        if disp: P = disp(P, N_)
        ob = make(f'{s.n}_{name}', ((P, F, boxuv(P, F)), m or vmat(f'pelagem_{int(rough*100)}', rough)), s.w, sharp); s.paint(ob, color(P, N_)); s.obs.append(ob); s.bvh = BVHTree.FromPolygons([tuple(p) for p in P], F); s.P = P; return ob
    def paint(s, ob, c):
        a = ob.data.color_attributes.new('Cor', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([lin(np.clip(c, 0, 1)), np.ones((len(c), 1))], 1).astype(np.float32).ravel())
    def add(s, name, parts, bone=None, sharp=50):
        if not isinstance(parts, list): parts = [parts]
        ob = make(f'{s.n}_{name}', parts, s.w, sharp); s.obs.append(ob)
        if bone: s.rigid[ob.name] = bone
        return ob
    def painted(s, name, g, color, bone=None, rough=.6, m=None, sharp=50): ob = s.add(name, (g, m or vmat(f'pelagem_{int(rough*100)}', rough)), bone, sharp); s.paint(ob, color(A(g[0]))); return ob

    def eyes(s, o, d, r, bone='cabeca', h=1.2, iris='#2a1710', white=True, look=(0, 0), brow=None, browc='#2a1710', angry=False):
        """olho redondo com brilho dos dois lados; o = ponto na cabeca, d = direcao do olhar (lado +X)"""
        wh, bk, gl, br = [], [], [], []
        for sd in (1, -1):
            dd = unit(A(d)*A([sd, 1, 1])); oo = A(o)*A([sd, 1, 1]); hit, *_ = s.bvh.ray_cast(Vector(oo + dd*1.), Vector(-dd)); p = A(hit) if hit else oo; M = frame(p - dd*r*.12, dd) @ np.diag([1., h, 1, 1])
            if white: wh.append(xf(E((0, 0, 0), (r, r, r*.42)), M)); bk.append(xf(E((look[0]*r*sd, look[1]*r, r*.15), (r*.74, r*.74, r*.36)), M))
            else: bk.append(xf(E((0, 0, 0), (r, r, r*.55)), M))
            gl.append(xf(E((r*.22, r*.30, r*(.48 if white else .50)), (r*.20, r*.20, r*.08), N=10, M=6), M)); gl.append(xf(E((-r*.24, -r*.28, r*(.47 if white else .48)), (r*.09, r*.09, r*.05), N=8, M=5), M))
            if brow or angry:
                a = (-24 if angry else 8)*sd; B = M @ T(0, r*(1.02 if angry else 1.42), 0); q = B[:3, 3]; h2, n2, *_ = s.bvh.ray_cast(Vector(q + dd*.5), Vector(-dd)); nn = unit(A(n2)*.6 + dd*.4) if h2 else dd; q = (A(h2) if h2 else q) + dd*(r*.30 if angry else 0); br.append(xf(xf(box((r*2.0, r*(.55 if angry else .36), r*.42), r*.16, 2), R(-a, 'Z')), M @ T(0, r*1.02, r*.32) if angry else frame(q, nn)))
        if wh: s.add('Olhos_Branco', (join(wh), mat('olho_branco', '#f7f5ef', .2, coat=.5)), bone, 80)
        s.add('Olhos', (join(bk), mat('iris' + iris, iris, .1, coat=.8)), bone, 80); s.add('Olhos_Brilho', (join(gl), mat('branco_brilho', '#ffffff', .3, emit=.35)), bone, 80)
        if br: s.add('Sobrancelhas', (join(br), mat('sobr' + browc, browc, .7)), bone, 60)

    def ball(s, name, c, r, col, bone='cabeca', rough=.25): return s.add(name, (E(c, r), mat(name + col, col, rough, coat=.4)), bone, 80)

    def line(s, name, pts, r, col, bone='cabeca', o=None, off=0.):
        """risco (boca) colado na superficie: pts = direcoes a partir de o"""
        Q = []
        for d in catmull(pts, 5): d = unit(d); h, *_ = s.bvh.ray_cast(Vector(A(o) + d*1.), Vector(-d)); Q.append(A(h) + d*off if h else A(o))
        return s.add(name, (tube(Q, r, 6), mat('risco' + col, col, .6)), bone, 80)

    # ---------------- esqueleto simples
    def rig(s, bones, at=(0, 0, 0), k=5.):
        """bones: nome -> (inicio, fim, pai)"""
        ad = bpy.data.armatures.new(s.n + '_Esqueleto'); ob = bpy.data.objects.new(s.n + '_Rig', ad); coll(s.w).objects.link(ob); s.arm = ob; bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT')
        for n, (a, b, p) in bones.items():
            e = ad.edit_bones.new(n); e.head, e.tail = Vector(A(a, float)), Vector(A(b, float)); d = unit(A(b, float) - A(a, float)); e.align_roll(Vector(Z if abs(d[2]) < .7 else -Y))
            if p: e.parent = ad.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT'); ob.show_in_front = True; ad.display_type = 'STICK'; names = list(bones)
        for p in ob.pose.bones: p.rotation_mode = 'XYZ'
        for o in s.obs:
            V = A([tuple(v.co) for v in o.data.vertices])
            if o.name in s.rigid: o.vertex_groups.new(name=s.rigid[o.name]).add(list(range(len(V))), 1., 'REPLACE')
            else:
                D = []
                for n in names: a, b = A(bones[n][0], float), A(bones[n][1], float); e = b - a; t = np.clip(((V - a) @ e)/(e @ e), 0, 1); D.append(np.linalg.norm(V - a - t[:, None]*e, axis=1) + 1e-4)
                W = A(D)**-k; W[W < np.sort(W, 0)[-min(3, len(W))]] = 0; W /= W.sum(0)
                for i, n in enumerate(names):
                    g = o.vertex_groups.new(name=n); w = np.round(W[i], 2)
                    for q in np.unique(w):
                        if q > .015: g.add(np.nonzero(w == q)[0].tolist(), float(q), 'REPLACE')
            o.parent = ob; md = o.modifiers.new('Esqueleto', 'ARMATURE'); md.object = ob
        ob.location = at; return s


def quad_bones(b, leg, head, tail, neck=None):
    """b = (traseira, peito); leg = [(topo, joelho, pe) frente, tras]; lado +X"""
    o = {'corpo': (b[0], b[1], None), 'pescoco': (b[1], head[0], 'corpo'), 'cabeca': (head[0], head[1], 'pescoco')}
    for nm, L in zip(('f', 't'), leg):
        for sd, q in (('.L', 1), ('.R', -1)): P = [A(p)*A([q, 1, 1]) for p in L]; o[f'coxa_{nm}{sd}'] = (P[0], P[1], 'corpo'); o[f'pata_{nm}{sd}'] = (P[1], P[2], f'coxa_{nm}{sd}')
    for i in range(len(tail) - 1): o[f'cauda{i+1}'] = (tail[i], tail[i+1], f'cauda{i}' if i else 'corpo')
    return o


WC, WA, WB, WD, WR = 'Animais da Caatinga', 'Animais Aquaticos', 'Mobs Beneficos', 'Mobs de Desafio', 'Riscos Ambientais'


# ================ caatinga
def fox():
    s = Bicho('Raposa_do_Campo', WC); LF = [(.078, -.205, .40), (.082, -.195, .20), (.084, -.205, .05)]; LT = [(.080, .27, .37), (.092, .235, .22), (.094, .305, .13), (.092, .265, .04)]; HC = A([0, -.345, .655])
    p = [C([(0, .30, .375), (0, .10, .38), (0, -.12, .39), (0, -.23, .43)], [.098, .10, .118, .108]), C([(0, -.21, .43), (0, -.29, .56)], [.105, .085]), E(HC, (.135, .118, .112)), C([(0, -.42, .615), (0, -.555, .590)], [.060, .033]), C([(0, .37, .39), (0, .50, .30), (0, .67, .29), (0, .82, .40)], [.040, .088, .100, .018])]
    for q in (1, -1):
        M = A([q, 1, 1]); p += [C(A(LF)*M, [.060, .043, .037]), C(A(LT)*M, [.088, .060, .034, .035]), E(A([.084, -.232, .034])*M, (.044, .062, .034)), E(A([.092, .238, .034])*M, (.044, .062, .034)), E(A([.085, -.375, .615])*M, (.062, .052, .048), rz=-25*q), ear(A([.078, -.325, .735])*M, .105, .165, 16*q, 5, -15*q, .30)]
    def col(P, N_):
        x, y, z = P.T; ax = np.abs(x); hd = (y < -.27) & (z > .53); ea = sm(.755, .77, z)*(y < -.2)
        c = lay(P, '#dc6b24', (sm(.0, .5, N_[:, 2])*(y > -.2)*(z > .40)*(.35 + .3*noise(P, 60)), '#a34a17'), (sm(.1, .6, -N_[:, 2])*(z > .25)*(z < .42)*(y > -.3)*(y < .34), '#f6ead8'), (sm(.35, .6, -N_[:, 1])*(y < -.2)*(z < .56)*(z > .30)*(1 - sm(.06, .10, ax)), '#fbf3e6'),
                (hd*sm(.0, .03, (.632 - .25*np.maximum(ax - .06, 0)) - z), '#fbf3e6'), (sm(.70, .74, y)*1., '#fbf3e6'), ((1 - sm(.13, .16, z + .012*noise(P, 90)))*(y < .40), '#f8ead6'))
        c = lay(P, '#000000') * 0 + c; inn = ea*sm(.35, .6, -N_[:, 1])*(1 - sm(.85, .90, z)); return c*(1 - inn[:, None]) + hexrgb('#f3b9a0')*inn[:, None]
    s.skin(p, .0085, col); s.eyes((.055, -.36, .665), (.42, -1, .05), .027, h=1.25, iris='#3a1c0c', brow=True, browc='#7a3510'); s.ball('Focinho', (0, -.578, .603), (.024, .018, .019), '#18100f')
    s.line('Boca', [(.75, -1.1, -.42), (.45, -1.4, -.62), (.12, -1.6, -.52), (0, -1.6, -.42), (-.12, -1.6, -.52), (-.45, -1.4, -.62), (-.75, -1.1, -.42)], .0034, '#2a1510', o=(0, -.44, .62)); s.add('Lingua', (E((.0, -.540, .562), (.014, .016, .012), rx=25), mat('lingua', '#c9403f', .4)), 'cabeca', 80)
    return s.rig(quad_bones(((0, .34, .38), (0, -.20, .42)), [LF, [LT[0], LT[1], LT[3]]], (HC, HC + A([0, -.22, -.05])), [(0, .37, .39), (0, .52, .30), (0, .67, .29), (0, .82, .40)]))


def armadillo():
    s = Bicho('Tatu', WC); LF = [(.095, -.15, .17), (.105, -.16, .09), (.108, -.17, .025)]; LT = [(.10, .17, .17), (.11, .17, .09), (.112, .16, .025)]; HC = A([0, -.34, .235]); p = [C([(0, .24, .17), (0, 0, .19), (0, -.22, .19)], [.085, .13, .10]), C([(0, -.20, .20), HC], [.085, .075]), E(HC, (.082, .092, .074)), C([(0, -.40, .225), (0, -.53, .205)], [.052, .027]), C([(0, .28, .15), (0, .40, .10), (0, .54, .09), (0, .66, .14)], [.050, .034, .024, .008])]
    for q in (1, -1): M = A([q, 1, 1]); p += [C(A(LF)*M, [.052, .042, .036]), C(A(LT)*M, [.060, .046, .038]), E(A([.11, -.19, .022])*M, (.040, .050, .022)), E(A([.114, .14, .022])*M, (.040, .050, .022)), ear(A([.045, -.305, .285])*M, .062, .115, 20*q, 8, -20*q, .32)]
    def col(P, N_): x, y, z = P.T; i = (z > .305)*sm(.35, .6, -N_[:, 1]); return lay(P, '#bd8a55', (sm(.1, .7, -N_[:, 2])*(z > .07), '#d9b184'), (sm(.3, .34, y)*(np.sin(y*95) > .3), '#93653a'), (.25*sm(0, 1, noise(P, 50)), '#a37343'), (i, '#e3a98a'))
    s.skin(p, .0068, col); n, k = 64, 49; G, K = [], []
    for j in range(n):
        t = j/(n - 1); y = .285 - .50*t; prof = math.sin(math.pi*(.06 + .88*t))**.55; b = abs(math.sin(math.pi*9*t))**.35; rr = []; kk = []
        for i in range(k):
            a = math.radians(-108 + 216*i/(k - 1)); pl = abs(math.sin(math.pi*13*i/(k - 1)))**.3; g = (.35 + .65*b)*(.55 + .45*pl); o = .0075*g; rr.append((math.sin(a)*(.160*prof + o), y, .150 + math.cos(a)*(.195*prof + o))); kk.append(g)
        G.append(rr); K.append(kk)
    g = solid(A(G)[::-1], .012); K = A(K)[::-1].ravel(); kf = lambda P: np.concatenate([K, K, np.full(len(P) - 2*len(K), .75)])
    s.painted('Carapaca', g, lambda P: lay(P, '#34303c', (sm(.35, .75, kf(P)), '#77717f'), ((1 - sm(.085, .115, P[:, 2]))*sm(.4, .8, kf(P)), '#b08a5c')), 'corpo', .55, sharp=80)
    s.eyes((.04, -.36, .25), (.75, -1, .25), .017, iris='#24140c'); s.ball('Focinho', (0, -.555, .212), (.017, .013, .014), '#1a1211'); s.line('Boca', [(.5, -1, -.35), (.2, -1.3, -.5), (0, -1.4, -.45), (-.2, -1.3, -.5), (-.5, -1, -.35)], .0024, '#4a2a18', o=(0, -.42, .22))
    return s.rig(quad_bones(((0, .26, .18), (0, -.20, .19)), [LF, LT], (HC, HC + A([0, -.18, -.02])), [(0, .28, .15), (0, .46, .09), (0, .66, .14)]))


def bird(name, c):
    s = Bicho(name, WC); HC = A([0, -.125, .455]); p = [C([(0, .20, .235), (0, .10, .260), (0, -.02, .305), (0, -.10, .375), tuple(HC)], [.040, .082, .105, .088, .070]), E(HC, (.075, .080, .072)), E((0, -.06, .30), (.092, .095, .10), rx=25)]; p += S2(lambda q: C([(q*.042, .005, .235), (q*.046, .000, .165)], [.038, .014]))
    s.skin(p, .0055, c['cor']); N = []
    for q in (1, -1):
        for k in range(6):
            t = k/5; a = A([q*(.100 - .012*t), -.030 + .03*t, .345 - .055*t]); b = A([q*(.058 - .02*t), .265 - .085*t, .205 - .022*t]); m_ = (a + b)/2 + A([q*.026, 0, .010 - .01*t]); N.append((C([a, m_, b], [.024, .034, .008], flat=(.26, 1.0), hint=A([q, .1, .25])), k))
        N.append((E((q*.097, -.005, .338), (.020, .062, .046), rx=-28, rz=q*6), -1))
    G, K = [], []
    for g, k in N: G.append(g); K += [k]*len(g[0])
    K = A(K); s.painted('Asas', join(G), lambda P: c['asa'](P, K), 'corpo', .6, sharp=70); tl = [C([(q*.012*k, .18, .232 + .004*abs(k)), (q*.022*k, .30, .195), (q*.030*k, .43 - .012*abs(k), .155)], [.016, .022, .016], flat=(1.0, .22), hint=Z) for q, k in ((1, 0), (1, 1), (-1, 1), (1, 2), (-1, 2))]
    s.painted('Cauda', join(tl), c['cauda'], 'cauda', .6, sharp=70); lg = []
    for q in (1, -1):
        lg += [C([(q*.046, .002, .185), (q*.047, .018, .10), (q*.048, -.004, .014)], [.0085, .0068, .0075])] + [C([(q*.048, -.004, .013), (q*.048 + math.sin(a)*l*.55, -.004 - math.cos(a)*l*.55, .012), (q*.048 + math.sin(a)*l, -.004 - math.cos(a)*l, .004)], [.0075, .0062, .0035]) for a, l in ((0, .060), (.55, .052), (-.55, .052), (math.pi, .042))]
    s.add('Pernas', (join(lg), mat('perna' + c['perna'], c['perna'], .5, coat=.2)), None, 70); L = c.get('bico_l', .085); bk = mat('bico' + c['bico'], c['bico'], .3, coat=.4); y0 = -.192; s.add('Bico', [(C([(0, y0 + .012, .462), (0, y0 - L*.55, .459), (0, y0 - L, .444)], [.020, .0125, .002], flat=(.85, .85)), bk), (C([(0, y0 + .012, .446), (0, y0 - L*.5, .445), (0, y0 - L*.88, .441)], [.015, .009, .002], flat=(.85, .7)), bk)], 'cabeca', 80)
    s.eyes((.03, -.14, .468), (.85, -.75, .12), .0155, white=False, h=1.05, iris='#120c0a'); hp = (0, .17, .24); b = {'corpo': (hp, (0, -.07, .34), None), 'cabeca': ((0, -.09, .39), (0, -.22, .46), 'corpo'), 'cauda': (hp, (0, .43, .155), 'corpo')}
    for sd, q in (('.L', 1), ('.R', -1)): b['asa' + sd] = ((q*.095, -.04, .35), (q*.06, .25, .21), 'corpo'); b['perna' + sd] = ((q*.045, 0, .22), (q*.048, 0, .02), 'corpo')
    s.rigid.pop(f'{name}_Asas'); s.rig(b);
    for nm, f in ((f'{name}_Asas', 'asa'), (f'{name}_Pernas', 'perna')):
        o = bpy.data.objects[nm]; o.vertex_groups.clear(); V = A([v.co[0] for v in o.data.vertices])
        for sd, q in (('.L', V > 0), ('.R', V <= 0)): o.vertex_groups.new(name=f + sd).add(np.nonzero(q)[0].tolist(), 1., 'REPLACE')
    return s


def bemtevi():
    def cor(P, N_):
        x, y, z = P.T; h = z - .455; a = np.arctan2(np.abs(x), -(y + .115)); back = sm(-.02, .03, (y + .085) + (z - .36)*.75)
        return lay(P, '#f6b81c', (back*(z < .42), '#3a3230'), ((z > .392)*sm(.0, .012, z - (.425 - .05*sm(.2, 1.2, a))), '#26211f'), ((z > .40)*(1 - sm(.0085, .0125, np.abs(h - .030 - .004*np.cos(a*2)))), '#faf7ee'), ((z > .36)*(1 - sm(.0, .012, z - (.425 - .05*sm(.2, 1.2, a))))*(y < -.10), '#faf5e6'), ((z > .30)*(z < .40)*(y < -.05)*(1 - back)*sm(.36, .34, z)*0, '#ffffff'), ((z < .215), '#fbf0cf'))
    asa = lambda P, K: lay(P, '#4a3d35', (K >= 2, '#3a302b'), ((K % 2 == 1)*(K > 0)*1., '#54463b'), (((K >= 0) & (np.abs(np.sin(P[:, 1]*70 + K)) > .97))*1., '#e8c03a')); return bird('Bem_te_vi', dict(cor=cor, asa=asa, cauda=lambda P: lay(P, '#2f2825', (sm(.40, .42, P[:, 1]), '#f5f0e4')), perna='#1f1b1b', bico='#1b1817'))


def sabia():
    def cor(P, N_): x, y, z = P.T; b = sm(-.02, .03, (y + .075) + (z - .36)*.75); return lay(P, '#d9ab86', ((z < .30)*sm(.30, .25, z) if False else (1 - sm(.22, .30, z))*(y < .12), '#c98352'), (b*(z < .43), '#7a4a2c'), (sm(.418, .432, z + .12*(y + .12)), '#7d4b2b'), ((z > .33)*(z < .42)*(y < -.10)*.5, '#ecd0b4'), ((y < -.13)*(z > .44)*(z < .475)*(np.abs(x) > .03)*.6, '#4a2917'))
    asa = lambda P, K: lay(P, '#7b4a2b', ((K % 2 == 1)*1., '#693d23'), ((K >= 4)*1., '#573019')); return bird('Sabia', dict(cor=cor, asa=asa, cauda=lambda P: lay(P, '#5f3820'), perna='#a5562c', bico='#e08a2a', bico_l=.095))


def lizard():
    s = Bicho('Lagarto', WC); LF = [(.065, -.15, .20), (.150, -.13, .155), (.165, -.18, .025)]; LT = [(.070, .12, .17), (.165, .06, .15), (.170, .13, .022)]; HC = A([0, -.335, .335]); tl = [(0, .18, .155), (.0, .36, .09), (.06, .54, .045), (.18, .68, .032), (.32, .70, .030)]
    p = [C([(0, .20, .155), (0, .05, .185), (0, -.12, .215), (0, -.22, .265), tuple(HC)], [.066, .088, .085, .066, .058]), C(tl, [.066, .050, .034, .020, .006], 10), E(HC, (.068, .075, .056)), C([(0, -.37, .345), (0, -.49, .332)], [.050, .030], flat=(1.15, .72)), C([(0, -.34, .305), (0, -.465, .298)], [.042, .024], flat=(1.1, .6))]; toe = []
    for q in (1, -1):
        M = A([q, 1, 1]); p += [C(A(LF)*M, [.044, .030, .022]), C(A(LT)*M, [.056, .036, .024])]
        for b in (LF[2], LT[2]):
            for a in (-.9, -.3, .3, .9): d = A([q*.35 + math.sin(a), -math.cos(a), 0]); d = unit(d); o = A(b)*M*A([1, 1, 0]); toe.append(C([o + A([0, 0, .018]), o + d*.035 + A([0, 0, .016]), o + d*.068 + A([0, 0, .006])], [.013, .009, .005]))
    def col(P, N_): x, y, z = P.T; r = np.abs(np.sin(y*26 + x*9)); return lay(P, '#4b9a35', (.4*sm(0, .8, noise(P, 70)), '#68b04a'), (sm(.25, .7, -N_[:, 2])*(y < .25)*(np.abs(x) < .085)*(z > .05), '#e2d09a'), ((y > .15)*(1 - sm(.10, .28, r)), '#1f5f1c'), ((y < .15)*(np.abs(x) < .09)*(N_[:, 2] > .3)*(1 - sm(.06, .16, r)), '#2c7a22'), ((y < -.30)*(z < .308)*1., '#d8cc92'))
    s.skin(p + toe, .0062, col, rough=.42); cr = []
    for t in np.linspace(0, 1, 26): y = -.32 + .80*t; h, *_ = s.bvh.ray_cast(Vector((.045*max(0, (y - .40)/.1) if y > .4 else 0, y, 1)), Vector((0, 0, -1))); cr.append(C([A(h) - Z*.006, A(h) + A([0, .012, .022*(1 - .6*t)])], [.009*(1 - .4*t), .002], 3, N=8)) if h else 0
    s.add('Crista', (join(cr), mat('crista', '#e0b85a', .6)), None, 60); s.eyes((.03, -.35, .355), (.95, -.5, .35), .0185, h=1.05, iris='#16240c'); s.line('Boca', [(1, -.1, -.25), (.8, -.9, -.22), (.3, -1.5, -.22), (0, -1.6, -.2), (-.3, -1.5, -.22), (-.8, -.9, -.22), (-1, -.1, -.25)], .0030, '#7c2a22', o=(0, -.37, .338))
    return s.rig(quad_bones(((0, .18, .16), (0, -.20, .25)), [LF, LT], (HC, HC + A([0, -.15, 0])), tl))


def hoofed(name, c):
    """veado e cabra: mesmo corpo, medidas e enfeites diferentes"""
    s = Bicho(name, WC); k = c['k']; LF = [(.085, -.19, .48), (.088, -.185, .26), (.088, -.195, .045)]; LT = [(.090, .23, .48), (.100, .20, .30), (.100, .255, .18), (.098, .225, .045)]; N1 = A([0, -.23, .55]); HC = A(c['cab']); sn = A(c['foc'])
    p = [C([(0, .26, .50), (0, .08, .49), (0, -.10, .495), tuple(N1)], [.105, .122*c['gordo'], .128*c['gordo'], .105]), C([N1 + A([0, .03, -.02]), (N1 + HC)/2 + A([0, -.015, 0]), HC], [.105, c['pesc'], c['pesc']*.92]), E(HC, (.098, .105, .098)), C([HC + A([0, -.06, -.015]), HC + sn], [.074, c['rf']]), C([(0, .35, .52), (0, .41, .53 if c['rabo'] > 0 else .47), (0, .45, .53 + c['rabo'])], [.032, .038, .014])]
    for q in (1, -1): M = A([q, 1, 1]); p += [C(A(LF)*M, [.066, .041, .033]), C(A(LT)*M, [.098, .062, .036, .034]), E(A([.088, -.205, .030])*M, (.042, .050, .030)), E(A([.098, .215, .030])*M, (.042, .050, .030)), xf(ear((0, 0, 0), c['or'][0], c['or'][1], 0, 0, 0, .32), T(*((HC + A([.070, .035, .052]))*M)) @ R(c['or'][2]*q, 'Y') @ R(c['or'][3]*q, 'Z'))]
    s.skin(p, .0095, lambda P, N_: c['cor'](P, N_, HC)); s.eyes(HC + A([.04, -.02, .015]), (.80, -1, .10), .024, h=1.2, iris='#2c170b', brow=True, browc=c['sobr']); s.ball('Focinho', tuple(HC + sn + A([0, -c['rf']*.62, .012])), (.030, .020, .021), c['nariz'])
    s.line('Boca', [(.7, -1, -.32), (.3, -1.5, -.45), (0, -1.6, -.40), (-.3, -1.5, -.45), (-.7, -1, -.32)], .0032, '#3a2015', o=HC + A([0, -.08, -.015])); s.add('Chifres', (both(join(c['chifre'](HC))), c['mchifre']()), 'cabeca', 70)
    return s.rig(quad_bones(((0, .30, .50), N1), [LF, [LT[0], LT[1], LT[3]]], (HC, HC + sn), [(0, .35, .52), (0, .45, .53 + c['rabo'])]))


def deer():
    def cor(P, N_, H):
        x, y, z = P.T; ax = np.abs(x); sp = spots(P, 46, .0155, 3, (z > .555) & (y > -.14) & (y < .34) & (N_[:, 2] > .25)); hd = (y < H[1] + .12) & (z > H[2] - .13)
        return lay(P, '#cd7a30', (sm(.1, .6, -N_[:, 2])*(z > .34)*(z < .50), '#f1d7a6'), ((y < -.20)*sm(.35, .65, -N_[:, 1])*(z < .74)*(z > .40)*(ax < .08), '#f1d7a6'), (sp, '#5f3214'), (hd*sm(0, .02, H[2] - .035 - z)*(y < H[1] + .02), '#f3dcb2'), (hd*(N_[:, 1] < -.3)*(z > H[2] + .045)*(ax > .10), '#f2c19c'), ((1 - sm(.23, .27, z))*.75, '#e8c48c'), (1 - sm(.062, .070, z), '#2e1c14'), ((y > .37)*(z < .54)*.7, '#7a3f18'))
    def ch(H):
        b = H + A([.040, .020, .085]); P = catmull([b, b + A([.050, .030, .075]), b + A([.115, .035, .155]), b + A([.135, .010, .250]), b + A([.110, -.010, .320])], 6); g = [C(P[::6], [.0155, .0150, .0130, .0110, .0050])]
        for i, d in ((5, (.005, -.085, .060)), (11, (.080, -.020, .070)), (14, (-.030, -.060, .085)), (18, (.065, .005, .085)), (21, (-.045, -.010, .075))): g.append(C([P[i], P[i] + A(d)*.55 + A([0, 0, -.006]), P[i] + A(d)], [.0115, .0095, .004], 4))
        return g
    return hoofed('Veado_Catingueiro', dict(k=1, cab=(0, -.345, .835), foc=(0, -.185, -.055), rf=.036, pesc=.070, gordo=1., rabo=.05, cor=cor, sobr='#6e3a16', nariz='#1d1412', chifre=ch, mchifre=lambda: mat('galhada', '#9a6433', .6, kind='madeira', tile=.15, bump=.6), **{'or': (.085, .150, 62, 0)}))


def goat():
    def cor(P, N_, H):
        x, y, z = P.T; ax = np.abs(x); hd = (y < H[1] + .13) & (z > H[2] - .14); bl = sm(.012, .030, ax - .020 + .015*noise(P, 25))*sm(H[2] - .085, H[2] - .06, z)
        return lay(P, '#f4efe6', (.12*sm(0, 1, noise(P, 30)), '#d9cfc0'), (hd*bl, '#6a3a20'), (hd*(y < H[1] - .13)*1., '#7a4a30'), ((z > .125)*(z < .205)*1., '#6a3a20'), (1 - sm(.085, .095, z), '#5a3019'), (1 - sm(.052, .06, z), '#2b1a13'))
    def ch(H): b = H + A([.036, .020, .080]); return [C([b, b + A([.022, .050, .085]), b + A([.060, .130, .110]), b + A([.095, .190, .060])], [.026, .023, .017, .006])] + [tube([(b + A([.036, .075, .098]))*0 + q + A([0, 0, 0]) for q in [b]], .001, 4) if False else E(b, (.027, .027, .018))]
    s = hoofed('Cabra', dict(k=1, cab=(0, -.345, .745), foc=(0, -.150, -.070), rf=.044, pesc=.080, gordo=1.05, rabo=.10, cor=cor, sobr='#3f2213', nariz='#3a2018', chifre=ch, mchifre=lambda: mat('chifre_cabra', '#8a6a4c', .55, kind='madeira', tile=.08, bump=.8), **{'or': (.080, .155, 108, 0)}))
    return s


# ================ aquaticos
def fish():
    s = Bicho('Peixe_Nativo', WA); z0 = .20; b = [C([(0, .19, z0), (0, .10, z0), (0, -.03, z0), (0, -.14, z0), (0, -.215, z0 - .005)], [.026, .058, .092, .080, .040], flat=(.62, 1.12), hint=X)]
    def col(P, N_): x, y, z = P.T; u = z - z0; st = np.sin(y*62 + u*9); return lay(P, '#f2a420', (sm(-.005, .025, u + .02*np.sin(y*20)), '#1f6fc4'), ((y > -.10)*(y < .14)*sm(.15, .5, st)*(u > -.035), '#e7c62e'), ((y > -.10)*(y < .14)*sm(.2, .5, -st)*(u > -.02), '#2a7fc9'), (1 - sm(-.118, -.108, y), '#1a62b8'), ((1 - sm(.005, .009, np.abs(y + .112 + u*u*3))), '#9ad04a'))
    s.skin(b, .0052, col, rough=.28, smooth=3); oc, bc = mat('nadadeira_laranja', '#ee7a24', .45), mat('nadadeira_azul', '#1c63b6', .45)
    def fin(poly, t=.008, x=0, rot=0, piv=(0, 0)):
        Q, F, d = fill2d([catmull(poly, 5, True)], .011); n = len(Q); h = (t/2)*np.sqrt(np.clip(d/.012, .05, 1))*(1 + .45*np.sin(np.arctan2(Q[:, 1] - piv[1], Q[:, 0] - piv[0])*26)); V = np.concatenate([np.stack([-h, Q[:, 0], Q[:, 1]], 1), np.stack([h, Q[:, 0], Q[:, 1]], 1)]); G = [f[::-1] for f in F] + [tuple(i + n for i in f) for f in F]; ed = {(a, b) for f in F for a, b in zip(f, f[1:] + f[:1])}; G += [(a, b, b + n, a + n) for a, b in ed if (b, a) not in ed]
        V = [tuple(p) for p in V]; return V, G, boxuv(V, G)
    s.add('Cauda', (fin([(.185, z0 + .012), (.25, z0 + .060), (.330, z0 + .115), (.318, z0 + .04), (.285, z0), (.318, z0 - .04), (.330, z0 - .115), (.25, z0 - .060), (.185, z0 - .012)], piv=(.15, z0)), oc), 'cauda', 60)
    s.add('Dorsal', [(fin([(-.055, z0 + .085), (-.020, z0 + .160), (.040, z0 + .165), (.062, z0 + .115), (.070, z0 + .055), (.0, z0 + .080)], piv=(0, z0)), bc), (fin([(.085, z0 + .050), (.115, z0 + .100), (.150, z0 + .085), (.150, z0 + .030)], piv=(.1, z0)), oc)], 'corpo', 60)
    s.add('Ventrais', [(fin([(.045, z0 - .085), (.085, z0 - .145), (.115, z0 - .125), (.110, z0 - .045)], piv=(.05, z0)), bc), (fin([(-.06, z0 - .095), (-.030, z0 - .160), (.005, z0 - .145), (.0, z0 - .090)], piv=(-.04, z0)), bc)], 'corpo', 60); pf = fin([(-.070, -.005), (-.02, .030), (.025, .022), (.030, -.018), (-.01, -.030)], .006, piv=(-.07, 0))
    s.add('Peitorais', (both(xf(pf, T(.060, .0, z0 - .030) @ R(28, 'Z'))), oc), 'corpo', 60); s.eyes((.0, -.150, z0 + .024), (1, -.35, .05), .0205, h=1., iris='#141010'); s.add('Boca', [(tube([(.026*math.cos(a), -.256 + .006*abs(math.cos(a)), z0 - .010 + .013*math.sin(a)) for a in np.linspace(0, 6.283, 19)[:-1]], .0062, 8, True), mat('labio', '#d8473a', .35, coat=.4)), (E((0, -.251, z0 - .010), (.022, .005, .010)), mat('boca_dentro', '#2a0d0c', .6))], 'cabeca', 80)
    return s.rig({'corpo': ((0, -.08, z0), (0, .07, z0), None), 'cabeca': ((0, -.08, z0), (0, -.22, z0), 'corpo'), 'cauda0': ((0, .07, z0), (0, .17, z0), 'corpo'), 'cauda': ((0, .17, z0), (0, .33, z0), 'cauda0')})


def turtle():
    s = Bicho('Tartaruga_de_Agua_Doce', WA); LF = [(.17, -.18, .20), (.245, -.215, .13), (.255, -.235, .03)]; LT = [(.17, .19, .19), (.235, .225, .12), (.245, .230, .03)]; HC = A([0, -.405, .315]); p = [E((0, 0, .195), (.225, .285, .075)), C([(0, -.20, .205), (0, -.30, .245), tuple(HC)], [.080, .075, .075]), E(HC, (.098, .110, .088)), C([HC + A([0, -.05, -.01]), HC + A([0, -.150, -.022])], [.080, .052], flat=(1.05, .82)), C([(0, .27, .17), (0, .36, .13)], [.034, .010])]
    for q in (1, -1):
        M = A([q, 1, 1]); p += [C(A(LF)*M, [.070, .058, .050]), C(A(LT)*M, [.068, .056, .048])]
        for b in (LF[2], LT[2]): p += [E((A(b)*M)*A([1, 1, 0]) + A([q*.012 + a*.034, -.040, .020]), (.021, .030, .020)) for a in (-1, 0, 1)] + [E((A(b)*M)*A([1, 1, 0]) + A([0, 0, .025]), (.056, .056, .027))]
    def col(P, N_): x, y, z = P.T; hd = y < -.235; leg = (np.abs(x) > .15); return lay(P, '#d29a6b', ((hd)*sm(-.004, .012, z - (HC[2] - .020 + .10*(np.abs(x) < 0)) ), '#5f7d34'), (hd*(z > HC[2] - .02)*.35*sm(0, 1, noise(P, 55)), '#7d9a48'), (leg*sm(.055, .075, z), '#7a5a3c'), (leg*(z > .07)*.4*sm(.1, .9, noise(P, 60, 2)), '#5f7d34'))
    s.skin(p, .0090, col, rough=.5); c0 = [(0, y) for y in (-.205, -.07, .07, .205)]; c1 = [(q*.148, y) for q in (1, -1) for y in (-.165, 0, .165)]; Cn = A(c0 + c1 + [(q*.07, .30) for q in (1, -1)] + [(q*.07, -.30) for q in (1, -1)]); n, k = 121, 40; G, K = [], []
    for j in range(k):
        t = j/(k - 1); r = math.sin(t*math.pi/2); row, kk = [], []
        for i in range(n): a = 2*math.pi*i/(n - 1); x, y = math.cos(a)*r*.262, math.sin(a)*r*.325; d = np.sort(np.hypot(Cn[:, 0] - x, Cn[:, 1]*.92 - y*.92)); g = float(sm(.006, .022, d[1] - d[0])); z = .205 + .185*math.cos(t*math.pi/2)**.85; row.append((x, y, z + .010*g)); kk.append(g)
        G.append(row); K.append(kk)
    g = solid(A(G), .016); K = A(K).ravel(); nn = len(K); s.painted('Casco', g, lambda P: lay(P, '#a9b552', (np.concatenate([K, K, np.zeros(len(P) - 2*nn)]), '#6a5a3a'), (np.concatenate([K, K, np.zeros(len(P) - 2*nn)])*.45*sm(0, 1, noise(P, 34)), '#55602f')), 'corpo', .5, sharp=80)
    G = []; a = np.linspace(0, 2*np.pi, 97)
    for t in np.linspace(0, 1, 6): w = .006*np.abs(np.sin(a*11))**.4*math.sin(math.pi*t); G.append(np.stack([np.cos(a)*(.250 + .052*t + w), np.sin(a)*(.312 + .052*t + w), .222 - .030*t**1.5 + .3*w + 0*a], 1))
    g = solid(A(G), .020); s.painted('Casco_Borda', g, lambda P: lay(P, '#6b8a38', ((1 - sm(.10, .30, np.abs(np.sin(np.arctan2(P[:, 1]/.34, P[:, 0]/.28)*11)))), '#b9c661')), 'corpo', .5, sharp=80)
    s.eyes(HC + A([.04, -.03, .018]), (.9, -.8, .22), .026, h=1.15, iris='#1b1410', brow=True, browc='#3f5722'); s.line('Boca', [(1, -.4, -.22), (.7, -1.1, -.26), (.25, -1.5, -.20), (0, -1.6, -.16), (-.25, -1.5, -.20), (-.7, -1.1, -.26), (-1, -.4, -.22)], .0042, '#8a2f26', o=HC + A([0, -.04, 0])); s.add('Narinas', (join(S2(lambda q: E(A(s.bvh.ray_cast(Vector(HC + A([q*.018, -1, .012])), Vector((0, 1, 0)))[0]), (.0055, .004, .0055)))), mat('tinta_preta', '#101214', .5)), 'cabeca', 80)
    return s.rig(quad_bones(((0, .25, .2), (0, -.2, .205)), [LF, LT], (HC, HC + A([0, -.17, 0])), [(0, .27, .17), (0, .36, .13)]))


# ================ beneficos
def butterfly():
    s = Bicho('Borboleta', WB); z0 = .22; blk, org, yel, wh = mat('asa_preta', '#1c100c', .55), mat('asa_laranja', '#f08a14', .5, emit=.12), mat('asa_amarela', '#f7b93a', .5, emit=.12), mat('tinta_branca', '#f7f6f1', .55)
    up = catmull([(.004, .020), (.060, .095), (.150, .190), (.235, .225), (.262, .190), (.235, .110), (.185, .040), (.100, -.005), (.004, -.010)], 6, True); lo = catmull([(.004, -.004), (.090, -.012), (.168, -.015), (.190, -.075), (.165, -.145), (.110, -.185), (.060, -.160), (.020, -.070)], 6, True)
    rays = [((.030, .030), (.215, .205), .0), ((.035, .022), (.232, .150), 1), ((.030, .012), (.205, .085), 2), ((.022, .006), (.160, .030), 3)]; cu = [[(.030, .032), (.075, .085), (.140, .145), (.150, .128), (.085, .062)], [(.092, .060), (.155, .122), (.205, .140), (.208, .118), (.150, .078)], [(.045, .024), (.088, .050), (.145, .070), (.195, .100), (.180, .068), (.110, .030)], [(.030, .010), (.080, .022), (.150, .045), (.135, .020), (.070, .002)], [(.155, .150), (.200, .190), (.215, .178), (.180, .145)]]
    cl = [[(.030, -.016), (.090, -.022), (.150, -.028), (.160, -.048), (.090, -.044)], [(.034, -.028), (.090, -.052), (.160, -.060), (.162, -.088), (.085, -.070)], [(.034, -.040), (.080, -.076), (.152, -.102), (.135, -.130), (.070, -.092)], [(.034, -.056), (.066, -.098), (.118, -.145), (.096, -.160), (.052, -.112)]]; dots = [(.235, .205), (.222, .222), (.250, .180), (.246, .160), (.236, .140), (.226, .122), (.205, .212), (.212, .092), (.190, .062)]; dl = [(.178, -.050), (.181, -.074), (.174, -.100), (.165, -.122), (.148, -.146), (.128, -.165), (.106, -.175)]; W = {}
    for nm, o, cells_, dd in (('Cima', up, cu, dots), ('Baixo', lo, cl, dl)):
        P0 = Plane((0, 0, 0), X, Z); V, F, d = fill2d([o], .012); t = .0016; n = len(V); Q = np.concatenate([np.stack([V[:, 0], 0*d - t, V[:, 1]], 1), np.stack([V[:, 0], 0*d + t, V[:, 1]], 1)]); ed = {(a, b) for f in F for a, b in zip(f, f[1:] + f[:1])}; G = list(F) + [tuple(i + n for i in f[::-1]) for f in F] + [(b, a, a + n, b + n) for a, b in ed if (b, a) not in ed]; parts = [((list(map(tuple, Q)), G, boxuv(Q, G)), blk)]
        for sg in (1, -1):
            S = Plane((0, -sg*t, 0), X*sg, Z)
            for i, c in enumerate(cells_): parts.append((decal(S, [[catmull(A(c)*A([sg, 1]), 4, True)[::sg]]], 0, 0, 1, .0007, .02), org if i % 2 == 0 else yel))
            for q in dd: parts.append((decal(S, [[[(q[0]*sg + .0052*math.cos(a), q[1] + .0052*math.sin(a)) for a in np.linspace(0, 6.283, 11)[:-1]]]], 0, 0, 1, .0009, .05), wh))
        W[nm] = parts
    for sd, q in (('E', 1), ('D', -1)):
        M = T(q*.012, 0, z0) @ R(-30*q, 'Z') @ np.diag([q, 1., 1, 1])
        for nm, p in W.items(): s.add(f'Asa_{nm}_{sd}', [(xf(g, M), m_) for g, m_ in p], 'asa.L' if q > 0 else 'asa.R', 40)
    bd = mat('corpo_preto', '#221612', .5, kind='cabelo', tile=.05, bump=.5); s.add('Corpo', (join([C([(0, 0, z0 + .045), (0, 0, z0), (0, .006, z0 - .10)], [.016, .020, .007]), E((0, -.004, z0 + .075), (.018, .018, .018))]), bd), 'corpo', 80); an = join([tube(catmull([(q*.007, -.008, z0 + .088), (q*.024, -.020, z0 + .135), (q*.046, -.022, z0 + .165)], 5), .0020, 6) for q in (1, -1)] + S2(lambda q: E((q*.047, -.022, z0 + .167), (.006, .006, .006)))); s.add('Antenas', (an, bd), 'corpo', 80); s.add('Olhos', (join(S2(lambda q: E((q*.012, -.016, z0 + .080), (.007, .007, .009)))), mat('olho', '#0b0808', .12, coat=.6)), 'corpo', 80)
    return s.rig({'corpo': ((0, 0, z0 - .08), (0, 0, z0 + .06), None), 'asa.L': ((.012, 0, z0), (.18, .1, z0), 'corpo'), 'asa.R': ((-.012, 0, z0), (-.18, .1, z0), 'corpo')})


def bee():
    s = Bicho('Abelha', WB); z0 = .22; H = A([0, -.135, z0 + .010]); p = [E((0, .085, z0 + .006), (.092, .115, .088), rx=-12), E((0, -.040, z0 + .012), (.076, .072, .072)), E(H, (.072, .062, .066))]
    def col(P, N_): x, y, z = P.T; w = y + .16*(z - z0); st = np.sin((w - .012)*72); f = (y < -.168)*(np.hypot(x/.052, (z - H[2] + .004)/.046) < 1); return lay(P, '#f4ac1c', ((y > .0)*sm(-.15, .15, -st), '#4a2512'), ((np.abs(y + .088) < .011)*1., '#4a2512'), ((np.abs(y - .0) < .012)*1., '#3a1c0e'), (f*1., '#5a3018'), (.25*sm(.2, 1, noise(P, 120)), '#d98a12'))
    s.skin(p, .0062, col, rough=.75, smooth=3); s.eyes(H + A([.03, -.02, .012]), (.55, -1, .12), .0195, h=1.15, iris='#120b08'); dk = mat('pata_preta', '#1d1413', .5); s.line('Boca', [(.35, -1.2, -.32), (0, -1.3, -.48), (-.35, -1.2, -.32)], .0026, '#f3d9a0', o=H)
    s.add('Antenas', (join([tube(catmull([H + A([q*.022, -.02, .052]), H + A([q*.040, -.055, .090]), H + A([q*.058, -.095, .098])], 5), .0040, 7) for q in (1, -1)] + S2(lambda q: E(H + A([q*.059, -.098, .098]), (.0095, .0095, .0095)))), dk), 'cabeca', 80)
    s.add('Patas', (join([C([(q*.040, y, z0 - .050), (q*.060, y - .010, z0 - .085), (q*.052, y - .022, z0 - .118)], [.0095, .0085, .0075]) for q in (1, -1) for y in (-.065, -.020, .030)]), dk), 'corpo', 80); s.add('Ferrao', (C([(0, .190, z0 + .028), (0, .222, z0 + .034)], [.012, .002]), dk), 'corpo', 80); wm = mat('asa_abelha', '#f4f6fb', .25, alpha=.72, coat=.5)
    for sd, q in (('E', 1), ('D', -1)):
        Q = [catmull([(0, 0), (.030, .055), (.036, .120), (.005, .165), (-.034, .150), (-.040, .085)], 5, True)]; V, F, d = fill2d(Q, .012); h = .0035*np.sqrt(np.clip(d/.015, .05, 1)); n = len(V); P = np.concatenate([np.stack([V[:, 0], -h, V[:, 1]], 1), np.stack([V[:, 0], h, V[:, 1]], 1)]); G = list(F) + [tuple(i + n for i in f[::-1]) for f in F]; ed = {(a, b) for f in F for a, b in zip(f, f[1:] + f[:1])}; G += [(b, a, a + n, b + n) for a, b in ed if (b, a) not in ed]
        s.add(f'Asa_{sd}', (xf((list(map(tuple, P)), G, boxuv(P, G)), T(q*.030, -.015, z0 + .070) @ R(26*q, 'Y') @ R(-18, 'X') @ R(-18*q, 'Z')), wm), 'asa.L' if q > 0 else 'asa.R', 70)
    return s.rig({'corpo': ((0, .10, z0), (0, -.06, z0), None), 'cabeca': ((0, -.08, z0), (0, -.2, z0), 'corpo'), 'asa.L': ((.03, -.015, z0 + .07), (.09, 0, z0 + .2), 'corpo'), 'asa.R': ((-.03, -.015, z0 + .07), (-.09, 0, z0 + .2), 'corpo')})


def legs6(ys, x0, z0, reach, r, up=.03, n=3):
    return [C([(q*x0, y, z0), (q*(x0 + reach*.45), y + (y*.25), z0 + up), (q*(x0 + reach*.85), y*1.45, z0*.45), (q*(x0 + reach), y*1.6, .006)], [r, r*.85, r*.65, r*.35], 5) for q in (1, -1) for y in ys]


def ladybug():
    s = Bicho('Joaninha', WB); V, F, t = ball((1, 1, 1), 72, 44); V = A(V); V = V*A([.125, .145, .118]); V[:, 2] = np.where(V[:, 2] < 0, V[:, 2]*.18, V[:, 2]); V[:, 2] -= .010*np.exp(-(V[:, 0]/.005)**2)*(V[:, 2] > .02); V += A([0, .015, .048]); sp = A([(.062, -.055), (.095, .035), (.048, .060), (.070, .115), (.112, -.015)]); d = np.min([np.hypot(np.abs(V[:, 0]) - a, V[:, 1] - b) for a, b in sp], 0)
    blk = mat('joaninha_preto', '#161214', .3, coat=.5); s.painted('Casca', (V, F, t), lambda P: lay(P, '#d81e1c', (np.exp(-(P[:, 0]/.004)**2)*(P[:, 1] > -.10), '#3a0a0a')), 'corpo', .18, vmat('casca_brilho', .18, coat=.8), 80)
    s.add('Pintas', (both(join([xf(E((0, 0, 0), (.0235, .0235, .0042), N=24, M=8), frame(A(h) - A(n)*.0012, A(n))) for a, b in sp for h, n, *_ in [BVHTree.FromPolygons([tuple(p) for p in V], F).ray_cast(Vector((a, b, 1)), Vector((0, 0, -1)))] if h])), mat('pinta', '#141112', .2, coat=.7)), 'corpo', 80); H = A([0, -.135, .062]); s.add('Cabeca', (join([E(H, (.062, .048, .046)), E((0, .01, .040), (.112, .130, .022))]), blk), 'corpo', 80); s.bvh = BVHTree.FromPolygons([tuple(p) for p in E(H, (.062, .048, .046))[0]], E(H, (.062, .048, .046))[1]); s.eyes(H + A([.03, -.01, .012]), (.62, -1, .30), .0150, 'corpo', iris='#0d0909')
    s.add('Patas', (join(legs6((-.075, .0, .075), .080, .034, .085, .0105, .014)), blk), 'corpo', 80); s.add('Antenas', (join([tube(catmull([H + A([q*.022, -.02, .036]), H + A([q*.040, -.048, .062]), H + A([q*.060, -.060, .064])], 4), .0028, 6) for q in (1, -1)] + S2(lambda q: E(H + A([q*.061, -.061, .064]), (.006, .006, .006)))), blk), 'corpo', 80); return s.rig({'corpo': ((0, .1, .06), (0, -.12, .06), None)})


# ================ desafio
def snake():
    s = Bicho('Cobra', WD); P = []
    for a in np.linspace(0, 2*math.pi*1.62, 34): r = .235 - .050*a/(2*math.pi); P.append((math.cos(a + .6)*r, math.sin(a + .6)*r + .05, .048 + .030*max(0, a/(2*math.pi) - .85)*1.6))
    e = A(P[-1]); HC = A([.0, -.150, .520]); P = A(P + [tuple(e*.45 + A([0, .03, .13])), (0, .105, .225), (0, .085, .330), (0, .020, .430), (0, -.060, .495)]); P = catmull(P, 4); t = cum(P); r = np.interp(t, [0, .12, .40, .72, .90, 1], [.006, .030, .052, .054, .050, .050]); n = len(P)
    T_ = unit(np.gradient(P, axis=0)); up = np.where(t[:, None] < .70, Z, Z); k = sm(.68, .84, t)[:, None]; h = unit(Z*(1 - k) + Y*k); S = sweep(P, list(zip(t, r, r)), hint=h, n=2.2); G, UV = S.grid(28); seg = np.linspace(0, 1, 29)
    body = S.mesh(28); lon = np.repeat(S.V, 28); ang = np.tile(np.linspace(-180, 180, 29)[:-1], S.m); ang = np.concatenate([ang, [0, 0]]); lon = np.concatenate([lon, [0, S.V[-1]]]); bel = 1 - sm(55, 70, np.abs(ang)); rg = 1 - sm(.10, .28, np.abs(np.sin(lon*62)))
    s.painted('Corpo', body, lambda Q: lay(Q, '#7a5c2c', (np.abs(np.sin(lon*20 + .5*np.sin(np.radians(ang)*3)))*.0 + sm(.35, .6, np.sin(lon*24))*(1 - bel), '#5f4521'), (bel, '#e0a83a'), (rg*bel, '#9a6a20'), (rg*(1 - bel)*.35, '#4a3518')), None, .42, sharp=80)
    up_ = [E(HC, (.072, .080, .044)), C([HC + A([0, -.03, -.002]), HC + A([0, -.175, -.004])], [.062, .038], flat=(1.05, .60))] + S2(lambda q: E(HC + A([q*.046, -.030, .026]), (.026, .040, .018))); dj = HC + A([0, .0, -.028]); lw = [C([dj + A([0, .015, 0]), dj + A([0, -.060, -.052]), dj + A([0, -.135, -.118])], [.052, .046, .030], flat=(1.08, .42))]
    s.skin(up_ + lw + [E(HC + A([0, .03, -.015]), (.058, .060, .050)), E((0, -.064, .496), (.0545, .0545, .0545))], .0058, lambda Q, N_: lay(Q, '#7a5c2c', (.35*sm(0, 1, noise(Q, 60)), '#5f4521'), (sm(-.006, .006, (HC[2] - .012 + .10*0) - Q[:, 2]), '#e0a83a')), 'Cabeca', .42, 3); s.rigid[s.obs[-1].name] = 'cabeca'
    rd = mat('boca_vermelha', '#b0211f', .35, coat=.4); s.add('Boca', [(C([HC + A([0, .0, -.030]), HC + A([0, -.085, -.026]), HC + A([0, -.150, -.022])], [.040, .042, .024], flat=(1.05, .25)), rd), (C([dj + A([0, -.010, .010]), dj + A([0, -.060, -.034]), dj + A([0, -.122, -.092])], [.034, .036, .022], flat=(1.05, .26)), rd)], 'cabeca', 80); iv = mat('presa', '#fbf6e6', .25, coat=.4)
    s.add('Presas', (join([C([HC + A([q*.026, -.150, -.020]), HC + A([q*.027, -.156, -.048]), HC + A([q*.026, -.146, -.072])], [.0075, .0055, .0012]) for q in (1, -1)] + [C([dj + A([q*.022, -.120, -.092]), dj + A([q*.022, -.126, -.066])], [.0058, .0012]) for q in (1, -1)]), iv), 'cabeca', 80)
    tg = [C([dj + A([0, -.06, -.020]), dj + A([0, -.140, -.050]), dj + A([0, -.190, -.045])], [.008, .0065, .005], flat=(1.2, .5))] + [C([dj + A([0, -.188, -.045]), dj + A([q*.012, -.212, -.038]), dj + A([q*.020, -.232, -.046])], [.0048, .0035, .001]) for q in (1, -1)]; s.add('Lingua', (join(tg), mat('lingua', '#c9403f', .4)), 'cabeca', 80); s.eyes(HC + A([.03, -.045, .020]), (.95, -.55, .42), .0185, angry=True, browc='#4a3417', iris='#160f08')
    b = {'base': ((0, .05, 0), (0, .05, .1), None)}; q = A([(0, .105, .15), (0, .105, .24), (0, .085, .33), (0, .02, .43), (0, -.10, .51)])
    for i in range(4): b[f'pescoco{i+1}'] = (q[i], q[i+1], f'pescoco{i}' if i else 'base')
    b['cabeca'] = (A([0, -.064, .496]), HC + A([0, -.15, 0]), 'pescoco4'); s.rig(b); o = s.obs[0]; o.vertex_groups.clear(); z = A([v.co[2] for v in o.data.vertices]); fr = t_ = np.concatenate([np.repeat(t, 28), [0, 1]]); i0 = t[np.argmax(P[:, 2] > .16)]; w = np.clip((fr - i0)/(1 - i0), 0, .999)*4
    for k_, nm in enumerate(['base', 'pescoco1', 'pescoco2', 'pescoco3', 'pescoco4']):
        W = np.clip(1 - np.abs(w + .0 - k_), 0, 1) if k_ else np.where(w <= 0, 1, np.clip(1 - w, 0, 1)); g = o.vertex_groups.new(name=nm)
        for v in np.unique(np.round(W, 2)):
            if v > .01: g.add(np.nonzero(np.round(W, 2) == v)[0].tolist(), float(v), 'REPLACE')
    return s


def scorpion():
    s = Bicho('Escorpiao', WD); blk = mat('quitina', '#231e24', .28, coat=.6, kind='couro', tile=.08, bump=.25); yl = mat('quitina_amarela', '#eba91e', .35, coat=.4); B, K = [], []
    for i in range(7): t = i/6; w = .085*math.sin(math.pi*(.28 + .52*t)) + .010; B.append(xf(E((0, 0, 0), (w, .036, .040 - .006*t)), T(0, -.075 + .048*i, .095 + .012*math.sin(t*3)) @ R(6, 'X')))
    B += [E((0, -.135, .090), (.082, .080, .042)), E((0, -.180, .085), (.060, .045, .030))]; tl = catmull([(0, .25, .105), (0, .335, .150), (0, .400, .240), (0, .405, .345), (0, .345, .430), (0, .250, .455), (0, .165, .425)], 8); n = 9; q = [tl[int(i*(len(tl) - 1)/n)] for i in range(n + 1)]; Y_ = []
    for i in range(n): a, b = q[i], q[i+1]; (Y_ if i in (3, 5) else B).append(C([a + (b - a)*.10, (a + b)/2, b - (b - a)*.10], [.026 - .0008*i, .033 - .001*i, .027 - .0008*i], 3))
    e = q[-1]; B += [E(e + A([0, -.030, -.012]), (.034, .044, .034))]; st = C([e + A([0, -.060, -.018]), e + A([0, -.095, -.050]), e + A([0, -.088, -.100])], [.018, .012, .001])
    for sd in (1, -1):
        P = [A([sd*.060, -.170, .085]), A([sd*.165, -.205, .115]), A([sd*.185, -.300, .105])]; B.append(C(P[:2], [.022, .024])); Y_.append(C([P[1], (P[1] + P[2])/2 + A([sd*.012, 0, .010]), P[2]], [.026, .030, .026])); h = P[2] + A([-sd*.005, -.055, -.010]); B += [E(h, (.044, .062, .036)), C([h + A([sd*.020, -.035, 0]), h + A([sd*.034, -.095, -.012]), h + A([-sd*.002, -.150, -.030])], [.025, .020, .003]), C([h + A([-sd*.020, -.035, 0]), h + A([-sd*.040, -.085, -.010]), h + A([-sd*.016, -.135, -.028])], [.018, .014, .003])]
        for j, y in enumerate((-.095, -.030, .035, .100)): k = [A([sd*.065, y, .085]), A([sd*.135, y*1.35 - .005, .150]), A([sd*.185, y*1.7, .085]), A([sd*.215, y*1.95, .005])]; B += [C(k[:2], [.0155, .0140], 4), C(k[2:], [.0110, .0035], 4)]; (Y_ if j % 2 == 0 else B).append(C(k[1:3], [.0145, .0125], 4))
    s.add('Corpo', (join(B), blk), None, 60); s.add('Faixas', (join(Y_), yl), None, 60); s.add('Ferrao', (st, mat('ferrao', '#8a2a14', .25, coat=.6)), None, 80); g = E((0, -.180, .085), (.060, .045, .030)); s.bvh = BVHTree.FromPolygons([tuple(p) for p in g[0]], g[1]); s.eyes((.018, -.185, .095), (.45, -1, .75), .0125, 'corpo', angry=True, browc='#120e12', iris='#1a0a08')
    b = {'corpo': ((0, .22, .1), (0, -.18, .09), None)}; t = A([(0, .25, .105), (0, .37, .18), (0, .41, .31), (0, .345, .43), (0, .21, .45), (0, .10, .38)])
    for i in range(5): b[f'cauda{i+1}'] = (t[i], t[i+1], f'cauda{i}' if i else 'corpo')
    for sd, q in (('.L', 1), ('.R', -1)): b['garra' + sd] = ((q*.06, -.17, .085), (q*.18, -.30, .105), 'corpo'); b['pinca' + sd] = ((q*.18, -.30, .105), (q*.17, -.48, .07), 'garra' + sd)
    return s.rig(b, k=6)


def boar():
    s = Bicho('Javali', WD); LF = [(.130, -.17, .30), (.135, -.17, .17), (.135, -.18, .04)]; LT = [(.125, .23, .30), (.135, .21, .18), (.135, .22, .04)]; HC = A([0, -.36, .440]); p = [C([(0, .28, .36), (0, .08, .375), (0, -.14, .40), (0, -.26, .42)], [.135, .170, .185, .160]), E(HC, (.160, .150, .150)), C([HC + A([0, -.09, -.045]), HC + A([0, -.245, -.085])], [.100, .064]), C([HC + A([0, -.08, -.10]), HC + A([0, -.190, -.130])], [.070, .045]), C([(0, .41, .40), (0, .47, .37), (0, .49, .29)], [.020, .014, .020])]
    for q in (1, -1): M = A([q, 1, 1]); p += [C(A(LF)*M, [.082, .060, .052]), C(A(LT)*M, [.095, .064, .052]), E(A([.135, -.19, .035])*M, (.056, .064, .035)), E(A([.135, .21, .035])*M, (.056, .064, .035)), ear(HC + A([q*.110, .030, .100]), .115, .165, 34*q, 4, -12*q, .30)]
    def col(P, N_): x, y, z = P.T; hd = y < HC[1] + .02; i = (z > HC[2] + .13)*sm(.35, .6, -N_[:, 1])*(y < -.25); return lay(P, '#7d4624', (.35*sm(-.1, .9, noise(P, 36)), '#6a391c'), (sm(.2, .7, -N_[:, 2])*(z > .18)*(y > -.3), '#a3683c'), ((y > -.28)*sm(.50, .53, z + .03*np.sin(y*48)), '#33221b'), (i, '#c98157'), ((1 - sm(.16, .18, z))*.5, '#96572c'), (1 - sm(.075, .085, z), '#221815'), ((y > .455)*(z < .36)*1., '#2a1c17'))
    s.skin(p, .0110, col, rough=.7); rnd = np.random.default_rng(2); mn = []
    for t in np.linspace(0, 1, 15):
        y = -.42 + .56*t; h, *_ = s.bvh.ray_cast(Vector((0, y, 1.5)), Vector((0, 0, -1))); L = .120*(1 - .5*t)
        for sx in (-.028, 0, .028): b = A(h) + A([sx, 0, -.020]); mn.append(C([b, b + A([sx*.5, .012, L*.55]), b + A([sx*.8 + rnd.uniform(-.01, .01), .060 + .02*rnd.random(), L*rnd.uniform(.85, 1.1)])], [.026, .022, .004], 4, N=9))
    s.add('Crina', (join(mn), mat('crina', '#2c1d18', .7, kind='cabelo', tile=.10, bump=.7)), None, 70); sn = HC + A([0, -.304, -.090]); s.add('Focinho', (xf(lathe([(.050, -.02), (.066, -.012), (.072, .0), (.068, .012), (.058, .018)], 28, sx=1.12, sy=.88), T(*sn) @ R(90, 'X')), mat('focinho_rosa', '#b06a58', .4, coat=.3)), 'cabeca', 70)
    s.add('Narinas', (join(S2(lambda q: E(sn + A([q*.028, -.016, .004]), (.0135, .008, .020)))), mat('tinta_preta', '#101214', .5)), 'cabeca', 80); s.add('Presas', (both(C([HC + A([.062, -.215, -.130]), HC + A([.088, -.245, -.105]), HC + A([.092, -.250, -.050])], [.015, .012, .002])), mat('presa', '#fbf6e6', .25, coat=.4)), 'cabeca', 80)
    s.line('Boca', [(.85, -1, -.62), (.55, -1.5, -.95), (0, -1.7, -1.0), (-.55, -1.5, -.95), (-.85, -1, -.62)], .0050, '#31140e', o=HC + A([0, -.10, -.045])); s.eyes(HC + A([.065, -.04, .030]), (.45, -1, .10), .034, h=1.15, angry=True, browc='#2c1d18', iris='#2c170b')
    return s.rig(quad_bones(((0, .32, .36), (0, -.24, .42)), [LF, LT], (HC + A([0, .06, 0]), HC + A([0, -.25, -.08])), [(0, .41, .40), (0, .49, .29)]))


def tick():
    s = Bicho('Carrapato', WD); V, F, t = ball((1, 1, 1), 96, 56); V = A(V)*A([.150, .175, .112]); a = np.arctan2(V[:, 0], V[:, 1]); d = 1 + .035*np.cos(a*9)*sm(.02, .09, np.hypot(V[:, 0], V[:, 1])) ; V = V*d[:, None]; V[:, 1] *= 1 - .18*sm(0, .16, -V[:, 1]); V += A([0, .06, .175]); g = (1 - sm(.05, .22, np.abs(np.cos(a*4.5))))*(V[:, 2] > .18); V[:, 2] -= .006*g
    s.painted('Corpo', (V, F, t), lambda P: lay(P, '#b23420', (.4*sm(0, 1, noise(P, 40)), '#962612'), (g*.8, '#5f160c'), ((1 - sm(.140, .165, P[:, 2])), '#5a2a1c'), ((P[:, 1] < -.04)*sm(.20, .22, P[:, 2])*(np.abs(P[:, 0]) < .06)*.8, '#4a1a12')), 'corpo', .3, vmat('casca_brilho2', .32, coat=.5), 80)
    br = mat('pata_carrapato', '#4a2a22', .45, coat=.3, kind='couro', tile=.06, bump=.4); H = A([0, -.145, .160]); hd = [E(H, (.052, .062, .050)), C([H + A([0, -.035, -.015]), H + A([0, -.080, -.050])], [.028, .014])] + [C([H + A([q*.022, -.045, -.010]), H + A([q*.026, -.085, -.040])], [.012, .006]) for q in (1, -1)]; s.add('Cabeca', (join(hd), br), 'cabeca', 70); s.bvh = BVHTree.FromPolygons([tuple(p) for p in hd[0][0]], hd[0][1])
    s.eyes(H + A([.02, -.01, .015]), (.6, -1, .35), .0135, angry=True, browc='#2a120e', iris='#180a08'); L = []
    for q in (1, -1):
        for y, a in ((-.085, -50), (-.020, -14), (.055, 18), (.125, 50)):
            d = A([q*math.cos(math.radians(a)), math.sin(math.radians(a)), 0]); o = A([q*.085, y, .150]); L += [C([o, o + d*.070 + Z*.040], [.022, .020], 4), C([o + d*.070 + Z*.040, o + d*.120 - Z*.015], [.0195, .016], 4), C([o + d*.120 - Z*.015, o + d*.145 - Z*.144], [.0160, .006], 4)]
    s.add('Patas', (join(L), br), 'corpo', 70); s.add('Espinhos', (join([C([A([math.sin(a)*.125, .06 + math.cos(a)*.150, .215]), A([math.sin(a)*.160, .06 + math.cos(a)*.190, .255])], [.010, .002], 3, N=8) for a in (.5, -.5, 1.4, -1.4)]), mat('espinho', '#d05a34', .4)), 'corpo', 70); return s.rig({'corpo': ((0, .18, .17), (0, -.1, .17), None), 'cabeca': ((0, -.1, .165), (0, -.23, .14), 'corpo')})


# ================ riscos
def angry(s, S, u, v, k=1., browc='#4a1a10', moutc='#3a0f0b', teeth=True, tooth2=False):
    """cara brava projetada na superficie"""
    wh, bk, gl, br = [], [], [], []
    for q in (1, -1):
        cx = u + q*.068*k; top = lambda x, q=q: np.minimum(.046*k*rt(x), .020*k + q*x*.018*k); wh.append(band(S, cx, v, .050*k, lambda x: -.044*k*rt(x), top, (.0, .010*k), 17, 9)); bk.append(band(S, cx - q*.014*k, v - .004*k, .020*k, lambda x: -.026*k*rt(x), lambda x, q=q: np.minimum(.026*k*rt(x), .016*k + q*(x*.4 - .3)*.018*k), (.006*k, .0145*k), 13, 7)); gl.append(band(S, cx - q*.014*k + .006*k, v + .004*k, .0055*k, *ell(.0065*k), (.014*k, .0165*k), 7, 5))
        br.append(band(S, cx - q*.004*k, v + .040*k, .062*k, lambda x: -.013*k*np.maximum(1 - x**6, 0)**.5, lambda x: .013*k*np.maximum(1 - x**6, 0)**.5, (.002, .020*k), 15, 7, rot=q*.46))
    mz = v - .105*k; mo = band(S, u, mz, .062*k, lambda x: -.020*k*np.maximum(1 - x**4, 0)**.5 - .020*k*x*x, lambda x: .026*k*np.maximum(1 - x**4, 0)**.5 - .020*k*x*x, (.0, .008*k), 21, 9); s.add('Rosto_Olhos', (join(wh), mat('olho_branco', '#f7f5ef', .2, coat=.5)), 'corpo', 80); s.add('Rosto_Pupilas', (join(bk), mat('olho', '#0b0808', .12, coat=.6)), 'corpo', 80); s.add('Rosto_Brilho', (join(gl), mat('branco_brilho', '#ffffff', .3, emit=.35)), 'corpo', 80)
    s.add('Rosto_Sobrancelhas', (join(br), mat('sobr' + browc, browc, .7)), 'corpo', 80); s.add('Rosto_Boca', (mo, mat('boca' + moutc, moutc, .6)), 'corpo', 80); tt = [band(S, u + a*k, mz + .010*k, .008*k, lambda x: -.009*k*(1 - x*x), lambda x: .006*k + 0*x, (.007*k, .012*k), 7, 5) for a in (-.026, .026)]; s.add('Rosto_Dentes', (join(tt), mat('dentes', '#f6f2ea', .25, coat=.3)), 'corpo', 80)
    s.add('Rosto_Lingua', (band(S, u, mz - .018*k, .030*k, lambda x: -.004*k*rt(x), lambda x: .010*k*rt(x), (.007*k, .012*k), 11, 5), mat('lingua', '#c9403f', .4)), 'corpo', 80)


def fire():
    s = Bicho('Fogo_Florestal', WR); rnd = np.random.default_rng(11); p = [E((0, 0, .235), (.205, .165, .165)), E((0, 0, .31), (.175, .140, .15))]
    for x, y, h, w, l in ((0, .0, .66, .105, .03), (-.095, .01, .55, .085, -.03), (.10, .01, .57, .085, .04), (-.165, .0, .44, .062, -.035), (.170, 0, .45, .062, .035), (-.05, .07, .60, .085, .02), (.055, .08, .62, .085, -.02), (-.045, -.07, .50, .070, -.02), (.05, -.075, .48, .070, .02), (-.20, .02, .34, .045, -.03), (.205, .02, .35, .045, .03)): p.append(C([(x*.8, y, .27), (x*1.05 - l*.5, y, .27 + (h - .27)*.45), (x + l*.6, y, .27 + (h - .27)*.8), (x + l*1.5, y, h)], [w, w*.80, w*.40, .006], 7))
    f = lambda P, N_: (lambda z: lay(P, '#ffd21f', (sm(.30, .50, z)*.9, '#ff8a12'), (sm(.46, .66, z), '#ee3d12'), (.30*sm(0, 1, noise(P, 24)), '#ff9e1a'), ((N_[:, 1] < -.2)*(1 - sm(.14, .20, np.hypot(P[:, 0], (P[:, 2] - .25)*1.1)))*.6, '#ffe24a')))(P[:, 2] + .30*np.abs(P[:, 0]) + .03*noise(P, 30) + .10*np.maximum(P[:, 1], 0))
    s.skin(p, .0088, f, rough=.5, m=vmat('fogo', .5, emit=.75), smooth=3); s.rigid.pop('x', 0); sp = [C([(x, y, z), (x + .006, y, z + h*.5), (x - .004, y, z + h)], [h*.28, h*.22, .002], 4) for x, y, z, h in ((-.22, 0, .57, .050), (.21, 0, .60, .055), (-.27, .02, .47, .035), (.26, -.02, .48, .035), (.10, .02, .72, .035), (-.11, 0, .70, .03), (.30, 0, .38, .025))]
    s.painted('Fagulhas', join(sp), lambda P: lay(P, '#ffb61c', (sm(.55, .72, P[:, 2]), '#f4601a')), 'corpo', .5, vmat('fogo', .5, emit=.75), 80); S = Proj(s.bvh, (0, 0, .265)); s.add('Mascara', (both(band(S, .070, .005, .062, *ell(.060), (-.002, .0045), 21, 9)), mat('mascara_fogo', '#8a2410', .7)), 'corpo', 80); S2_ = S; angry(s, S, 0, .0, 1., '#5a1a0c')
    br = mat('carvao', '#7a2c18', .7, kind='couro', tile=.08, bump=.6); arm = []; hd = []
    for q in (1, -1):
        w = A([q*.285, -.035, .270]); arm.append(C([(q*.185, -.01, .245), (q*.240, -.02, .262), w], [.026, .022, .022])); hd += [E(w + A([q*.020, -.004, .004]), (.034, .026, .032))] + [C([w + A([q*.03, -.004, .004]), w + A([q*(.03 + .052*math.cos(a)), -.010, .004 + .052*math.sin(a)])], [.013, .010], 4) for a in (-.75, -.15, .45, 1.2)]; hd += [E((q*.080, -.030, .030), (.052, .070, .030)), C([(q*.075, 0, .10), (q*.078, -.01, .035)], [.028, .026])]
    s.add('Bracos', (join(arm), mat('braco_fogo', '#f2a818', .5, emit=.4)), 'corpo', 80); s.add('Maos_Pes', (join(hd), br), 'corpo', 70); return s.rig({'corpo': ((0, 0, .1), (0, 0, .34), None), 'chama1': ((0, 0, .34), (0, 0, .50), 'corpo'), 'chama2': ((0, 0, .50), (0, 0, .68), 'chama1')})


def flood():
    s = Bicho('Enxurrada', WR); p = [E((0, 0, .36), (.205, .185, .205)), C([(0, 0, .30), (0, 0, .15), (0, 0, .03)], [.155, .105, .155]), E((0, 0, .025), (.30, .25, .030))]; rnd = np.random.default_rng(4)
    for a, L, h in ((.15, .37, .33), (math.pi - .15, .37, .33), (-.7, .33, .13), (math.pi + .7, .33, .13), (1.0, .32, .24), (math.pi - 1.0, .32, .24)): d = A([math.cos(a), math.sin(a), 0]); p += [C([d*.06 + Z*.06, d*L*.45 + Z*(.05 + h*.25), d*L*.82 + Z*(h*.72), d*L + Z*h], [.075, .058, .044, .036]), E(d*(L + .02) + Z*h, (.046, .040, .038))]
    for a in np.linspace(0, 2*np.pi, 13)[:-1]: r = rnd.uniform(.26, .34); p.append(E((math.cos(a)*r, math.sin(a)*r*.85, .022), (.060, .050, .024)))
    def col(P, N_): x, y, z = P.T; a = np.arctan2(y, x); r = np.hypot(x, y); return lay(P, '#1c7fe0', (sm(.45, .58, z)*.5, '#3aa0f2'), ((1 - sm(.03, .16, z))*.75, '#63c0fa'), ((r > .24)*sm(.05, .30, z)*.9, '#8ed6ff'), (.55*(z < .22)*sm(.2, .8, np.sin(a*15 + z*20)), '#58b8f8'), ((z > .38)*(1 - sm(.0, .10, np.abs(np.sin(a*3.5 + (z - .36)*6))))*.55, '#0f5fb8'))
    s.skin(p, .0105, col, m=vmat('agua_mob', .10, coat=.9), smooth=4); dr = [E((x, y, z), (r, r, r*1.15), N=12, M=8) for x, y, z, r in ((-.06, 0, .625, .030), (.13, 0, .60, .032), (-.20, 0, .555, .026), (.235, 0, .51, .020), (-.30, 0, .46, .032), (.31, 0, .44, .024), (.02, .02, .66, .014), (-.14, 0, .60, .013), (.20, 0, .58, .012), (.37, 0, .40, .014), (-.37, 0, .42, .013))]
    s.painted('Gotas', join(dr), lambda P: lay(P, '#7accff'), 'corpo', .1, vmat('agua_mob', .10, coat=.9), 80); angry(s, Proj(s.bvh, (0, 0, .385)), 0, 0, 1.08, '#0d1626', '#120c12'); return s.rig({'corpo': ((0, 0, .02), (0, 0, .30), None), 'topo': ((0, 0, .30), (0, 0, .55), 'corpo')})


def rock(c, r, seed, n=26, bev=.10, flat=.0):
    """pedra facetada: casco convexo com quinas chanfradas"""
    g = np.random.default_rng(seed); P = unit(g.normal(size=(n, 3)))*g.uniform(.86, 1.06, (n, 1)); bm = bmesh.new()
    for q in P: bm.verts.new(tuple(q))
    h = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(24), verts=bm.verts[:], edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev*.55, segments=2, profile=.6, affect='EDGES', clamp_overlap=True); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.verts.index_update(); V = A([tuple(v.co) for v in bm.verts])*A(r) + A(c); F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); V = [tuple(v) for v in V]; return V, F, boxuv(V, F)


def mrock(h='#9a7c58', n='pedra_marrom'): return mat(n, h, .85, kind='couro', tile=.55, bump=.35, vary=.07)


def landslide():
    s = Bicho('Deslizamento', WR); L = [((0, 0, .29), (.20, .185, .20), 3), ((0, .03, .515), (.195, .16, .125), 12), ((-.215, .05, .36), (.17, .15, .145), 5), ((.205, .06, .34), (.145, .14, .17), 6), ((-.30, .0, .135), (.165, .15, .145), 7), ((.31, .02, .125), (.135, .14, .135), 8), ((0, .20, .22), (.28, .16, .24), 9), ((-.175, -.14, .085), (.125, .11, .10), 10), ((.20, -.14, .065), (.10, .095, .075), 11), ((-.36, -.13, .050), (.085, .075, .060), 13), ((.02, -.215, .045), (.085, .065, .050), 14), ((.37, -.10, .050), (.075, .07, .055), 15), ((-.05, -.27, .022), (.035, .03, .025), 16), ((.14, -.27, .020), (.03, .03, .022), 17)]
    g = [rock(c, r, sd, 22) for c, r, sd in L]; s.add('Pedras', (join(g[1:]), mrock()), None, 28); s.add('Pedra_Rosto', (g[0], mrock()), 'corpo', 28); s.bvh = BVHTree.FromPolygons([tuple(v) for v in g[0][0]], g[0][1]); angry(s, Proj(s.bvh, (0, 0, .315)), 0, 0, .98, '#1f1712', '#2a1511'); return s.rig({'corpo': ((0, 0, 0), (0, 0, .3), None), 'topo': ((0, 0, .45), (0, 0, .65), 'corpo')}, k=8)


BICHOS = [fox, armadillo, bemtevi, lizard, sabia, deer, goat, fish, turtle, butterfly, bee, ladybug, snake, scorpion, boar, tick, fire, flood, landslide]
