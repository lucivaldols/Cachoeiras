"""Desenha o mapa da primeira regiao (Itaitu) e grava os dados que o jogo le.
Eixos do Godot: x leste, z sul, y altura. Nivel da agua = 0."""
import numpy as np, json, os
from PIL import Image, ImageDraw, ImageFilter
G=os.path.abspath('../Jogo_Godot'); rng=np.random.default_rng(7)
N=241; H_=120.0; xs=np.linspace(-H_,H_,N); X,Z=np.meshgrid(xs,xs)      # [linha z][coluna x]
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def suave(P,n=8):
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False): a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-1]])
def dist(P,x,z):
    """distancia a uma linha, direcao e posicao (0..1) do ponto mais perto"""
    D=np.full(np.shape(x),1e9); ux=np.zeros_like(D); uz=np.zeros_like(D); T=np.zeros_like(D); n=len(P)-1
    for i,(a,b) in enumerate(zip(P[:-1],P[1:])):
        e=(b-a)[:2]; l=np.hypot(*e); t=np.clip(((x-a[0])*e[0]+(z-a[1])*e[1])/l**2,0,1); d=np.hypot(x-a[0]-e[0]*t,z-a[1]-e[1]*t); m=d<D
        D=np.where(m,d,D); ux=np.where(m,e[0]/l,ux); uz=np.where(m,e[1]/l,uz); T=np.where(m,(i+t)/n,T)
    return D,ux,uz,T
class Ruido:
    def __init__(s,seed): s.g=np.random.default_rng(seed).uniform(-1,1,(256,256))
    def __call__(s,x,z,f):
        x,z=np.asarray(x)*f,np.asarray(z)*f; i,j=np.floor(x).astype(int),np.floor(z).astype(int); u,v=x-i,z-j; u,v=u*u*(3-2*u),v*v*(3-2*v); g=lambda a,b:s.g[a%256,b%256]
        return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
R1,R2,R3=Ruido(1),Ruido(2),Ruido(3)
RIO=suave([(0,-80),(10,-64),(21,-46),(15,-28),(-2,-18),(-24,-15),(-48,-22),(-80,-18),(-125,-24),(-330,-40)])
TRILHA=suave([(0,62),(1,44),(9,26),(5,8),(-2,-6),(-2,-30),(-13,-42),(-15,-56),(-12,-69)])
RAMAIS=[suave([(5,8),(22,10),(38,4),(52,2)]),suave([(8,28),(-12,33),(-34,30),(-51,35)])]
RIACHO=suave([(-58,33),(-62,20),(-56,6),(-60,-8),(-57,-20)])
PRACA=(0,74); MIR=(56,0); NASC=(-58,36); POCO=(0,-83); VMAX=22
def altura(x,z):
    h=1.7+.75*R1(x,z,.03)+.28*R2(x,z,.11)+.07*R3(x,z,.35)
    d=np.hypot((x-PRACA[0])/1.25,z-PRACA[1]); h=h*ss(26,42,d)+1.75*(1-ss(26,42,d))                          # vila plana
    h=h+8.0*(1-ss(6,30,np.hypot(x-MIR[0],z-MIR[1])))                                                          # morro do mirante
    h=h+2.3*(1-ss(6,26,np.hypot(x-NASC[0],z-NASC[1])))                                                        # encosta da nascente
    for P,w in [(TRILHA,2.2)]+[(q,1.5) for q in RAMAIS]: dd=dist(P,x,z)[0]; h=h-.10*(1-ss(w*.5,w+.8,dd))
    e=np.maximum(np.abs(x),np.abs(z)*1.0); e=e+7*R1(x+50,z,.045); m=ss(92,150,e); h=h+m*(26+12*R2(x,z,.018))+ss(100,260,e)*(26+22*R1(x+9,z,.011)+10*R3(x,z,.03))   # serra em volta
    # paredao em ferradura
    bz=-91+np.minimum((x/22.)**2*9,26)+1.6*R2(x,z,.16); k=bz-z; p=ss(0,5.5,k); hp=15.6+2.6*R1(x,z,.07)+1.0*R2(x,z,.2); lat=1-ss(52,88,np.abs(x)); h=np.where(True,h*(1-p*lat)+np.maximum(h,hp)*p*lat,h)
    # leito de cima da cachoeira
    up=(1-ss(2.6,6,np.abs(x+3*np.sin((z+91)*.06))))*ss(-1,4,k)*(1-ss(26,44,k)); h=h*(1-up)+np.minimum(h,15.0+np.maximum(0,-100-z)*.05)*up
    # rio, poco, riacho
    d,_,_,T=dist(RIO,x,z); w=3.4+1.2*np.clip(R1(T*80,0*T,.5),-.5,1)+ss(.0,.02,T)*0; vale=ss(6,34,d-w); lim=1.0+.6*ss(3,9,d-w)+vale*60; h=np.minimum(h,np.where(p*lat>.02,h,lim)); c=1-ss(w*.45,w+3.4,d); h=np.where(p*lat>.25,h,h*(1-c)+(-1.75)*c)
    q=np.hypot(x-POCO[0],(z-POCO[1])*1.15); c=1-ss(6.5,14.5,q); h=np.where(k>1.2,h,h*(1-c)+np.minimum(h,-3.0)*c)
    d,_,_,T=dist(RIACHO,x,z); hr=3.1*(1-T)**1.0-.05; c=1-ss(.5,2.0,d); h=np.where(z>-19,h*(1-c)+np.minimum(h,hr-.28)*c,h)
    q=np.hypot(x-NASC[0],z-NASC[1]); c=1-ss(1.6,3.8,q); h=h*(1-c)+2.55*c
    return h
