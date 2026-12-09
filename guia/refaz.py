import sys,os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from estudio import *; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(D+'/../Caca_as_Cachoeiras/Caca_as_Cachoeiras.blend')); bpy.data.objects['Alvo_Luz'].location.z=.5
for o in bpy.data.objects:
    if o.type=='MESH' and o.name!='Fundo_Infinito': o.hide_render=True
c=cam('R',(0,-4,1),(0,0,0),62)
for rn,out,d,k0 in (('Tatu_Rig','Tatu',(.8,-1,.32),2.0),('Item_Lanterna','Lanterna',(.75,-1,.4),1.3),('Lagarto_Rig','Lagarto',(1,-.75,.34),1.75)):
    r=bpy.data.objects[rn]; ms=[o for o in r.children_recursive if o.type=='MESH']; V=np.concatenate([A([tuple(v.co) for v in o.data.vertices]) for o in ms]); k=k0/(V.max(0)-V.min(0)).max()*1.25; lo,hi=V.min(0)*k,V.max(0)*k; r.scale=(k,)*3; r.location=(-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,0); d=unit(d); t=A([0,0,(hi[2]+lo[2])/2-.08]); c.location=t+d*4.6; c.rotation_euler=Vector(-d).to_track_quat('-Z','Y').to_euler()
    for o in ms: o.hide_render=False
    shot(c,f'{D}/p/{out}.png',(700,700),48)
    for o in ms: o.hide_render=True
