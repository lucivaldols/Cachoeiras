import sys,os,traceback,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from estudio import *; new(); from cenarios import *
studio(); fs=[]; os.makedirs(D+'/v/c',exist_ok=True); bpy.data.objects['Alvo_Luz'].location=(0,0,.6); c=cam('C',(0,-3,1),(0,0,0),62); only=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for n,f in CENARIOS:
    if only and n not in only: continue
    t=time.time()
    try: e,obs=cena(n,f())
    except Exception: traceback.print_exc(); print('FALHOU',n); continue
    P=np.concatenate([A([tuple(v.co) for v in o.data.vertices]) for o in obs]); lo,hi=P.min(0),P.max(0); k=2.2/np.linalg.norm(hi-lo); ce=(lo+hi)/2*k; e.scale=(k,)*3; e.location=(-ce[0],-ce[1],0); d=unit((.5,-1,.3))*4
    c.location=d+A([0,0,ce[2]]); c.rotation_euler=(Vector((0,0,ce[2]))-c.location).to_track_quat('-Z','Y').to_euler(); p=f'{D}/v/c/{n}.png'; shot(c,p,(620,620),20); fs.append(p)
    print(n,np.round(hi-lo,2),tris(obs),round(time.time()-t,1),flush=True)
    for o in obs: o.hide_render=True; o.hide_viewport=True
sheet(fs,D+'/v/cen.png',min(4,len(fs)))
