"""Roda DENTRO do Blender (fundo) com o Vila_Itaitu.blend aberto. Tira da vila 3D, SEM simplificar (com chanfros,
espessuras e letreiros como estão), o que o jogo precisa: triângulos com o material de cada um, UV, o chão da vila
(Terreno, com as cores do MapBiomas) perto das casas, a posição das árvores e o relevo numa grade.
O .blend não é regravado. Grava guia/v/vila3d_blender.npz. Coordenadas do BLENDER (x leste, y norte, z alto).
Uso: blender -b Vila_Itaitu.blend --python-exit-code 1 -P vila3d_blender.py -- saida.npz"""
import bpy, bmesh, sys, os, re, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SAIDA = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v', 'vila3d_blender.npz')
COLECOES = ['Casas', 'Praca', 'Detalhes', 'Igreja', 'Torre', 'Telhado', 'Paredes', 'Janelas e porta', 'Rua e calcada',
            'Ruas e chao', 'Cortes', 'A fotografar', 'Vizinho']
CHAO = {'Ruas e chao', 'Rua e calcada'}
PISO_PRACA = re.compile(r'^(Praca da Matriz|Parquinho|Caminho|Terraco)', re.I)   # canteiro não é piso: NPC não fica dentro
SEM_COLISAO = re.compile(r'Fio|Folha|Flor|Planta|Arbust|Vidro|Vitral|Lampi|Desenho|Pintura|Letreiro|Letras|Moldura|Fresta|Medidor|Antena|Haste|Cortina|Grama|Capim|Sino|Alca|Calha|Cobogo|forro', re.I)
FOLGA = 200.0                     # o chão do Blender entra até 200 m além das construções


def visivel(o):
    if o.hide_render or o.hide_get():
        return False
    return not any(c.hide_render for c in o.users_collection)


dg = bpy.context.evaluated_depsgraph_get()
NOMES = []; IDM = {}
def idm(m):
    n = m.name if m else ''
    if n not in IDM: IDM[n] = len(NOMES); NOMES.append(n)
    return IDM[n]

P, N, UV, M_, F, O, DIM, CA = [], [], [], [], [], [], [], []
visto = set(); ncol = {}; ONOMES = []
def junta(o, me, sinal, dim, uso=False, dz=0.0):
    me.calc_loop_triangles(); nt = len(me.loop_triangles)
    if not nt: return 0
    Mw = o.matrix_world; R = np.array(Mw.to_3x3().inverted().transposed())
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) @ np.array(Mw.to_3x3()).T + np.array(Mw.translation); co[:, 2] += dz
    lv = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('vertices', lv)
    ll = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('loops', ll)
    lm = np.empty(nt, np.int32); me.loop_triangles.foreach_get('material_index', lm)
    ln = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get('vector', ln)
    ln = ln.reshape(-1, 3) @ R.T; ln /= np.linalg.norm(ln, axis=1, keepdims=True) + 1e-9
    uv = np.zeros((len(me.loops), 2))
    if me.uv_layers.active:
        u = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', u); uv = u.reshape(-1, 2)
    slots = [idm(s.material) for s in o.material_slots] or [idm(None)]
    ids = np.array(slots)[np.clip(lm, 0, len(slots) - 1)]
    ca = np.zeros((len(ll), 3))
    if uso:                                                 # as cores do MapBiomas do chão (média de uso_a e uso_b)
        cs = []
        for nm in ('uso_a', 'uso_b'):
            a = me.color_attributes.get(nm)
            if a is None: continue
            v = np.empty(len(a.data) * 4); a.data.foreach_get('color', v); v = v.reshape(-1, 4)[:, :3]
            cs.append(v[lv] if a.domain == 'POINT' else v[ll])
        if cs: ca = np.mean(cs, 0)
    P.append(co[lv].astype(np.float32)); N.append(ln[ll].astype(np.float32)); UV.append(uv[ll].astype(np.float32)); CA.append(ca.astype(np.float32))
    ONOMES.append(o.name); M_.append(ids.astype(np.int16)); F.append(np.full(nt, sinal, np.uint8)); O.append(np.full(nt, len(ONOMES) - 1, np.int32)); DIM.append(np.full(nt, min(dim, 999.0), np.float16))
    return nt

ter = bpy.data.objects['Terreno']; te = ter.evaluated_get(dg); tm = te.to_mesh()
bm = bmesh.new(); bm.from_mesh(tm); bm.transform(ter.matrix_world); arvore = BVHTree.FromBMesh(bm)
def chao_em(x, y):
    h = arvore.ray_cast(Vector((x, y, 3000.0)), Vector((0, 0, -1)))
    return h[0].z if h[0] is not None else None
enterrados = []
# a coleção Torre (torre e postes) ficou 41,7 m abaixo do chão no .blend. Peças a menos de 3 m uma da outra (os gomos da torre)
# sobem juntas, pela base mais baixa do grupo; cada poste fica no seu chão.
DZ = {}
_bur = []
for o in (bpy.data.collections['Torre'].all_objects if 'Torre' in bpy.data.collections else []):
    if o.type not in ('MESH', 'CURVE') or not visivel(o): continue
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; cx_, cy_ = sum(v.x for v in bb) / 8, sum(v.y for v in bb) / 8; zc_ = chao_em(cx_, cy_)
    if zc_ is not None and max(v.z for v in bb) < zc_ - 0.5: _bur.append([o.name, cx_, cy_, min(v.z for v in bb), zc_])
