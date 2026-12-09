"""Animacoes em ciclo, guardadas como faixas NLA (uma por movimento)."""
from elenco import *
S, TAU = math.sin, 2*math.pi


def grava(arm, name, n, f, step=3):
    """f(t 0..1) aplica a pose; grava chaves e vira faixa NLA silenciada"""
    ad = arm.animation_data or arm.animation_data_create(); act = bpy.data.actions.new(f'{arm.name[:-4]}_{name}'); ad.action = act; used = set(); fr = list(range(0, n, step)) + [n]
    for k in fr:
        f(0. if k == n else k/n); bpy.context.view_layer.update()
        for b in arm.pose.bones:
            if b.name.startswith('ik_'): continue
            if any(abs(v) > 1e-5 for v in b.rotation_euler) or b.name in used: used.add(b.name)
    for k in fr:
        f(0. if k == n else k/n)
        for b in arm.pose.bones:
            if b.name in used: b.keyframe_insert('rotation_euler', frame=k + 1)
            if b.name in ('quadril', 'corpo', 'base') or b.name.startswith('topo'): b.keyframe_insert('location', frame=k + 1)
    slot = ad.action_slot; ad.action = None; t = ad.nla_tracks.new(); t.name = name; st = t.strips.new(name, 1, act); 
    if slot and hasattr(st, 'action_slot'): st.action_slot = slot
    t.mute = True; limpa(arm); return act


def limpa(arm):
    for b in arm.pose.bones: b.rotation_euler = (0, 0, 0); b.location = (0, 0, 0)


# ---------------- pessoas
def chao(s):
    """encosta o pe mais baixo no chao"""
    a = s.arm; bpy.context.view_layer.update(); z = []
    for sd, q in (('.L', 1), ('.R', -1)):
        for bn, p in (('pe', (.195, .085, 0)), ('dedos_pe', (.21, -.25, 0)), ('pe', (.205, -.13, 0))): b = a.pose.bones[bn + sd]; v = Vector(s.warp([A(p)*A([q, 1, 1])])[0]); z.append((b.matrix @ b.bone.matrix_local.inverted() @ v).z)
    a.pose.bones['quadril'].location.y -= min(z); bpy.context.view_layer.update()


def mistura(A_, B, k):
    o = {}
    def ex(P): 
        q = {}
        for n, v in P.items():
            if n[-2:] in ('.L', '.R') or n in ('cabeca', 'peito', 'coluna', 'quadril', 'pescoco'): q[n] = v
            else: q[n + '.L'] = v; q[n + '.R'] = v
        return q
    a, b = ex(A_), ex(B)
    for n in {*a, *b}: u, v = a.get(n, (0, 0, 0)), b.get(n, (0, 0, 0)); o[n] = tuple(x + (y - x)*k for x, y in zip(u, v))
    return o


def anda(p, amp=27, knee=46, arm=24, elb=14, lean=2, bend=8):
    o = dict(RELAX); o['peito'] = (lean, 5*S(p), 0); o['quadril'] = (0, -4*S(p), 0); o['cabeca'] = (0, -2*S(p), 0)
    for sd, q in (('.L', p), ('.R', p + math.pi)):
        c = amp*S(q); k = bend + knee*max(0, S(q + 1.35))**1.5 if math.cos(q) > -.25 else bend + knee*max(0, S(q + 1.35))**1.5; o['coxa' + sd] = (c + bend*.5, 0, 0); o['canela' + sd] = (-k, 0, 0); o['pe' + sd] = (.35*(k - c) if math.cos(q) > 0 else max(-14, .25*(k - c)), 0, 0)
        o['braco' + sd] = (-arm*S(q), 0, 5); o['antebraco' + sd] = (elb + .35*arm*max(0, -S(q)), 0, 0)
    return o


