"""Roda DENTRO do Blender (fundo) com o Vila_Itaitu.blend. Assa a cor de cada material da vila (procedural ou não)
num quadrado de 2 x 2 m e junta tudo num atlas. O .blend não é regravado.
Grava guia/v/vila3d_atlas.npy e guia/v/vila3d_atlas.json (material -> quadro do atlas, cor média, tem imagem própria).
Uso: blender -b Vila_Itaitu.blend --python-exit-code 1 -P vila3d_texturas.py -- pasta_saida"""
import bpy, sys, os, json, numpy as np

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v')
TAM = 128; COL = 32                                       # quadro de 128 px = 2 m (1,6 cm por pixel); 32 quadros por linha
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.device = 'CPU'
sc.render.bake.use_pass_direct = False; sc.render.bake.use_pass_indirect = False; sc.render.bake.use_pass_color = True; sc.render.bake.margin = 0
for o in list(sc.objects):
    o.hide_render = True
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0)); pl = bpy.context.active_object; pl.hide_render = False
im = bpy.data.images.new('assar', TAM, TAM, alpha=False, float_buffer=False)
usados = sorted({s.material.name for o in bpy.data.objects if o.type in ('MESH', 'CURVE', 'FONT') for s in o.material_slots if s.material})
mats = [bpy.data.materials[n] for n in usados]
lin = (len(mats) + 1 + COL - 1) // COL
atlas = np.zeros((lin * TAM, COL * TAM, 3), np.float32); info = {}
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
for k, m in enumerate(mats, start=1):                     # quadro 0 fica livre (cor do vértice)
    imagem = any(n.type == 'TEX_IMAGE' and n.image for n in m.node_tree.nodes) if m.node_tree else False
    pl.data.materials.clear(); pl.data.materials.append(m); px = None
    if m.node_tree:
        no = m.node_tree.nodes.new('ShaderNodeTexImage'); no.image = im; m.node_tree.nodes.active = no
        try:
            bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True)
            px = np.array(im.pixels[:], np.float32).reshape(TAM, TAM, 4)[::-1, :, :3]   # Blender guarda de baixo para cima
        except RuntimeError as e:
            print('falhou', m.name, e)
        m.node_tree.nodes.remove(no)
    if px is None or px.max() < 1e-4:                   # a imagem de 8 bits já guarda em sRGB; só a cor de reserva é linear
        px = np.broadcast_to(srgb(np.array(m.diffuse_color[:3], np.float32)), (TAM, TAM, 3))
    r, c = divmod(k, COL); atlas[r * TAM:(r + 1) * TAM, c * TAM:(c + 1) * TAM] = px
    info[m.name] = dict(q=k, cor=[round(float(x), 4) for x in px.reshape(-1, 3).mean(0)], imagem=imagem)
    if k % 50 == 0: print('vila3d_texturas:', k, 'de', len(mats))
np.save(os.path.join(OUT, 'vila3d_atlas.npy'), (atlas * 255).clip(0, 255).astype(np.uint8))   # o vila3d.py grava o PNG
json.dump(dict(tam=TAM, colunas=COL, linhas=lin, metros=2.0, materiais=info), open(os.path.join(OUT, 'vila3d_atlas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('vila3d_texturas: atlas', atlas.shape, len(info), 'materiais')