grp = list(range(len(_bur)))
def raiz(i):
    while grp[i] != i: i = grp[i]
    return i
for i in range(len(_bur)):
    for j in range(i):
        if math.hypot(_bur[i][1] - _bur[j][1], _bur[i][2] - _bur[j][2]) < 3: grp[raiz(i)] = raiz(j)
for g in set(raiz(i) for i in range(len(_bur))):
    mem = [b for i, b in enumerate(_bur) if raiz(i) == g]
    dz_ = min(b[4] for b in mem) - min(b[3] for b in mem) - 0.3
    for b in mem: DZ[b[0]] = dz_
for cn in COLECOES:
    col = bpy.data.collections.get(cn)
    if not col: continue
    for o in col.all_objects:
        if o.type not in ('MESH', 'CURVE', 'FONT') or o.name == 'Terreno' or not visivel(o) or o.name in visto: continue
        visto.add(o.name); oe = o.evaluated_get(dg)
        try: me = oe.to_mesh()
        except RuntimeError: continue
        if me is None or not me.polygons:
            oe.to_mesh_clear(); continue
        chao = cn in CHAO or (cn == 'Praca' and PISO_PRACA.match(o.name))
        d = max(o.dimensions)
        colide = (chao or (d >= 0.6 and not SEM_COLISAO.search(o.name))) and o.type != 'FONT'
        # a coleção Torre (torre e postes) ficou 41,7 m abaixo do chão no .blend: assenta a base no chão
        dz = DZ.get(o.name, 0.0)
        if dz: enterrados.append(o.name)
        ncol[cn] = ncol.get(cn, 0) + junta(o, me, (1 if chao else 0) | (2 if colide else 0), d, dz=dz)
        oe.to_mesh_clear()
Pc = np.concatenate(P); bx0, bx1, by0, by1 = Pc[:, 0].min() - FOLGA, Pc[:, 0].max() + FOLGA, Pc[:, 1].min() - FOLGA, Pc[:, 1].max() + FOLGA
# chão do Blender (só a parte perto da vila; o vila3d.py recorta de novo pela máscara)
print('vila3d: enterrados no .blend, postos no chão:', len(enterrados), enterrados[:6])
cp = tm.copy(); bm2 = bmesh.new(); bm2.from_mesh(cp); bm2.faces.ensure_lookup_table(); Mt = ter.matrix_world
fora = [f for f in bm2.faces if not (bx0 < (Mt @ f.calc_center_median()).x < bx1 and by0 < (Mt @ f.calc_center_median()).y < by1)]
bmesh.ops.delete(bm2, geom=fora, context='FACES'); bm2.to_mesh(cp); bm2.free()
visto.add('Terreno'); ncol['Terreno'] = junta(ter, cp, 4 | 2, 999.0, uso=True)
te.to_mesh_clear()
P = np.concatenate(P); N = np.concatenate(N); UV = np.concatenate(UV); CA = np.concatenate(CA); M_ = np.concatenate(M_); F = np.concatenate(F); O = np.concatenate(O); DIM = np.concatenate(DIM)
print('vila3d: triângulos por coleção', ncol, 'total', len(F))

arv = []
for o in bpy.data.collections['Arvores'].all_objects:
    if o.name.startswith('Copa') and visivel(o):
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        arv.append((sum(v.x for v in bb) / 8, sum(v.y for v in bb) / 8, max(v.z for v in bb), max(o.dimensions.x, o.dimensions.y) / 2,
                    1 if 'claras' in (o.active_material.name if o.active_material else '') else 0))
arv = np.array(arv, np.float32)
x0, x1, y0, y1 = Pc[:, 0].min() - 120, Pc[:, 0].max() + 120, Pc[:, 1].min() - 120, Pc[:, 1].max() + 120
xs = np.arange(math.floor(x0), math.ceil(x1) + 1, 1.0); ys = np.arange(math.floor(y0), math.ceil(y1) + 1, 1.0)
H = np.full((len(ys), len(xs)), np.nan, np.float32); baixo = Vector((0, 0, -1))
for j, y in enumerate(ys):
    for i, x in enumerate(xs):
        h = arvore.ray_cast(Vector((x, y, 3000.0)), baixo)
        if h[0] is not None: H[j, i] = h[0].z
print('vila3d: relevo', H.shape, 'vazios', int(np.isnan(H).sum()))
os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
np.savez_compressed(SAIDA, P=P, N=N, UV=UV, CA=CA, M=M_, F=F, O=O, DIM=DIM, nomes=np.array(NOMES), onomes=np.array(ONOMES), arv=arv, H=H, hx=xs.astype(np.float32), hy=ys.astype(np.float32))
print('vila3d: gravado', SAIDA)
