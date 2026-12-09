"""Um GLB leve por objeto, a partir do .blend, com conferencia por reimportacao."""
import bpy,os,sys,json,struct; D=os.path.dirname(os.path.abspath(__file__)); O=os.path.abspath(D+'/../Caca_as_Cachoeiras'); bpy.ops.wm.open_mainfile(filepath=O+'/Caca_as_Cachoeiras.blend'); G=O+'/jogo_glb'; R={}
tri=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
for m in bpy.data.materials:   # glTF nao aceita emissao por cor de vertice: troca por cor fixa
    b=next((n for n in (m.node_tree.nodes if m.node_tree else []) if n.type=='BSDF_PRINCIPLED'),None)
    if b and b.inputs['Emission Color'].is_linked:
        m.node_tree.links.remove(b.inputs['Emission Color'].links[0]); f=m.name=='fogo'; b.inputs['Emission Color'].default_value=(1,.22,.01,1) if f else (.05,.25,.6,1); b.inputs['Emission Strength'].default_value=.45 if f else .06; print('emissao fixa',m.name)
roots=[o for o in bpy.data.objects if o.parent is None and o.type in('ARMATURE','EMPTY') and o.name!='Alvo_Luz']
for r in roots:
    ch=[o for o in r.children_recursive if o.type=='MESH']; top=next(c.name for c in bpy.context.scene.collection.children if r.name in c.all_objects); pes=top=='Personagens'; n=r.name.replace('_Rig',''); antes=sum(map(tri,ch))
    use=[o for o in ch if 'Costura' not in o.name and not (n=='Guia' and '_Cajado' in o.name)]; r.location=(0,0,0); alvo=26000 if pes else 22000 if top=='Cenarios' else 9000 if r.type=='ARMATURE' else 5000
    if r.type=='ARMATURE':
        for b in r.pose.bones: b.rotation_euler=(0,0,0); b.location=(0,0,0)
    fixo=[o for o in use if o.data.shape_keys or 'olha' in o.name or 'Planta' in o.name or tri(o)<250]; mv=[o for o in use if o not in fixo]; k=max(.06,min(1,(alvo-sum(map(tri,fixo)))/max(1,sum(map(tri,mv)))))
    for o in mv:
        if k<.98:
            m=o.modifiers.new('dec','DECIMATE'); m.ratio=k; m.use_collapse_triangulate=True; bpy.context.view_layer.objects.active=o
            with bpy.context.temp_override(object=o,active_object=o): bpy.ops.object.modifier_move_to_index(modifier='dec',index=0); bpy.ops.object.modifier_apply(modifier='dec')
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in [r]+use: o.select_set(True)
    if r.animation_data:
        for t in r.animation_data.nla_tracks: t.mute=False
    p=f'{G}/{top}'; os.makedirs(p,exist_ok=True); f=f'{p}/{n}.glb'
    bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_animations=r.type=='ARMATURE',export_animation_mode='NLA_TRACKS',export_morph=True,export_image_format='JPEG',export_jpeg_quality=85,export_def_bones=False,export_yup=True)
    if r.animation_data:
        for t in r.animation_data.nla_tracks: t.mute=True
    R[f]=(n,antes,sum(map(tri,use)))
tot=0
for f,(n,a,b) in R.items():
    d=open(f,'rb').read(); L=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+L]); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); ms=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Icos')]; tot+=len(d)
    cor=any('COLOR_0' in p['attributes'] for m in j['meshes'] for p in m['primitives']); print(f"{n}: {a}->{b} tri, {len(d)/1e6:.1f}MB, reimp {sum(map(tri,ms))}, anim {[x['name'] for x in j.get('animations',[])]}, morph {max((len(m['primitives'][0].get('targets',[])) for m in j['meshes']),default=0)}, cor {cor}",flush=True)
print('ARQUIVOS',len(R),round(tot/1e6),'MB')