Hh=altura(X,Z); pico=altura(*MIR); print('mirante',round(float(pico),2),'praca',round(float(altura(0.,74.)),2),'nascente',altura(*map(float,NASC)))
dt=dist(TRILHA,X,Z)[0]; dr=np.minimum(*[dist(q,X,Z)[0] for q in RAMAIS]); rio,fx,fz,_=dist(RIO,X,Z)
pd=np.hypot((X-PRACA[0])/1.35,Z-PRACA[1]); n=.5*R2(X,Z,.35)+.5*R3(X,Z,.8)
terra=np.maximum.reduce([1-ss(1.5,2.5,dt+n*.7),.9*(1-ss(.9,1.9,dr+n*.6)),1-ss(10.5,12.5,pd+n)]); gz,gx=np.gradient(Hh,1.0); incl=np.hypot(gx,gz)
areia=(1-ss(.25,.85,Hh+n*.25)); rocha=ss(.75,1.25,incl+n*.2); rocha=np.maximum(rocha,(1-ss(2.5,4.5,np.hypot(X-NASC[0],Z-NASC[1])+n))*.8)
nl=np.sqrt(1+gx**2+gz**2); poc=np.hypot(X,Z+83); far=ss(8,15,poc); rx,rz=X/np.maximum(poc,1),(Z+91)/np.maximum(np.hypot(X,Z+91),1); fx,fz=fx*far+rx*(1-far),fz*far+rz*(1-far)
np.stack([Hh,-gx/nl,-gz/nl],-1).astype('<f4').tofile(G+'/data/terreno.bin'); (np.stack([terra,rocha,areia],-1).clip(0,1)*255).astype('u1').tofile(G+'/data/pintura.bin')
Image.fromarray((np.stack([(Hh/8+.5).clip(0,1),fx*.5+.5,fz*.5+.5],-1)*255).astype('u1')).save(G+'/textures/rio.png')
F=81; fs=np.linspace(-320,320,F); FX,FZ=np.meshgrid(fs,fs); altura(FX,FZ).astype('<f4').tofile(G+'/data/longe.bin')
at=lambda x,z:float(altura(np.array([x],float),np.array([z],float))[0])
# ---------- vila
CASAS=[('Casa_Amarela',-17,66,90),('Casa_Azul',-18,77,90),('Casa_Branca',17,64,-90),('Casa_Rosa',18,76,-90),('Casa_Branca',-12,89,150),('Casa_Amarela',13,89,-152),('Casa_Azul',-15,55,62),('Casa_Rosa',17,52,-62)]
props=[dict(m='vila/'+m,x=x,z=z,g=g,c='caixa') for m,x,z,g in CASAS]+[dict(m='vila/Capela',x=0,z=93,g=180,c='caixa')]
props+=[dict(m='vila/Banco',x=x,z=z,g=g,c='caixa') for x,z,g in ((-7.2,70,90),(-7.2,78,90),(7.2,70,-90),(7.2,78,-90))]+[dict(m='vila/Poste',x=x,z=z,g=g,c='poste',luz=1) for x,z,g in ((-8,66,90),(8,66,-90),(-8,83,90),(8,83,-90),(-3.2,47,90),(3.8,30,-90))]
props+=[dict(m='cenarios/Placa',x=3.2,z=58,g=-35,c='poste'),dict(m='cenarios/Placa',x=8.0,z=12.2,g=20,c='poste'),dict(m='cenarios/Placa',x=-5.2,z=-35,g=10,c='poste')]
props+=[dict(m='cenarios/Barraca',x=-24,z=-49,g=115,c='malha',e=1.25),dict(m='cenarios/Barraca',x=-27,z=-57,g=70,c='malha',e=1.15),dict(m='cenarios/Arvore',x=0,z=74,g=0,c='tronco',e=1.75),dict(m='cenarios/Arvore',x=-44,z=43,g=80,c='tronco',e=1.5),dict(m='cenarios/Arvore',x=-25,z=-64,g=200,c='tronco',e=1.6),dict(m='cenarios/Pedra',x=14,z=20,g=30,c='malha',e=1.2),dict(m='cenarios/Pedra',x=-9.5,z=-47,g=200,c='malha',e=1.1),dict(m='cenarios/Pedra',x=43,z=12,g=80,c='malha',e=1.3)]
for a,b in (((-24,60),(-24,84)),((24,58),(24,84))):
    k=int(np.hypot(b[0]-a[0],b[1]-a[1])/2)
    for i in range(k): props.append(dict(m='vila/Cerca',x=a[0],z=a[1]+2*i+1,g=90,c='caixa'))
