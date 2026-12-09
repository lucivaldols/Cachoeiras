"""Estudio: luz de tres pontos, fundo infinito, cameras e render."""
from lib import *


def new():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.system = 'METRIC'
    s.render.engine = 'BLENDER_EEVEE'; s.render.fps = 30
    try: s.view_settings.view_transform = 'Khronos PBR Neutral'
    except TypeError: s.view_settings.view_transform = 'Standard'
    e = s.eevee; e.taa_render_samples = 48
    for k, v in dict(use_raytracing=True, use_shadows=True, shadow_ray_count=2, shadow_step_count=8, use_fast_gi=True).items():
        try: setattr(e, k, v)
        except Exception as x: print('eevee', k, x)
    return s


def studio(bg='#77738a', size=8., k=1.):
    w = bpy.data.worlds.new('Estudio'); bpy.context.scene.world = w
    if not w.node_tree: w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.62, .68, .82, 1); b.inputs[1].default_value = .42
    P = [(y, z) for y, z in ((-size, 0), (size*.35, 0))] + [(size*.35 + 1.5*math.sin(a), 1.5 - 1.5*math.cos(a)) for a in np.linspace(.1, math.pi/2, 10)] + [(size*.35 + 1.5, size)]
    V = [(x, y, z - .0005) for y, z in P for x in (-size*2, size*2)]; F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(P) - 1)]
    fundo = make('Fundo_Infinito', (((V, F, boxuv(V, F))), mat('fundo', bg, .9)), 'Estudio')
    tgt = bpy.data.objects.new('Alvo_Luz', None); tgt.location = (0, 0, 1.0); coll('Estudio').objects.link(tgt); tgt.empty_display_size = .1
    for n, loc, sz, pw, col in (('Luz_Principal', (-2.6, -3.4, 3.5), 2.0, 230, (1, .94, .86)), ('Luz_Preenchimento', (3.4, -2.8, 1.8), 2.6, 75, (.82, .90, 1)), ('Luz_Contorno', (2.3, 2.6, 3.0), 1.2, 200, (1, .93, .82)), ('Luz_Contorno2', (-2.6, 2.4, 2.4), 1.2, 110, (.78, .88, 1))):
        l = bpy.data.lights.new(n, 'AREA'); l.energy = pw*k; l.size = sz; l.color = col; o = bpy.data.objects.new(n, l); o.location = loc; coll('Estudio').objects.link(o)
        c = o.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    return fundo, tgt


def cam(name, loc, at, lens=70, ortho=None):
    c = bpy.data.cameras.new(name); o = bpy.data.objects.new(name, c); coll('Estudio/Cameras').objects.link(o); c.lens = lens; c.clip_start = .02; c.clip_end = 200
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


def shot(c, path, res=(720, 900), samples=None):
    s = bpy.context.scene; s.camera = c; s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 100; s.render.image_settings.file_format = 'PNG'
    if samples: s.eevee.taa_render_samples = samples
    s.render.filepath = path; bpy.ops.render.render(write_still=True)


def sheet(files, out, cols, pad=6):
    """junta imagens do mesmo tamanho"""
    ims = []
    for f in files: i = bpy.data.images.load(f); a = np.empty(len(i.pixels), np.float32); i.pixels.foreach_get(a); ims.append(a.reshape(i.size[1], i.size[0], 4)); bpy.data.images.remove(i)
    h, w = ims[0].shape[:2]; r = -(-len(ims)//cols); S = np.ones((r*(h+pad), cols*(w+pad), 4), np.float32) * .2
    for k, a in enumerate(ims): y = (r - 1 - k//cols)*(h+pad); x = (k % cols)*(w+pad); S[y:y+h, x:x+w] = a
    S[..., 3] = 1; o = bpy.data.images.new('folha', S.shape[1], S.shape[0]); o.pixels.foreach_set(S.ravel()); o.filepath_raw = out; o.file_format = 'PNG'; o.save(); bpy.data.images.remove(o)


def tris(obs): return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs if o.type == 'MESH')
