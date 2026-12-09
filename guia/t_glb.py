import sys,os,glob; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from estudio import *; new(); studio(); c=cam('C',(0,-6.2,1.05),(0,0,.95),88); fs=[]; B=os.path.abspath(D+'/../Caca_as_Cachoeiras/jogo_glb'); sc=bpy.context.scene; os.makedirs(D+'/v/g',exist_ok=True)
for n,an,fr in (('Fogo_Florestal','Parado',8),('Cachoeira',0,1),('Enxurrada','Parado',8)):
    f=glob.glob(f'{B}/*/{n}.glb')[0]; a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); nw=[o for o in bpy.data.objects if o not in a]; r=next(o for o in nw if o.parent is None and o.type in('ARMATURE','EMPTY')); ms=[o for o in nw if o.type=='MESH' and not o.name.startswith('Icos')]
    for o in nw:
        if o.name.startswith('Icos'): o.hide_render=True
    if an:
        ad=r.animation_data; ad.action=None
        for t in ad.nla_tracks: t.mute=not t.name.startswith(an)
        print(n,[(t.name,t.mute) for t in ad.nla_tracks])
    sc.frame_set(fr); bpy.context.view_layer.update(); P=A([tuple(o.matrix_world@Vector(b)) for o in ms for b in o.bound_box]); k=1.75/(P.max(0)-P.min(0)).max(); r.scale=r.scale*k; r.rotation_mode='XYZ'; r.rotation_euler.z=math.radians(-35 if len(ms)>25 else 45 if an and n!='Fogo_Florestal' else 0)
    p=f'{D}/v/g/{n}.png'; shot(c,p,(460,560),16); fs.append(p)
    for o in nw: o.hide_render=True
sheet(fs,D+'/v/glb.png',6)