props.append(dict(m='cenarios/Mirante',x=MIR[0],z=MIR[1],g=-90,c='malha',e=2.0,nome='mirante'))
props.append(dict(m='cenarios/Ponte',x=-2,z=-18,y=.55,g=90,c='ponte',ex=2.75,ey=1.15,ez=1.45,nome='ponte'))
for p in props:
    if 'y' not in p: p['y']=round(at(p['x'],p['z'])-(.06 if 'vila' in p['m'] else .02),3)
# ---------- vegetacao
occ=[(p['x'],p['z'],{'vila/C':5.6,'cenari':3.2}.get(p['m'][:6],1.2)+(3 if 'Capela' in p['m'] else 0)+(2.5 if 'Mirante' in p['m'] else 0)) for p in props if 'Cerca' not in p['m']]
def info(x,z):
    i,j=np.clip(((z+H_)).round().astype(int),0,240),np.clip(((x+H_)).round().astype(int),0,240); return Hh[i,j],incl[i,j],dt[i,j],dr[i,j],pd[i,j],rio[i,j]
veg={}
def planta(nome,n,sep,regra,esc,junto=None,lim=116):
    L=veg.setdefault(nome,[]); pts=np.zeros((0,2)); cand=rng.uniform(-lim,lim,(n*14,2)); h,inc,a,b,p,r=info(cand[:,0],cand[:,1]); ok=regra(cand[:,0],cand[:,1],h,inc,a,b,p,r)
    for (x,z) in cand[ok]:
        if len(L)>=n: break
        if any((x-q[0])**2+(z-q[1])**2<(q[2]+ (0 if sep<1 else .8))**2 for q in occ): continue
        if sep>0 and len(pts) and (np.hypot(*(pts-[x,z]).T)<sep).any(): continue
        if sep>0: pts=np.vstack([pts,[x,z]])
        L.append([round(float(x),2),round(at(x,z)-.03,3),round(float(z),2),round(float(rng.uniform(0,6.28)),2),round(float(rng.uniform(*esc)),2)])
        if sep>=2.5: occ.append((x,z,.9))
lv=lambda a,b,m:(a>m)&(b>m-.6)
mata=lambda x,z:R1(x+70,z-20,.04)
for q,(t,c) in enumerate((('Arvore_A',110),('Arvore_B',70),('Arvore_C',95))):
    planta('natureza/'+t,c,3.6,lambda x,z,h,i,a,b,p,r:(h>1.0)&(h<30)&(i<.62)&lv(a,b,3.8)&(p>24)&(np.hypot(x-56,z)>9)&(np.hypot(x+5,z+76)>19)&(np.hypot(x+58,z-36)>6)&((mata(x,z)>-.1)|(r<16)) &((z<20) if t=='Arvore_C' else True),(1.15,2.0))