def gente(s):
    a = s.arm
    def ap(P): pose(a, P); chao(s)
    grava(a, 'Parado', 60, lambda t: ap({**RELAX, 'peito': (1.6*S(TAU*t), 0, 0), 'cabeca': (-1.2*S(TAU*t - .5), 2*S(TAU*t), 0), 'braco': (1.5*S(TAU*t - .6), 0, 4 + 1.2*S(TAU*t)), 'antebraco': (10 + 2*S(TAU*t - .8), 0, 0)}), 5)
    grava(a, 'Andar', 30, lambda t: ap(anda(TAU*t)), 2); grava(a, 'Correr', 20, lambda t: ap(anda(TAU*t, 42, 78, 46, 70, 9, 16)), 1)
    J = {**POSES['Guia'], 'braco.L': (0, 0, 4), 'antebraco.L': (10, 0, 0), **{k: v for k, v in mistura(RELAX, {}, 0).items() if k.endswith('.L')}}; B = {**RELAX, 'braco': (0, 0, 4), 'antebraco': (10, 0, 0)}
    e = lambda t: float(sm(0, .22, t)*(1 - sm(.78, .99, t)))*(1 + .10*math.exp(-((t - .25)/.05)**2)); grava(a, 'Joinha', 60, lambda t: ap(mistura(B, J, e(t))), 3)
    W = lambda t: {**J, **fist('.R', (4, 5, 4), (-5, 0, 0)), 'braco.R': (0, -82 + 14*S(TAU*3*t), 58), 'antebraco.R': (104, 0, 0), 'mao.R': (0, 0, 10*S(TAU*3*t - .6))}; grava(a, 'Acenar', 60, lambda t: ap(mistura(B, W(t), e(t))), 3)


# ---------------- bichos: rotacao em eixos do mundo
def gira(arm, d, loc=None):
    limpa(arm)
    for n, r in d.items():
        b = arm.pose.bones.get(n)
        if not b: continue
        M = b.bone.matrix_local.to_3x3(); Q = Matrix.Identity(3)
        for ax, v in (r if isinstance(r, list) else zip('XYZ', r)): Q = Matrix.Rotation(math.radians(v), 3, ax) @ Q
        b.rotation_euler = (M.inverted() @ Q @ M).to_euler('XYZ')
    for n, v in (loc or {}).items():
        b = arm.pose.bones.get(n)
        if b: b.location = b.bone.matrix_local.to_3x3().inverted() @ Vector(v)


