import sys,os,traceback,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from estudio import *; new(); from bichos import *
studio(); fs=[]; os.makedirs(D+'/v/b',exist_ok=True); bpy.data.objects['Alvo_Luz'].location=(0,0,.4); c=cam('C',(0,-3,1),(0,0,0),62); only=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for f in BICHOS:
    if only and f.__name__ not in only: continue
    t=time.time()
    try: s=f()
    except Exception: traceback.print_exc(); print('FALHOU',f.__name__); continue
    P=np.concatenate([A([tuple(v.co) for v in o.data.vertices]) for o in s.obs]); lo,hi=P.min(0),P.max(0); k=2.45/np.linalg.norm(hi-lo); ce=(lo+hi)/2*k; s.arm.scale=(k,)*3; a=math.radians(0); s.arm.location=(-ce[0],-ce[1],0)
    for v,d in enumerate(((.75,-1,.32),(-1,.75,.45))):
        if v and not only: break
        d=unit(d)*4.; c.location=d+A([0,0,ce[2]]); c.rotation_euler=(Vector((0,0,ce[2]))-c.location).to_track_quat('-Z','Y').to_euler(); p=f'{D}/v/b/{s.n}{v}.png'; shot(c,p,(480,480),16); fs.append(p)
    print(s.n,np.round(hi-lo,2),tris(s.obs),round(time.time()-t,1),flush=True); s.arm.location.x=90
    for o in s.obs: o.hide_render=True
sheet(fs,D+'/v/bichos.png',min(5,len(fs)))
