"""Piso da praca: lajes de pedra marrom em fiadas, sem emenda (4,8 m de lado): cor + relevo."""
import numpy as np
from PIL import Image
T=1024; g=np.random.default_rng(31); yy,xx=np.mgrid[0:T,0:T]/T; cm=480.
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def fbm(s,o):
    q=np.random.default_rng(s); r=np.hypot(np.fft.fftfreq(T)[:,None]*T,np.fft.fftfreq(T)[None]*T); W=np.fft.fft2(q.normal(size=(T,T))); a=0
    for c,k in o: z=np.real(np.fft.ifft2(W*np.exp(-((r-c)/(c*.5))**2))); a=a+k*z/z.std()
    return a/a.std()
NF,NP=13,9                                    # fiadas de ~37 cm, lajes de ~53 cm
x=(xx+fbm(1,((5,1),(14,.5)))*.0016)%1; y=(yy+fbm(2,((4,1),(10,.5)))*.0018)%1
al=g.uniform(.75,1.25,NF); al=np.r_[0,np.cumsum(al)/al.sum()]; f=np.clip(np.searchsorted(al,y,side='right')-1,0,NF-1); h=(al[1:]-al[:-1])[f]; v=(y-al[f])/h
pos=np.zeros((NF,NP+1))
for i in range(NF): w=g.uniform(.6,1.4,NP); pos[i,1:]=np.cumsum(w)/w.sum()
xo=(x+g.uniform(0,1,NF)[f])%1; p=np.zeros((T,T),int)
for i in range(NF): m=f==i; p[m]=np.clip(np.searchsorted(pos[i],xo[m],side='right')-1,0,NP-1)
L=pos[f,p+1]-pos[f,p]; u=(xo-pos[f,p])/L; cs=lambda a,b:g.uniform(a,b,(NF,NP))[f,p]
d=np.minimum(np.minimum(u,1-u)*L,np.minimum(v,1-v)*h)*cm+fbm(3,((40,1),(90,.6)))*.35
bruto=fbm(4,((14,1),(40,.8),(110,.5))); fino=fbm(5,((150,.7),(300,1)))
alt=ss(.4,2.2,d)*(1.1+cs(-.3,.3))+bruto*.12+fino*.03+((u-.5)*cs(-.5,.5)+(v-.5)*cs(-.4,.4))*ss(.4,2,d)
gy=(np.roll(alt,-1,0)-np.roll(alt,1,0))/2/(cm/T); gx=(np.roll(alt,-1,1)-np.roll(alt,1,1))/2/(cm/T); n=np.stack([-gx*.6,-gy*.6,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
k=cs(0,1)[...,None]; c=(np.array([154,142,122.])*(1-k)+np.array([143,136,124.])*k)*cs(.84,1.12)[...,None]*(1+.06*bruto+.035*fino)[...,None]
m=ss(.3,1.3,d)[...,None]; c=np.array([88,74,55.])*(1-m)+c*m; c*=np.clip(1+(n[...,0]*-.5+n[...,1]*-.6)*.4,.65,1.3)[...,None]
Image.fromarray(c.clip(0,255).astype('u1')).save('../Jogo_Godot/textures/laje.png'); Image.fromarray(((n*.5+.5)*255).astype('u1')).save('../Jogo_Godot/textures/laje_relevo.png')