def bicho(s):
    a = s.arm; B = a.pose.bones; w = lambda t, p=0: S(TAU*t + p); n = s.n; tail = [b.name for b in B if b.name.startswith('cauda') and b.name[-1].isdigit()]
    if 'pata_f.L' in B:
        idle = lambda t: gira(a, {'cabeca': (2.5*w(t), 0, 5*w(t, .6)), 'pescoco': (1.5*w(t, -.5), 0, 0), **{c: (0, 0, 9*w(2*t, -.5*i)) for i, c in enumerate(tail)}}); grava(a, 'Parado', 60, idle, 4)
        k = .55 if n in ('Tatu', 'Tartaruga_de_Agua_Doce', 'Lagarto') else 1; liz = n in ('Lagarto', 'Tartaruga_de_Agua_Doce')
        def walk(t):
            d = {'cabeca': (3*w(2*t), 0, 0), **{c: (0, 0, 8*w(t, -.6*i)) for i, c in enumerate(tail)}}
            for nm, ph in (('f.L', 0), ('t.R', .35), ('f.R', math.pi), ('t.L', math.pi + .35)):
                sw = 24*k*w(t, ph); up = max(0, math.cos(TAU*t + ph)); d['coxa_' + nm] = (-sw, 0, 0) if not liz else (0, 0, (-sw if nm[-1] == 'L' else sw)); d['pata_' + nm] = ((34 if nm[0] == 'f' else 26)*k*up, 0, 0)
            gira(a, d, {'corpo': (0, 0, .006*w(2*t))})
        grava(a, 'Andar', 30, walk, 2)
    elif n in ('Bem_te_vi', 'Sabia'):
        grava(a, 'Parado', 60, lambda t: gira(a, {'cabeca': (6*w(2*t), 0, 16*w(t)), 'cauda': (5*w(3*t), 0, 0)}), 3)
        grava(a, 'Voar', 12, lambda t: gira(a, {'corpo': (28, 0, 0), 'cabeca': (-24, 0, 0), 'cauda': (-10 + 4*w(t), 0, 0), 'asa.L': [('Y', -82), ('X', 22 + 38*w(t)), ('Z', -72)], 'asa.R': [('Y', 82), ('X', 22 + 38*w(t)), ('Z', 72)], 'perna.L': (62, 0, 0), 'perna.R': (62, 0, 0)}, {'corpo': (0, 0, .015*w(t, 1.5))}), 1)
    elif 'asa.L' in B:
        f = n == 'Abelha'; grava(a, 'Voar', 6 if f else 16, (lambda t: gira(a, {'asa.L': (0, 26*w(t), 0), 'asa.R': (0, -26*w(t), 0)}, {'corpo': (0, 0, .004*w(t))})) if f else (lambda t: gira(a, {'asa.L': (0, 0, 20 + 38*w(t)), 'asa.R': (0, 0, -20 - 38*w(t))}, {'corpo': (0, 0, .015*w(t, 1.6))})), 1)
    elif n == 'Peixe_Nativo': grava(a, 'Nadar', 24, lambda t: gira(a, {'corpo': (0, 0, 4*w(t)), 'cabeca': (0, 0, 5*w(t, .8)), 'cauda0': (0, 0, 15*w(t, -.8)), 'cauda': (0, 0, 22*w(t, -1.6))}), 2)
    elif n == 'Cobra':
        grava(a, 'Parado', 50, lambda t: gira(a, {**{f'pescoco{i}': (0, 4*w(t, -.6*i), 0) for i in range(1, 5)}, 'cabeca': (3*w(2*t), 0, 6*w(t, -2.5))}), 3)
        b = lambda t: float(sm(.25, .40, t)*(1 - sm(.48, .85, t))) - .45*float(sm(0, .2, t)*(1 - sm(.25, .38, t))); grava(a, 'Bote', 30, lambda t: gira(a, {**{f'pescoco{i}': (13*b(t), 0, 0) for i in range(1, 5)}, 'cabeca': (-20*b(t), 0, 0)}), 1)
    elif n == 'Escorpiao':
        grava(a, 'Parado', 50, lambda t: gira(a, {**{c: (3*w(t, -.5*i), 2*w(t), 0) for i, c in enumerate(tail)}, 'garra.L': (0, 0, 5*w(t)), 'garra.R': (0, 0, -5*w(t, .7)), 'pinca.L': (0, 0, 7*w(2*t)), 'pinca.R': (0, 0, -7*w(2*t, .9))}), 3)
        b = lambda t: float(sm(.25, .38, t)*(1 - sm(.46, .85, t))) - .4*float(sm(0, .2, t)*(1 - sm(.25, .36, t))); grava(a, 'Ferroar', 30, lambda t: gira(a, {c: (k*b(t), 0, 0) for c, k in zip(tail, (24, 20, 12, -8, -14))}), 1)
    elif n in ('Fogo_Florestal', 'Enxurrada', 'Deslizamento'):
        k = .35 if n == 'Deslizamento' else 1; grava(a, 'Parado', 40, lambda t: gira(a, {'corpo': (0, 3*k*w(t), 0), 'topo': (0, 4*k*w(t, -.8), 0), 'chama1': (0, 9*w(t, -.9), 0), 'chama2': (0, 15*w(2*t, -1.6), 0)}), 2)
    else: grava(a, 'Parado', 40, lambda t: gira(a, {'corpo': (1.5*w(t), 0, 2*w(t, 1)), 'cabeca': (4*w(2*t), 0, 6*w(t))}, {'corpo': (0, 0, .003*w(2*t))}), 3)
    limpa(a)