planta('natureza/Cacto_Leve',46,4,lambda x,z,h,i,a,b,p,r:(h>1.4)&(h<24)&(i<.5)&lv(a,b,3)&(p>23)&(r>17)&(mata(x,z)<.05),(.7,1.3))
planta('natureza/Arbusto',230,1.8,lambda x,z,h,i,a,b,p,r:(h>.9)&(h<26)&(i<.7)&lv(a,b,2.8)&(p>15),(.6,1.3))
for k in 'ABC': planta('natureza/Pedra_'+k,75,1.6,lambda x,z,h,i,a,b,p,r:(h>-1.5)&(h<26)&(i<.9)&lv(a,b,2.7)&(p>17)&((r<9)|(rng.random(len(x))<.25)),(.5,1.9))
planta('natureza/Samambaia',620,.6,lambda x,z,h,i,a,b,p,r:(h>.5)&(h<22)&(i<.8)&lv(a,b,2.2)&(p>15)&((r<17)|(mata(x,z)>.25)),(.7,1.5))
for k,c in (('Flor_Amarela',240),('Flor_Roxa',200)): planta('natureza/'+k,c,.5,lambda x,z,h,i,a,b,p,r:(h>.9)&(h<18)&(i<.5)&lv(a,b,2.1)&(p>12.8)&(R3(x,z+(40 if 'R' in k else 0),.09)>.15),(.9,1.5))
planta('natureza/Capim',21000,0,lambda x,z,h,i,a,b,p,r:(h>.75)&(h<20)&(i<.65)&lv(a,b,1.9)&(p>12.5)&(R2(x,z,.13)>-.45),(.6,1.35),lim=108)
# pedras do paredao: acompanham a ferradura, menos na boca da queda
L=veg['paredao/Pedra']=[]
for k in range(330):
    x=rng.uniform(-50,50); 
    if abs(x)<9.2: continue
    bz=-91+min((x/22)**2*9,26); t=rng.uniform(-.06,1.0); z=bz-.3-4.6*t+rng.normal(0,.5); y=at(x,z); s=rng.uniform(2.6,5.2)
    if y<-1.2 or (abs(x)<22 and y<.2 and rng.random()<.5): continue
    L.append([round(x,2),round(y-.35*s,2),round(z,2),round(rng.uniform(0,6.28),2),round(s,2)])
# volta da nascente
for k in range(13):
    a=k/13*6.283
    if abs(a-4.7)<.45: continue
    x,z=NASC[0]+np.cos(a)*3.1,NASC[1]+np.sin(a)*3.1; s=rng.uniform(.8,1.5); veg['natureza/Pedra_'+'ABC'[k%3]].append([round(x,2),round(at(x,z)-.25,2),round(z,2),round(a*3,2),round(s,2)])
    for _ in range(2): u=a+rng.normal(0,.2); v=rng.uniform(3.8,5); x,z=NASC[0]+np.cos(u)*v,NASC[1]+np.sin(u)*v; veg['natureza/Samambaia'].append([round(x,2),round(at(x,z),2),round(z,2),round(u*5,2),round(rng.uniform(1,1.6),2)])
def lado(P,t,d):
    i=t*(len(P)-1); k=int(min(i,len(P)-2)); p=P[k]+(P[k+1]-P[k])*(i-k); e=P[k+1]-P[k]; e/=np.hypot(*e); return round(float(p[0]-e[1]*d),2),round(float(p[1]+e[0]*d),2)
lixo=[]
for k,(t,d) in enumerate(((.10,2.6),(.21,-2.8),(.30,3.0),(.42,-2.6),(.74,2.8),(.86,-2.7),(.95,2.6),(.55,2.7))):
    x,z=lado(TRILHA,t,d); lixo.append(dict(id='lixo%d'%k,m='lixo/'+('Garrafa','Lata','Saco')[k%3],x=x,z=z,y=round(at(x,z),2),g=k*50))
