"""Calcamento de paralelepipedo de granito, sem emenda (2,4 m de lado): cor + relevo."""
import numpy as np
from PIL import Image
T=1024; g=np.random.default_rng(12); yy,xx=np.mgrid[0:T,0:T]/T
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def fbm(s,o):
    q=np.random.default_rng(s); r=np.hypot(np.fft.fftfreq(T)[:,None]*T,np.fft.fftfreq(T)[None]*T); W=np.fft.fft2(q.normal(size=(T,T))); a=0
    for c,k in o: z=np.real(np.fft.ifft2(W*np.exp(-((r-c)/(c*.5))**2))); a=a+k*z/z.std()
    return a/a.std()
NF,NP=20,13                                   # fiadas x pedras por fiada (12 x 18 cm)
x=(xx+fbm(1,((5,1),(12,.5)))*.0022)%1; y=(yy+fbm(2,((3,1),(7,.6)))*.0040)%1
al=g.uniform(.85,1.15,NF); al=np.r_[0,np.cumsum(al)/al.sum()]; f=np.clip(np.searchsorted(al,y,side='right')-1,0,NF-1); h=(al[1:]-al[:-1])[f]; v=(y-al[f])/h
pos=np.zeros((NF,NP+1))
for i in range(NF): w=g.uniform(.66,1.36,NP); pos[i,1:]=np.cumsum(w)/w.sum()
xo=(x+g.uniform(0,1,NF)[f])%1; p=np.zeros((T,T),int)
for i in range(NF): m=f==i; p[m]=np.clip(np.searchsorted(pos[i],xo[m],side='right')-1,0,NP-1)
L=pos[f,p+1]-pos[f,p]; u=(xo-pos[f,p])/L; cm=240.
cs=lambda a,b:g.uniform(a,b,(NF,NP))[f,p]     # um valor por pedra
dx=np.minimum(u-cs(.0,.035),1-cs(.0,.035)-u)*L*cm; dy=np.minimum(v-cs(0,.07),1-cs(0,.07)-v)*h*cm; R=2.4; ax,ay=np.maximum(R-dx,0),np.maximum(R-dy,0)
d=np.where((ax>0)&(ay>0),R-np.hypot(ax,ay),np.minimum(dx,dy))+fbm(3,((40,1),(90,.7)))*.22     # cm ate a borda
bruto=fbm(4,((45,1),(95,.9),(190,.7))); fino=fbm(5,((150,.7),(300,1)))
corpo=ss(.25,2.1,d); alt=corpo*(1.5+cs(-.25,.25))+ss(.3,1.2,d)*(bruto*.16+fino*.05)+corpo*((u-.5)*cs(-.45,.45)+(v-.5)*cs(-.4,.4))                                    # altura em cm
gy=(np.roll(alt,-1,0)-np.roll(alt,1,0))/2/(cm/T); gx=(np.roll(alt,-1,1)-np.roll(alt,1,1))/2/(cm/T); n=np.stack([-gx*.55,-gy*.55,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
cinza=np.array([133,137,142.]); quente=np.array([143,139,131.]); k=(cs(0,1)>.80)*.9; c=(cinza*(1-k[...,None])+quente*k[...,None])*cs(.80,1.13)[...,None]*(1+.055*bruto+.075*fino)[...,None]
man=ss(.7,1.9,fbm(6,((9,1),(22,.8),(50,.5))))*.45; c=c*(1-man[...,None])+np.array([147,140,129.])*man[...,None]     # poeira clara
junta=np.array([62,54,45.])*(1+.14*fbm(7,((60,1),(150,.8))))[...,None]; m=ss(.12,.85,d)[...,None]; c=junta*(1-m)+c*m
luz=np.clip(1+(n[...,0]*-.5+n[...,1]*-.6)*.42,.62,1.32); c*=luz[...,None]
Image.fromarray(c.clip(0,255).astype('u1')).save('../Jogo_Godot/textures/calcada.png'); Image.fromarray(((n*.5+.5)*255).astype('u1')).save('../Jogo_Godot/textures/calcada_relevo.png')
a=np.tile(c.clip(0,255).astype('u1'),(1,2,1)); Image.fromarray(a[:1024]).resize((1600,800)).save('v/calcada.png')
