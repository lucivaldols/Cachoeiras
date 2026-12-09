import sys,os,traceback; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from estudio import *; new(); from itens import *
studio(); fs=[]; os.makedirs(D+'/v/i',exist_ok=True); bpy.data.objects['Alvo_Luz'].location=(0,0,.3)
c=cam('C',(0,-3,1),(0,0,0),60); only=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for n,f in ITENS+INTER:
    if only and n not in only: continue
    try: e=asset(n,f(),'Itens')
    except Exception: traceback.print_exc(); continue
    P=np.concatenate([A([tuple(v.co) for v in o.data.vertices]) for o in e.children]); lo,hi=P.min(0),P.max(0); k=1.6/np.linalg.norm(hi-lo); e.scale=(k,)*3; ce=(lo+hi)/2*k
    e.location=(-ce[0],-ce[1],0); d=A([-.45,-1,.42]); d=unit(d)*4.3; c.location=d+A([0,0,ce[2]]); c.rotation_euler=(Vector((0,0,ce[2]))-c.location).to_track_quat('-Z','Y').to_euler()
    f=f'{D}/v/i/{n}.png'; shot(c,f,(440,440),16); fs.append(f); print(n,np.round(hi-lo,3),tris(e.children))
    for o in list(e.children): bpy.data.objects.remove(o)
sheet(fs,D+'/v/itens.png',min(6,len(fs)))
