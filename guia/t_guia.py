import sys,os,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from estudio import *; t=time.time(); new(); import personagem as P
from personagem import *
who=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'guia'
s=getattr(P,who)(); s.rig(); print('montado',round(time.time()-t,1),'s; triangulos',tris(s.obs)); pose(s.arm,RELAX)
studio(); os.makedirs(D+'/v',exist_ok=True); fs=[]; c=cam('C',(0,-6.2,1.05),(0,0,.95),105)
for n,a in (('frente',0),('dir',90),('costas',180),('34',-35)):
    s.arm.rotation_euler.z=math.radians(a); f=f'{D}/v/{n}.png'; shot(c,f,(620,900),24); fs.append(f)
sheet(fs,f'{D}/v/{who}.png',4); s.arm.rotation_euler.z=math.radians(-14); c=cam('C_rosto',(0,-2.4,1.58),(0,0,1.55),125); fs=[]
for e in list(FACES):
    for k in s.rosto.data.shape_keys.key_blocks[1:]: k.value=float(k.name==e)
    f=f'{D}/v/e_{e}.png'; shot(c,f,(440,440),16); fs.append(f)
sheet(fs,f'{D}/v/{who}_rosto.png',4); print('fim',round(time.time()-t,1))