riacho=[[round(float(x),2),round(float(3.1*(1-T)-.05),3) if T>0 else 3.05,round(float(z),2)] for (x,z),T in zip(RIACHO,np.linspace(0,1,len(RIACHO)))]
P=lambda x,z:[x,round(at(x,z),2),z]
json.dump(dict(tamanho=240,agua=0.0,inicio=P(0,64),pontos=dict(nascente=P(*NASC),cachoeira=P(-11,-70),mirante=[MIR[0],round(float(pico),2),MIR[1]],ponte=P(-2,-8),vila=P(0,74)),riacho=riacho,nascente_agua=3.05,trilha=TRILHA.round(2).tolist(),props=props,lixo=lixo,plantas=veg),open(G+'/data/mapa.json','w'),separators=(',',':'))
print({k:len(v) for k,v in veg.items()})
# ---------- mini mapa
def hx(s): return np.array([int(s[i:i+2],16) for i in (1,3,5)],float)
C=np.ones((N,N,3))*hx('#7fb054'); C+=((R2(X,Z,.2))*7)[...,None]
for m,c in ((ss(8,24,Hh),'#8f9b6a'),(rocha,'#8b8794'),(terra,'#d9b47c'),(ss(.12,-.05,Hh) if False else (Hh<.05)*1.,'#4aa8dc')): C=C*(1-m[...,None])+hx(c)*m[...,None]
C*=(1+np.clip((-gx-gz)*.22,-.28,.22))[...,None]; im=Image.fromarray(C.clip(0,255).astype('u1')).resize((964,964),Image.BICUBIC); D=ImageDraw.Draw(im); U=lambda x,z:((x+H_)*4+2,(z+H_)*4+2)
for t in ('Arvore_A','Arvore_B','Arvore_C'):
    for x,y,z,_,s in veg['natureza/'+t]: a,b=U(x,z); r=5*s; D.ellipse([a-r,b-r,a+r,b+r],fill='#4c8236',outline='#3b6a2b')
D.line([U(x,z) for x,_,z in riacho],fill='#4aa8dc',width=6)
for m,x,z,g in CASAS: a,b=U(x,z); w,h=((13,10) if g%180<45 or g%180>135 else (10,13)); D.rectangle([a-w,b-h,a+w,b+h],fill='#c8623f',outline='#8f3f26',width=2)
a,b=U(0,93); D.rectangle([a-11,b-17,a+11,b+17],fill='#f4efe2',outline='#4677a8',width=3); a,b=U(-2,-18); D.rectangle([a-7,b-24,a+7,b+24],fill='#9a6436'); a,b=U(*MIR); D.rectangle([a-10,b-10,a+10,b+10],fill='#9a6436',outline='#5e3a1c',width=2); a,b=U(0,-90); D.rectangle([a-14,b-14,a+14,b+10],fill='#e9f7ff')
im.save(G+'/textures/minimapa.png')
# ---------- texturas repetiveis
def fbm(seed,o=((4,1),(8,.6),(16,.4),(32,.3),(64,.2)),S=512):
    g=np.random.default_rng(seed); f=np.fft.fftfreq(S)[:,None]*S,np.fft.fftfreq(S)[None]*S; r=np.hypot(*f); W=np.fft.fft2(g.normal(size=(S,S))); a=sum(k*np.real(np.fft.ifft2(W*np.exp(-((r-c)/(c*.5))**2)))/np.real(np.fft.ifft2(W*np.exp(-((r-c)/(c*.5))**2))).std() for c,k in o); return a/a.std()
def tex(n,c,amp,s,o): a=fbm(s,o); b=fbm(s+50,((6,1),(12,.5))); v=np.stack([hx(c)[i]*(1+amp*a*.5+amp*b*(.35,.25,.15)[i]) for i in range(3)],-1); Image.fromarray(v.clip(0,255).astype('u1')).save(G+f'/textures/{n}.png')
tex('grama','#78a848',.10,1,((10,.7),(40,1),(90,.8))); tex('terra','#c39a66',.11,2,((6,1),(20,.6),(70,.7))); tex('rocha','#8d8994',.15,3,((3,1),(7,.8),(22,.6),(80,.4))); tex('areia','#d9c08c',.06,4,((20,.5),(90,1)))
w=fbm(9,((5,1),(10,.6),(20,.4))); w2=fbm(10,((8,1),(16,.6))); w3=np.abs(fbm(11,((6,1),(12,.5)))); Image.fromarray((np.stack([w*.18+.5,w2*.18+.5,np.clip(1-w3*1.4,0,1)],-1).clip(0,1)*255).astype('u1')).save(G+'/textures/agua.png')
