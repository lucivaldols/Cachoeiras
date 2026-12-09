import sys,os,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from estudio import *; new(); from elenco import *
studio(); os.makedirs(D+'/v',exist_ok=True); fs=[]; c=cam('C',(0,-6.2,1.05),(0,0,.97),100); rows=[]
only=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(ELENCO)
for n in only:
    t=time.time(); s=ELENCO[n](); s.rig(); print(n,tris(s.obs),round(time.time()-t,1)); 
    s.arm.rotation_euler.z=0
    for k,(a,P) in enumerate(((0,RELAX),(-28,POSES[n]),(150,POSES[n]))):
        pose(s.arm,P) if k==0 else posar(s); s.arm.rotation_euler.z=math.radians(a); f=f'{D}/v/{n}_{k}.png'; shot(c,f,(600,900),16); fs.append(f)
    s.arm.location.x=50
    for o in s.obs: o.hide_render=True
sheet(fs,D+'/v/elenco.png',6)
