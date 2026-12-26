# Blender -b: onde duas peças de rua/calçada/trilha ficam uma em cima da outra (a "rua dentro da rua").
import bpy, sys, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get()
def col(o): return {c.name for c in o.users_collection}
ob = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.hide_render and (col(o) & {'ROADS', 'SIDEWALKS', 'TRAILS', 'Trilhas e estradas'} or o.name.startswith(('Praca da Matriz', 'Caminho')))]
print('pecas de chao:', len(ob))
arv = []
for o in ob:
    e = o.evaluated_get(dg); m = e.to_mesh(); mw = o.matrix_world
    arv.append((o.name, sorted(col(o))[0], BVHTree.FromPolygons([mw @ v.co for v in m.vertices], [p.vertices[:] for p in m.polygons]))); e.to_mesh_clear()
par = collections.Counter(); ex = {}
for x in range(-400, 401, 2):
    for y in range(-400, 401, 2):
        hits = []
        for n, c, t in arv:
            h = t.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1)))
            if h[0]: hits.append((h[0].z, n, c))
        if len(hits) > 1:
            hits.sort(reverse=True); k = (hits[0][1], hits[1][1]); par[k] += 4; ex.setdefault(k, (x, -y, round(hits[0][0] - hits[1][0], 2)))
for k, v in par.most_common(40): print(f'{v:6d} m2 | {k[0]}  SOBRE  {k[1]} | jogo (x,z) {ex[k][:2]} dif {ex[k][2]} m')
