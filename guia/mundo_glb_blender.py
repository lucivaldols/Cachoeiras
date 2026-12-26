# blender -b Vila_Itaitu.blend -P mundo_glb_blender.py -- <saida.npz> <minimapa.png>
# Mede o chão real do Blender numa grade de 4 m (coordenadas do jogo: x = x do Blender, z = -y do Blender), o nível da água
# (poços e riachos das cachoeiras) e onde é calçamento; e tira a foto de cima para o minimapa.
import bpy, sys, numpy as np, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; SAI, MINI = a[0], a[1]
OX, OZ, PASSO, NX, NZ = -2600.0, -3300.0, 4.0, 901, 1801      # das Arapongas (z 3469) ao Piancó (z -2651)
dg = bpy.context.evaluated_depsgraph_get()
def junta(objs):
    V, F = [], []
    for o in objs:
        me = o.evaluated_get(dg).to_mesh(); W = o.matrix_world; b = len(V)
        V += [W @ v.co for v in me.vertices]; F += [[b + i for i in p.vertices] for p in me.polygons]
        o.evaluated_get(dg).to_mesh_clear()
    return BVHTree.FromPolygons(V, F) if F else None
def colecao(n): return bpy.data.collections[n].all_objects if n in bpy.data.collections else []
PRACA = ('Praca da Matriz', 'Parquinho', 'Caminho', 'Canteiro')
pav = [o for n in ('ROADS', 'SIDEWALKS') for o in colecao(n) if o.type == 'MESH'] + [o for o in colecao('Praca') if o.type == 'MESH' and o.name.startswith(PRACA)]
chao = [bpy.data.objects['Terreno']] + pav + [o for o in colecao('TRAILS') if o.type == 'MESH']
# 23/12: tirado (criava picos de 30 m na grade de 4 m; pedra e paredão têm colisão exata pelo GLB)
# chao += [o for o in colecao('ROCKS') if o.type == 'MESH'] + [o for o in colecao('WATERFALLS (quedas)') if o.type == 'MESH' and o.name.endswith('paredao')]   # sem isso havia vão no paredão
agua = [o for o in colecao('RIVERS') if o.type == 'MESH']
print('chao %d pecas, calcamento %d, agua %d' % (len(chao), len(pav), len(agua)))
B, BP, BA = junta(chao), junta(pav), junta(agua)
BT = junta([o for o in colecao('TRAILS') if o.type == 'MESH'])
BC = junta([o for n in ('BUILDINGS', 'VEGETATION') for o in colecao(n) if o.type == 'MESH'])
T = np.zeros((NZ, NX), np.uint8); C = np.zeros((NZ, NX), np.uint8)
H = np.full((NZ, NX), np.nan, np.float32); W = np.full((NZ, NX), -999.0, np.float32); P = np.zeros((NZ, NX), np.uint8)
D = Vector((0, 0, -1))
for j in range(NZ):
    by = -(OZ + j * PASSO)
    for i in range(NX):
        o = Vector((OX + i * PASSO, by, 3000.0))
        h = B.ray_cast(o, D)[0]
        if h: H[j, i] = h.z
        if BP and BP.ray_cast(o, D)[0]: P[j, i] = 1
        if BT and BT.ray_cast(o, D)[0]: T[j, i] = 1
        if BC and BC.ray_cast(o, D)[0]: C[j, i] = 1
        if BA:
            w = BA.ray_cast(o, D)[0]
            if w: W[j, i] = w.z
# grade fina da vila (0,5 m) só para a colisão: chão + ruas + calçadas + praça, medido de cima
FO, FP, FN = -400.0, 0.5, 1601
F = np.zeros((FN, FN), np.float32)
for j in range(FN):
    by = -(FO + j * FP)
    for i in range(FN):
        h = B.ray_cast(Vector((FO + i * FP, by, 3000.0)), D)[0]
        F[j, i] = h.z if h else np.nan
F[np.isnan(F)] = np.nanmin(F); print('grade fina da vila: %d x %d de %.1f m' % (FN, FN, FP))
# 23/12: o que é rua e o que é calçada na vila (grade de 1 m), para tirar placa do meio da rua
BRUA = junta([o for o in colecao('ROADS') if o.type == 'MESH'] + [o for o in colecao('TRAILS') if o.type == 'MESH' and o.name.startswith('Trilhas e estradas')])
BCAL = junta([o for o in colecao('SIDEWALKS') if o.type == 'MESH'])
RN = 801; R = np.zeros((RN, RN), np.uint8)
for j in range(RN):
    by = -(FO + j)
    for i in range(RN):
        o_ = Vector((FO + i, by, 3000.0)); t = B.ray_cast(o_, D)[0]
        if t is None: continue
        r = BRUA.ray_cast(o_, D)[0] if BRUA else None; c = BCAL.ray_cast(o_, D)[0] if BCAL else None
        if c is not None and abs(c.z - t.z) < .05: R[j, i] = 2
        elif r is not None and abs(r.z - t.z) < .05: R[j, i] = 1
print('rua %d m2, calcada %d m2' % ((R == 1).sum(), (R == 2).sum()))
falta = np.isnan(H); print('sem chao: %d pontos' % falta.sum())
H[falta] = np.nanmin(H)
np.savez_compressed(SAI, H=H, W=W, P=P, T=T, C=C, F=F, R=R, FO=FO, FP=FP, OX=OX, OZ=OZ, PASSO=PASSO)
# minimapa: câmera ortográfica de cima cobrindo a grade inteira (meio pixel por metro)
sc = bpy.context.scene
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = e; break
    except TypeError: pass
cd = bpy.data.cameras.new('mini'); cd.type = 'ORTHO'; cd.ortho_scale = (NZ - 1) * PASSO; cd.clip_end = 6000
cam = bpy.data.objects.new('mini', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (OX + (NX - 1) * PASSO / 2, -(OZ + (NZ - 1) * PASSO / 2), 2500); cam.rotation_euler = (0, 0, 0)
sc.render.resolution_x, sc.render.resolution_y = int((NX - 1) * PASSO / 2), int((NZ - 1) * PASSO / 2); sc.render.resolution_percentage = 100
for c in ('COLLISIONS',):
    if c in bpy.data.collections: bpy.data.collections[c].hide_render = True
sc.render.filepath = MINI; bpy.ops.render.render(write_still=True)
print('trilha %d pontos, construcao/vegetacao %d' % (T.sum(), C.sum())); print('OK', SAI, MINI)
