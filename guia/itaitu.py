"""Mapa de Itaitu: ruas (OpenStreetMap), casas (Microsoft) e relevo reais. A vila esta em tamanho real (1 = 1 m);
o caminho ate a cachoeira foi encurtado. Grava os dados que o jogo le. x leste, z sul, y altura."""
import sys,os,json; D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D,D+'/geo']; os.chdir(D)
import numpy as np, shapely, shapely.affinity, shapely.prepared
from PIL import Image,ImageDraw,ImageFilter,ImageChops
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates
from shapely.geometry import Polygon,LineString,Point
from geo import *; import casas as K
G=os.path.abspath('../Jogo_Godot'); rng=np.random.default_rng(7)
X0,X1,Z0,Z1,P_=-480,400,-480,280,2; NX,NZ=(X1-X0)//P_+1,(Z1-Z0)//P_+1; X,Z=np.meshgrid(np.linspace(X0,X1,NX),np.linspace(Z0,Z1,NZ))
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def suave(P,n=8):
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False): a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-1]])
def dist(P,x,z):
    """distancia a uma linha, direcao e posicao (0..1) do ponto mais perto"""
    Dd=np.full(np.shape(x),1e9); ux=np.zeros_like(Dd); uz=np.zeros_like(Dd); T=np.zeros_like(Dd); n=len(P)-1
    for i,(a,b) in enumerate(zip(P[:-1],P[1:])):
        e=(b-a)[:2]; l=np.hypot(*e)+1e-9; t=np.clip(((x-a[0])*e[0]+(z-a[1])*e[1])/l**2,0,1); d=np.hypot(x-a[0]-e[0]*t,z-a[1]-e[1]*t); m=d<Dd
        Dd=np.where(m,d,Dd); ux=np.where(m,e[0]/l,ux); uz=np.where(m,e[1]/l,uz); T=np.where(m,(i+t)/n,T)
    return Dd,ux,uz,T
class Ruido:
    def __init__(s,seed): s.g=np.random.default_rng(seed).uniform(-1,1,(256,256))
    def __call__(s,x,z,f):
        x,z=np.asarray(x)*f,np.asarray(z)*f; i,j=np.floor(x).astype(int),np.floor(z).astype(int); u,v=x-i,z-j; u,v=u*u*(3-2*u),v*v*(3-2*v); g=lambda a,b:s.g[a%256,b%256]
        return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
R1,R2,R3=Ruido(1),Ruido(2),Ruido(3)
def relevo(x,z):
    """altitude real menos a do rio na beira da vila; a serra alta fica mais baixa porque a distancia foi encurtada"""
    a=dem(np.ravel(x).astype(float),np.ravel(z).astype(float)).reshape(np.shape(x))-522; return np.where(a>55,55+(a-55)*.55,a)
# ---------- parte da serra: coordenadas locais espelhadas, coladas no fim da Rua do Cemiterio
CX,CZ=-340.,-312.; loc=lambda x,z:(CX-x,z-CZ); mun=lambda a:np.stack([CX-np.asarray(a,float)[...,0],np.asarray(a,float)[...,1]+CZ],-1)
RIO=suave([(0,-80),(10,-64),(21,-46),(15,-28),(-2,-18),(-24,-15),(-48,-22),(-80,-18),(-118,-24)]); TRILHA=suave([(0,62),(1,44),(9,26),(5,8),(-2,-6),(-2,-30),(-13,-42),(-15,-56),(-12,-69)])
RAMAIS=[suave([(5,8),(22,10),(38,4),(52,2)]),suave([(5,12),(-14,20),(-34,27),(-51,34)])]; RIACHO=suave([(-58,33),(-62,20),(-56,6),(-60,-8),(-57,-20)]); MIR=(56,0); NASC=(-58,36); POCO=(0,-83)
LW=float(relevo(np.array([CX]),np.array([CZ+62]))[0])-1.7
def serra(x,z):
    h=1.7+.75*R1(x,z,.03)+.28*R2(x,z,.11); h=h+8.0*(1-ss(6,30,np.hypot(x-MIR[0],z-MIR[1]))); h=h+2.3*(1-ss(6,26,np.hypot(x-NASC[0],z-NASC[1])))
    for P,w in [(TRILHA,2.2)]+[(q,1.5) for q in RAMAIS]: dd=dist(P,x,z)[0]; h=h-.10*(1-ss(w*.5,w+.8,dd))
    bz=-91+np.minimum((x/22.)**2*9,26)+1.6*R2(x,z,.16)-5*(1-ss(6.5,10.5,np.abs(x))); k=bz-z; p=ss(0,5.5,k); hp=15.6+2.6*R1(x,z,.07)+1.0*R2(x,z,.2)+ss(8,60,k)*14; lat=1-ss(58,96,np.abs(x)); h=h*(1-p*lat)+np.maximum(h,hp)*p*lat
    up=(1-ss(2.6,6.5,np.abs(x+3*np.sin((z+91)*.06))))*ss(-1,4,k)*(1-ss(34,60,k)); h=h*(1-up)+np.minimum(h,14.9+np.maximum(0,-100-z)*.05)*up
    d,_,_,T=dist(RIO,x,z); w=3.8+1.2*np.clip(R1(T*80,0*T,.5),-.5,1); vale=ss(6,34,d-w); lim=1.0+.6*ss(3,9,d-w)+vale*60; h=np.minimum(h,np.where(p*lat>.02,h,lim)); c=1-ss(w*.45,w+3.4,d); h=np.where(p*lat>.25,h,h*(1-c)+(-1.75)*c)
    q=np.hypot(x-POCO[0],(z-POCO[1])*1.15); c=1-ss(6.5,14.5,q); h=np.where(k>1.2,h,h*(1-c)+np.minimum(h,-3.0)*c)
    d,_,_,T=dist(RIACHO,x,z); hr=3.1*(1-T)-.05; c=1-ss(1.0,3.4,d); h=np.where(z>-19,h*(1-c)+np.minimum(h,hr-.35)*c,h); q=np.hypot(x-NASC[0],z-NASC[1]); c=1-ss(2.2,4.6,q); h=h*(1-c)+2.45*c
    return h,p*lat
def peso(x,z): e=np.maximum(np.abs(x),np.abs(z)); return 1-ss(90,142,e+7*R1(x+50,z,.045))
# ---------- rio: do poco ate o riacho real a leste da vila
LESTE=[(-150,-352),(-60,-385),(20,-392),(93,-345),(131,-267),(186,-202),(261,-175),(310,-149),(372,-90),(420,0)]; RL=mun(RIO); nw=len(RL); RV=np.vstack([RL,suave(np.vstack([RL[-1:],LESTE]),10)[1:]]); ni=nw-8; TW=ni/(len(RV)-1)
bil=lambda M,x,z:map_coordinates(M,[(np.atleast_1d(z)-Z0)/P_,(np.atleast_1d(x)-X0)/P_],order=1,mode='nearest')
lv=gaussian_filter(relevo(X,Z),3); nv=np.full(len(RV),LW); nv[ni:]=np.minimum.accumulate(np.minimum(LW,bil(lv,*RV[ni:].T)-1.3)); nv[ni:]=np.minimum.accumulate(gaussian_filter1d(nv,3)[ni:])
lx,lz=loc(X,Z); hs,pare=serra(lx,lz); w=peso(lx,lz); base=gaussian_filter(relevo(X,Z),1.5)+.35*R2(X,Z,.07)+.12*R3(X,Z,.2)
rio,fx,fz,TR=dist(RV,X,Z); NIV=np.interp(TR,np.linspace(0,1,len(RV)),nv); H=(hs+LW)*w+base*(1-w); pare=pare*w
wr=3.6; Hd=np.minimum(H,NIV+1.0+ss(6,40,rio-wr)*60); c=1-ss(wr*.45,wr+3.6,rio); H=np.where(TR>TW,Hd*(1-c)+(NIV-1.5)*c,H)
# ---------- ruas
QUADRO=Polygon([(X0-30,Z0-30),(X1+30,Z0-30),(X1+30,Z1+30),(X0-30,Z1+30)]); RUAS=[]
for e in EL:
    t=e.get('tags',{})
    if 'highway' not in t or t['highway'] in('path','track') or e['id'] in (248603514,629690366): continue
    s=LineString(jogo(linha(e))).intersection(QUADRO)
    if s.is_empty: continue
    terra=t.get('surface') in('ground','unpaved') or t['highway']=='unclassified'
    for s in getattr(s,'geoms',[s]):
        q=np.array(s.coords)
        if e['id']==1368754386: q=np.array([p for p in q if p[1]>CZ+110]+[(CX+14,CZ+92),(CX+6,CZ+74),(CX,CZ+62)])
        RUAS.append((suave(q,4) if len(q)>2 else q,4.2 if t['highway']=='tertiary' else 3.3,terra,t.get('name','')))
import ruas_padrao as RP; RUAS,_mov=RP.recentrar(RUAS,[Polygon(jogo(np.array(b['c']))) for b in CASAS]); print('ruas recentradas, maior desvio',round(max(_mov),1),'m')   # medida padrao + rua no meio das casas
ruas=[LineString(q) for q,*_ in RUAS]
for q,wd,tr,_ in RUAS:          # o leito da rua fica liso no sentido da largura
    d,_,_,T=dist(q,X,Z); y=gaussian_filter1d(bil(H,*q.T),1.2 if len(q)>8 else .4,mode='nearest'); c=(1-ss(wd+.5,wd+6,d))*(.85 if len(q)>2 else .4); H=np.where(rio<9,H,H*(1-c)+np.interp(T,np.linspace(0,1,len(q)),y)*c)
H=np.where((w<.5)&(rio>10),gaussian_filter(H,.8),H); at=lambda x,z:float(map_coordinates(H,[[(z-Z0)/P_],[(x-X0)/P_]],order=1,mode='nearest')[0])
osm=lambda k,v:Polygon(jogo(linha(next(e for e in EL if e.get('tags',{}).get(k)==v)))); CEM=Polygon([(-326,-196),(-329,-230),(-303,-234),(-300,-200)]).buffer(0); CEM=shapely.affinity.translate(CEM,34,-6); PIT=osm('leisure','pitch'); PAR=osm('leisure','park')
# ---------- construcoes
polis={i:Polygon(jogo(np.array(b['c']))) for i,b in enumerate(CASAS)}; polis={i:p for i,p in polis.items() if X0+15<p.centroid.x<X1-15 and Z0+15<p.centroid.y<Z1-15 and p.centroid.x>-290}
IG=polis.pop(38); GI=polis.pop(170); LEITO,CORREDOR=RP.corredor(RUAS); polis,_c,_t=RP.aparar(polis,CORREDOR); print('casas aparadas',_c,'tiradas',_t); GI=GI.minimum_rotated_rectangle
for _ in range(60):   # o ginasio nao entra na rua nem na calcada
    if GI.intersection(CORREDOR).area<.3: break
    GI=shapely.affinity.scale(GI,.98,.98)
print('ginasio',round(GI.area),'m2, na rua',round(GI.intersection(CORREDOR).area,2)); _pr=PAR.buffer(7).difference(LEITO).difference(shapely.union_all(list(polis.values())).buffer(1.0)); PRACA=max(getattr(_pr,'geoms',[_pr]),key=lambda g:g.intersection(PAR).area); PAR=PRACA.buffer(1.2);
C0=np.array([160.95,89.45]); u=np.array([163.5-158.4,97.6-81.3]); u/=np.hypot(*u); v=np.array([-u[1],u[0]])
def plano(P,m,y):
    """achata o chao em volta de P"""
    global H; im=Image.new('L',(NX*2,NZ*2)); ImageDraw.Draw(im).polygon([((a-X0)/P_*2,(b-Z0)/P_*2) for a,b in P.buffer(m).exterior.coords],fill=255); k=gaussian_filter(np.array(im.resize((NX,NZ),Image.BOX),float)/255,1.2); H=H*(1-k)+y*k
plano(IG,5,at(C0[0]-6,C0[1])); plano(GI,2,at(-19,-199)); plano(PIT,4,at(*PIT.centroid.coords[0])); plano(CEM,2,at(*CEM.centroid.coords[0]))
M=K.Malhas(X0,Z0,40); lotes,placas=K.constroi(M,polis,ruas,at,np.random.default_rng(21)); K.igreja(M,C0,u,17.0,30.0,at); K.ginasio(M,GI,at); barra=K.torre(M,147.5,-6.0,at)
_pav=shapely.union_all([LineString(q) for q,_,tr,_ in RUAS if not tr]); _fr=[Polygon([a,b,b+v_*l,a+v_*l]).buffer(0) for a,b,v_,d,e in lotes for l in [_pav.distance(Point((a+b)/2))] if l<=15]
FRENTES=shapely.union_all(_fr).intersection(CORREDOR.buffer(3.5)).difference(shapely.union_all(list(polis.values())).buffer(.05))   # calcada ate a parede da casa
CALCADA,_n=RP.malha(M,K,RUAS,LEITO,at,FRENTES,PRACA); print('calcada m2',round(CALCADA.area),'triangulos',_n)
# postes e fios ao longo das ruas
perto=shapely.union_all(list(polis.values())); OC=shapely.union_all([p.buffer(.4) for p in polis.values()]+[IG.buffer(2.5),GI]+[Polygon([a,b,b+v_*(e+.3),a+v_*(e+.3)]) for a,b,v_,_,e in lotes]); postes=[]
for q,wd,tr,nm in RUAS:
    s=LineString(q); ant=None
    if perto.distance(s)>22: continue
    for i in range(int(s.length//32)+1):
        t=min(i*32+5,s.length-1); p=np.array(s.interpolate(t).coords[0]); d=np.array(s.interpolate(t+1).coords[0])-p; d/=np.hypot(*d)+1e-9; ok=False
        for sd in (1,-1):
            o=p+np.array([-d[1],d[0]])*sd*(wd+(.3 if tr else RP.medida(8.4 if wd>3 else 6,tr)[1]-.35)); ok=perto.distance(Point(o))<45 and OC.distance(Point(o))>.35 and not any(np.hypot(*(o-a[0]))<17 for a in postes) and X0<o[0]<X1 and Z0<o[1]<Z1
            if ok: break
        if not ok: ant=None; continue
        y=at(*o); z=K.Quadro(M,o,d,y); z.caixa(-.11,.11,-.11,.11,-.5,1.5,'#ecebe6',K.LISO,'fblr'); z.caixa(-.10,.10,-.10,.10,1.5,7.6,'#8f8a80',K.LISO,'fblrt'); z.caixa(-.06,.06,-.9,.9,7.1,7.22,'#6b5642',K.MADEIRA); z.bate_caixa(-.13,.13,-.13,.13,-.5,5)
        l=np.array([-d[1],d[0]])*-sd; z2=K.Quadro(M,o,l,y,z.k); z2.caixa(0,1.5,-.03,.03,6.3,6.36,'#9aa0a2',K.LISO); z2.caixa(1.25,1.8,-.09,.09,6.24,6.36,'#d7dadb',K.LISO)
        if ant is not None:
            for b,hh in ((-.8,7.28),(0,7.28),(.8,7.28),(.1,6.1)):
                f=lambda o,y,d:np.array([o[0]-d[1]*b,y+hh,o[1]+d[0]*b]); pa,pb=f(*ant),f(o,y,d); F=[pa+(pb-pa)*t-np.array([0,4.4*t*(1-t),0]) for t in np.linspace(0,1,6)]; e=np.array([0,.022,0])
                for a_,b_ in zip(F[:-1],F[1:]): q4=np.array([a_-e,b_-e,b_+e,a_+e]); M.poe(z.k,np.r_[q4,q4],np.array([0,1.,0]),[(0,0)]*8,[0,1,2,0,2,3,4,6,5,4,7,6],'#22262a',K.LISO)
        ant=(o,y,d); postes.append(ant)
# ---------- pintura do chao (0,5 m por ponto)
S=2; W_,H_=(X1-X0)*S,(Z1-Z0)*S; U=lambda p:((p[0]-X0)*S,(p[1]-Z0)*S); cam=lambda:Image.new('L',(W_,H_)); px,pz=np.meshgrid((np.arange(W_)+.5)/S+X0,(np.arange(H_)+.5)/S+Z0); rs=lambda M_:map_coordinates(M_,[(pz-Z0)/P_,(px-X0)/P_],order=1,mode='nearest').astype('f4')
SS_=3; cal,ter,cim,tij=[Image.new('L',(W_*SS_,H_*SS_)) for _ in range(4)]; dc,dt,di,dj=map(ImageDraw.Draw,(cal,ter,cim,tij)); pol=lambda d,P,f=255,k=SS_:d.polygon([(a*k,b*k) for a,b in (U(p) for p in (P.exterior.coords if hasattr(P,'exterior') else P))],fill=f)
for q,wd,tr,_ in RUAS: pol(dt if tr else dc,LineString(q).buffer(wd))
CALC=shapely.union_all([LineString(q) for q,_,tr,_ in RUAS if not tr])
for a,b,v_,d,e in lotes:
    m=(a+b)/2; l=CALC.distance(Point(m)); pol(dt,(a,b,b+v_*(3.5 if l>15 else l),a+v_*(3.5 if l>15 else l)),255 if l>15 else 140); pol(dt,Polygon([a,b,b-v_*(d+2.5),a-v_*(d+2.5)]).buffer(1.2),170)
for p in polis.values(): pol(dt,p.buffer(2.2),190)
PAR=PAR.buffer(-1.2); pol(dc,PAR,0); pol(di,PAR); pol(dc,GI,0); pol(dt,GI.buffer(.6),0); pol(di,GI.buffer(.6)); pol(dt,PAR,0); pol(dt,PIT.buffer(1),235); pol(dt,CEM,200)
pol(dj,Polygon([C0+v*t+u*s for t,s in ((2,-2.2),(13.5,-3.0),(13.5,3.0),(2,2.2))]).intersection(PAR))
canteiros=[Polygon([C0+v*t+u*s for t,s in q]).buffer(.6) for q in (((4,-4.2),(10.5,-5),(9,-9),(5,-9.5)),((4,4.2),(10.5,5),(9,9),(5,9.5)))]; NG=len(canteiros)
nt=lambda d,n:C0-v*d-u*(8.5+n)           # lado norte da igreja: d = para o fundo, n = longe da parede
CORES=['#f4f3ee','#56c4a6','#ecc04a','#2f7fd0']; canteiros+=[Polygon([nt(*p) for p in q]) for q in (((10,9.5),(12,6.8),(19,6.2),(21.5,8.2),(19.5,10.8),(12.5,11.8)),((17,2.6),(25,2.4),(25.5,4.4),(17.6,4.8)),((-1,5.5),(6,4.2),(7.5,6.6),(1,9)),((-3,12),(2,12.5),(1.5,16),(-2.5,15.5)))]
canteiros+=[shapely.affinity.scale(Point(a,b).buffer(1,quad_segs=2),c,d) for a,b,c,d in ((157,30,3.4,6),(169,42,4,5),(162,112,5,3),(181,110,5.5,3.8))]
canteiros=[max(q,key=lambda p:p.area) if i<NG else q[0] for i,c_ in enumerate(canteiros) for q in [K.retalha(c_.intersection(PAR.buffer(-1.5)).difference(IG.buffer(2.8 if i<NG else 1.9)))] if q]; print('canteiros',[round(c_.area) for c_ in canteiros])
for c_ in canteiros: pol(di,c_,0)
_mk=Image.new('L',cal.size); _dm=ImageDraw.Draw(_mk)      # paralelepipedo so dentro das guias
for g in getattr(LEITO,'geoms',[LEITO]):
    pol(_dm,g); [pol(_dm,list(r.coords),0) for r in g.interiors]
cal=ImageChops.multiply(cal,_mk.filter(ImageFilter.MaxFilter(3)))
bl=lambda im,r:np.array(im.filter(ImageFilter.GaussianBlur(r)),'f4')/255; n=(.5*R2(px,pz,.35)+.5*R3(px,pz,.8)).astype('f4'); cal,ter,cim,tij=[i.resize((W_,H_),Image.BOX) for i in (cal,ter,cim,tij)]; cal,ter,cim,tij=bl(cal,1.0),bl(ter,2.2),bl(cim,.7),bl(tij,.7)
tl=dist(mun(TRILHA),px,pz)[0]; dr=np.minimum(*[dist(mun(q),px,pz)[0] for q in RAMAIS]); ter=np.maximum.reduce([ter*(.82+.35*n),1-ss(1.5,2.5,tl+n*.7),.9*(1-ss(.9,1.9,dr+n*.6))]); gz,gx=np.gradient(H,P_); incl=np.hypot(gx,gz); nl=np.sqrt(1+gx**2+gz**2)
poco=np.hypot(px-CX,pz-CZ+83); hp=rs(H-NIV); rr=rs(rio); areia=(1-ss(.25,.85,hp+n*.25))*np.maximum(1-ss(9,15,rr+n*2),1-ss(17,24,poco)); rocha=ss(.75,1.25,rs(incl)+n*.2); nc=mun(NASC); rocha=np.maximum(rocha,(1-ss(2.5,4.5,np.hypot(px-nc[0],pz-nc[1])+n))*.8)
Image.fromarray((np.stack([ter,rocha,areia],-1).clip(0,1)*255).astype('u1')).save(G+'/textures/pintura.png'); Image.fromarray((np.stack([cal,cim,tij],-1).clip(0,1)*255).astype('u1')).save(G+'/textures/piso.png')
# ---------- agua
poc=np.hypot(X-CX,Z-CZ+83); far=ss(8,15,poc); r_=np.maximum(np.hypot(X-CX,Z-CZ+91),1); fx,fz=fx*far+(X-CX)/r_*(1-far),fz*far+(Z-CZ+91)/r_*(1-far); agua=np.where(((rio<10)|(poc<19))&(pare<.6),NIV,-999.)
np.stack([H,-gx/nl,-gz/nl,agua],-1).astype('<f4').tofile(G+'/data/terreno.bin'); (H/P_).astype('<f4').tofile(G+'/data/colisao.bin'); Image.fromarray((np.stack([((H-NIV)/8+.5).clip(0,1),fx*.5+.5,fz*.5+.5],-1)*255).astype('u1')).save(G+'/textures/rio.png')
m=((rio<11)|(poc<20)); bx=H<NIV+.35; cs=[(slice(None,-1),slice(None,-1)),(slice(1,None),slice(None,-1)),(slice(None,-1),slice(1,None)),(slice(1,None),slice(1,None))]; I,J=np.nonzero(np.all([m[c] for c in cs],0)&np.any([bx[c] for c in cs],0)); use=np.zeros(X.shape,bool)
for a,b in ((0,0),(1,0),(0,1),(1,1)): use[I+a,J+b]=True
ix=np.full(X.shape,-1); ix[use]=np.arange(use.sum()); VA=np.c_[X[use],NIV[use],Z[use]].astype('<f4'); FA=np.c_[ix[I,J],ix[I,J+1],ix[I+1,J],ix[I,J+1],ix[I+1,J+1],ix[I+1,J]].astype('<i4')
# ---------- serra ao longe (relevo real)
p=20; fs=np.arange(-1500,1301,p,float); FX,FZ=np.meshgrid(fs,fs); FH=gaussian_filter(relevo(FX,FZ),.5); e=np.maximum(np.maximum(X0-FX,FX-X1),np.maximum(Z0-FZ,FZ-Z1)); HI=bil(H,np.clip(FX,X0,X1).ravel(),np.clip(FZ,Z0,Z1).ravel()).reshape(FX.shape); k=1-ss(0,130,e); FH=FH*(1-k)+HI*k; FH=np.where(e<-1,FH-4,FH)
Gz,Gx=np.gradient(FH,p); q=np.sqrt(1+Gx**2+Gz**2); FN=np.stack([-Gx/q,1/q,-Gz/q],-1); n_=len(fs); I,J=np.nonzero(np.any([e[c]>-.5 for c in cs],0)); a=I*n_+J; FF=np.c_[a,a+1,a+n_,a+1,a+n_+1,a+n_].astype('<i4')
# ---------- gols, cemiterio, carros e gradil dos canteiros
Qp=np.array(PIT.minimum_rotated_rectangle.exterior.coords)
for a,b in zip(Qp[:-1],Qp[1:]):
    if np.hypot(*(b-a))<52:
        m_=(a+b)/2; z=K.Quadro(M,m_,(b-a)/np.hypot(*(b-a)),at(*m_))
        for s in (-3.2,3.2): z.caixa(s-.06,s+.06,-.06,.06,-.3,2.4,'#f4f4f0',K.LISO); z.bate_caixa(s-.1,s+.1,-.1,.1,0,2.4)
        z.caixa(-3.26,3.26,-.06,.06,2.4,2.52,'#f4f4f0',K.LISO)
X4=np.array(CEM.exterior.coords); porta=min(range(len(X4)-1),key=lambda k:LineString(next(q for q,_,_,n in RUAS if 'Cemit' in n and q[:,0].min()<-250)).distance(Point((X4[k]+X4[k+1])/2)))
for k,(a,b) in enumerate(zip(X4[:-1],X4[1:])):
    L=np.hypot(*(b-a)); uu=(b-a)/L; n=int(L//4); l=L/n/2
    for i in range(n):
        if k==porta and i==n//2: continue
        p0=a+uu*L*(i+.5)/n; z=K.Quadro(M,p0,uu,at(*p0)); z.caixa(-l,l,-.1,.1,-.8,1.7,'#f2f0e8',K.REBOCO,'fblrt'); z.caixa(-l,l,-.16,.16,1.7,1.8,'#6fa3c4',K.REBOCO); z.bate_caixa(-l,l,-.1,.1,-.8,1.8)
a0,b0,a1,b1=CEM.bounds
for i in range(40):
    x_,z_=a0+3+(i%6)*4.4,b0+4+(i//6)*5.4
    if not CEM.buffer(-2.2).contains(Point(x_,z_)): continue
    z=K.Quadro(M,(x_,z_),(1,0),at(x_,z_)); z.caixa(-.5,.5,-1,1,-.3,.35,('#f0eee6','#cfe0e8','#e6dccb')[i%3],K.REBOCO,'fblrt'); z.caixa(-.05,.05,-.98,-.9,.35,1.35,'#f7f6f2',K.LISO); z.caixa(-.28,.28,-.98,-.9,.95,1.06,'#f7f6f2',K.LISO); z.bate_caixa(-.5,.5,-1,1,-.3,.35)
for x_,z_,gr,co in ((140.6,40,92,'#20242a'),(140.4,58,88,'#b9bdc2'),(206,131,-8,'#e9eaea'),(60,96,175,'#3a6ea5'),(84,-62,-54,'#7d8288'),(-12,-168,5,'#d8dad9'),(238,127,0,'#8c1f1f')): x_,z_,gr=RP.encostar(RUAS,x_,z_,gr,cenario=True); K.carro(M,x_,z_,gr,co,at)
# a praca fica 10 cm acima da rua: tampo de lajes por cima do relevo
DEG=.10; chao=at; PQ=shapely.prepared.prep(PAR); at=lambda x,z:chao(x,z)+(DEG if PQ.contains(Point(x,z)) else 0)
CAM=Polygon([C0+v*t+u*s for t,s in ((2,-2.2),(13.5,-3.0),(13.5,3.0),(2,2.2))]).intersection(PAR); FUROS=shapely.union_all([c_ for c_ in canteiros[:NG]]+[IG.buffer(-.5)])
for area,cor,tipo in ((PAR.difference(CAM).difference(FUROS),'#ffffff',K.LAJE),(CAM.difference(FUROS),'#a9573a',K.TIJOLO)):
    x0,z0,x1,z1=area.bounds
    for i in range(int(x0//2),int(x1//2)+1):
        for j in range(int(z0//2),int(z1//2)+1):
            for q in K.retalha(area.intersection(shapely.box(i*2,j*2,i*2+2,j*2+2))):
                for t in shapely.constrained_delaunay_triangles(q).geoms:
                    if t.area<1e-4: continue
                    T=np.array(t.exterior.coords)[:3]; T=T if np.cross(*(np.c_[T[1:]-T[0],[0,0]]))[2]>0 else T[::-1]; V=np.array([[a,chao(a,b)+DEG,b] for a,b in T]); k=M.chave(i*2+1,j*2+1); M.poe(k,V,np.array([0,1.,0]),T,[0,1,2],cor,tipo); M.bate(k,list(V))
for P,hh in ((PAR.simplify(.1),DEG+.012),):       # meio-fio caiado da praca
    X5=np.array(P.exterior.segmentize(3).coords)
    for a,b in zip(X5[:-1],X5[1:]):
        L=np.hypot(*(b-a)); z=K.Quadro(M,(a+b)/2,(b-a)/L,chao(*(a+b)/2)); z.caixa(-L/2-.05,L/2+.05,-.16,.16,-.3,hh,'#e9e5da',K.CIMENTO,'fblrt')
TERRA=[None]*NG
for i,c_ in enumerate(canteiros[NG:]): TERRA.append(K.mureta(M,c_.convex_hull.simplify(.1),CORES[i%4],at))
gp=np.random.default_rng(4)
for i,f in ((NG,(.0,.0)),(NG,(-2.6,.9)),(NG+3,(0,0)),(NG+4,(0,-2.5)),(NG+6,(2,0))): c_=canteiros[i].centroid; K.palmeira(M,c_.x+f[0],c_.y+f[1],TERRA[i],gp)
for p in (nt(8,14),C0-v*14+u*16): K.refletor(M,*p,at)
for c_ in canteiros[:NG]:
    X5=np.array(c_.exterior.simplify(.15).coords)
    for a,b in zip(X5[:-1],X5[1:]):
        L=np.hypot(*(b-a)); z=K.Quadro(M,(a+b)/2,(b-a)/L,at(*(a+b)/2)); z.caixa(-L/2,L/2,-.09,.09,-.2,.2,'#f4f2ea',K.REBOCO,'fbt'); n=int(L/.35)+1
        for y in (.32,.5): z.caixa(-L/2,L/2,-.015,.015,y,y+.03,'#f6f5ef',K.LISO,'fbt')
        for i in range(n): r=-L/2+L*i/n; z.caixa(r-.012,r+.012,-.012,.012,.2,.56,'#f6f5ef',K.LISO,'fblr')
# ---------- grava malhas
B=bytearray(); ind=dict(casas=[],colisao=[]); tot=0
def bota(v_): o=len(B); B.extend(v_.tobytes()); return [o,len(B)]
ind['agua']=dict(p=bota(VA),i=bota(FA)); ind['serra']=dict(p=bota(np.stack([FX,FH,FZ],-1).astype('<f4')),n=bota(FN.astype('<f4')),i=bota(FF))
for k,L in sorted(M.m.items()): c,f=np.concatenate(L['c']),np.concatenate(L['f']); tot+=len(f)//3; ind['casas'].append(dict(b=list(k),p=bota(np.concatenate(L['p']).astype('<f4')),n=bota(np.concatenate(L['n']).astype('<f4')),u=bota(np.concatenate(L['u']).astype('<f4')),c=bota(c.clip(0,255).astype('u1')),i=bota(f.astype('<i4'))))
for k,L in sorted(M.col.items()): ind['colisao'].append(dict(b=list(k),p=bota(np.concatenate(L).astype('<f4'))))
open(G+'/data/malhas.bin','wb').write(B); print('casas tri',tot,'MB',round(len(B)/1e6,1),'lotes',len(lotes),'postes',len(postes),'agua',len(FA)*2,'serra',len(FF)*2,'LW',round(LW,1),'praca',round(at(150,50),1))
# ---------- objetos
props=[]
def prop(m,x,z,g,c,local=False,**k):
    if local: x,z=mun((x,z)); g=-g
    y=k.pop('y')+LW if 'y' in k else at(x,z)-.03; props.append(dict(m=m,x=round(float(x),2),y=round(float(y),3),z=round(float(z),2),g=float(g),c=c,**k))
for x_,z_,g in ((151.5,40,90),(151.5,62,90),(163,38,-90),(176,54,-60),(162,52,90),(170,105,0),(152.5,100,90),(176,116,180)): prop('vila/Banco',x_,z_,g,'caixa')
prop('cenarios/Placa',-34,-41,60,'poste'); prop('cenarios/Placa',CX+9.5,CZ+64,0,'poste'); prop('cenarios/Placa',8.0,15.5,20,'poste',True); prop('cenarios/Placa',-5.2,-35,10,'poste',True)
for a in (('cenarios/Barraca',-24,-49,115,'malha',1.25),('cenarios/Barraca',-27,-57,70,'malha',1.15),('cenarios/Arvore',-44,43,80,'tronco',1.5),('cenarios/Arvore',-25,-64,200,'tronco',1.6),('cenarios/Pedra',14,24,30,'malha',1.2),('cenarios/Pedra',-9.5,-47,200,'malha',1.1),('cenarios/Pedra',43,12,80,'malha',1.3)): prop(*a[:5],True,e=a[5])
prop('cenarios/Mirante',*MIR,-90,'malha',True,e=2.0,nome='mirante'); prop('cenarios/Ponte',-2,-18,90,'ponte',True,y=.55,ex=2.75,ey=1.15,ez=1.45,nome='ponte')
GRANDES=[]
for x_,z_,s in ((157,27,2.3),(165,34,2.5),(155,45,2.7),(169,42,2.6),(174,54,2.4),(157,60,2.6),(184,64,2.4),tuple(np.round(nt(3,6.3),1).tolist())+(2.3,),(154,103,2.5),(160,110,2.7),(169,114,2.8),(178,108,2.6),(186,113,2.8),(194,109,2.6),(190,100,2.4),(198,116,2.5),(172,104,2.3)):
    if PAR.buffer(-1.5).contains(Point(x_,z_)) and IG.distance(Point(x_,z_))>4: GRANDES.append((x_,z_,s))
# ---------- plantas
pol_=pol; pol=lambda d,P,f=255:pol_(d,P,f,1)
solo=lambda M_,x,z:M_[np.clip(((z-Z0)*S).astype(int),0,H_-1),np.clip(((x-X0)*S).astype(int),0,W_-1)]; oc=cam(); d=ImageDraw.Draw(oc); circ=lambda x,z,r:d.ellipse([(x-r-X0)*S,(z-r-Z0)*S,(x+r-X0)*S,(z+r-Z0)*S],fill=255)
for p in list(polis.values())+[IG,GI]: pol(d,p.buffer(7.0 if p is GI else 3.2))   # copa grande nao invade o telhado do ginasio
for a,b,v_,_,e in lotes: pol(d,Polygon([a,b,b+v_*3,a+v_*3]).buffer(1))
viv=gaussian_filter(np.array(oc)[::4,::4]/255.,9)
for p in (PIT.buffer(3),CEM,PAR): pol(d,p)
for q in props: circ(q['x'],q['z'],9 if 'Mirante' in q['m'] else 4.2 if 'Barr' in q['m'] or 'Ponte' in q['m'] else 2.4)
[pol(d,c_) for c_ in canteiros]; circ(*mun(NASC),5.5); circ(*mun((5,-76)),18); circ(*mun((12,-69)),6); oc=np.array(oc)>0; via=gaussian_filter((np.maximum(np.maximum(ter*(ter>.35),cal),tij)>.3).astype('f4'),5); veg={}
def planta(nome,sep,chance,regra,esc):
    xs,zs=np.meshgrid(np.arange(X0+6,X1-6,sep),np.arange(Z0+6,Z1-6,sep)); x=xs.ravel()+rng.uniform(-.46,.46,xs.size)*sep; z=zs.ravel()+rng.uniform(-.46,.46,xs.size)*sep; hh=bil(H,x,z); hr=hh-bil(NIV,x,z); i=bil(incl,x,z); r=bil(rio,x,z); ws=bil(w,x,z); pa=bil(pare,x,z); vv=viv[np.clip(((z-Z0)/2).astype(int),0,viv.shape[0]-1),np.clip(((x-X0)/2).astype(int),0,viv.shape[1]-1)]
    ok=~solo(oc,x,z)&(solo(via,x,z)<(.03 if sep>2 else .22))&((hr>.8)|(r>13))&(pa<.9)&regra(x,z,hr,i,r,ws,vv)&(rng.random(len(x))<chance(x,z,r,ws,vv)); veg.setdefault(nome,[]).extend(np.round(np.c_[x,hh-.04,z,rng.uniform(0,6.28,len(x)),rng.uniform(*esc,len(x))][ok],2).tolist())
    if sep>=9:
        for a,b in np.c_[x,z][ok]: q,t=map(int,U((a,b))); oc[max(0,t-4):t+5,max(0,q-4):q+5]=True
mata=lambda x,z:R1(x+70,z-20,.017)+.5*R2(x,z,.05)
# 0.7.0: densidade guiada pela cobertura real de 2025 (MapBiomas Col. 11, data/territorio.*, grade de 6 m no mesmo sistema do jogo).
# So muda QUANTO nasce em cada lugar; sem os arquivos, fica como era (fator 1).
def _cobertura():
    import gzip
    try: tj=json.load(open(G+'/data/territorio.json',encoding='utf-8')); raw=gzip.decompress(open(G+'/data/territorio.bin','rb').read())
    except OSError: return None
    nx_,nz_=tj['grade']['tamanho']; return np.frombuffer(raw,np.uint8).reshape(-1,nz_,nx_)[tj['anos_cobertura'].index(2025)],tj['grade']['origem'],tj['grade']['passo_m']
COB=_cobertura()
def real(x,z,f):
    if COB is None: return np.ones(np.shape(x))
    c,o,p=COB; k=np.clip(((np.asarray(z)-o[1])//p).astype(int),0,c.shape[0]-1); i=np.clip(((np.asarray(x)-o[0])//p).astype(int),0,c.shape[1]-1)
    return np.vectorize(lambda v:f.get(int(v),1.0),otypes=['f8'])(c[k,i])
ARV={3:1.6,4:.82,15:.35}      # mata, cerrado (savana), pasto; o total fica parecido com o de antes
CAC={3:.3,4:1.15,15:.8}; SAM={3:2.2,4:.8,15:.6}
el=lambda x,z,a,b,c,d:1-ss(.55,1.1,np.hypot((x-a)/c,(z-b)/d)); campo=lambda x,z:np.maximum(el(x,z,-95,25,115,105),el(x,z,-185,-110,105,90))      # pastos da foto aerea (iguais no terreno.gdshader)
den=lambda b:(lambda x,z,r,ws,vv:b*real(x,z,ARV)*(1-.85*campo(x,z))*(.25+.75*ss(-.15,.45,mata(x,z)+ws*.35+.5*(1-ss(8,24,r))+.45*ss(-230,-330,x)+.5*ss(185,215,x)*ss(75,45,z)))*(1-.45*ss(.02,.3,vv)))
for t,s,k_ in (('Arvore_A',11.5,.95),('Arvore_B',13.5,.9),('Arvore_C',12.5,.95)): planta('natureza/'+t,s,den(k_),lambda x,z,h,i,r,ws,vv:i<.62,(1.3,2.3))
planta('natureza/Cacto_Leve',19,lambda x,z,r,ws,vv:.5*real(x,z,CAC)*(mata(x,z)<.1),lambda x,z,h,i,r,ws,vv:(i<.5)&(r>17)&(vv<.12),(.7,1.4)); planta('natureza/Arbusto',7,lambda x,z,r,ws,vv:.10+.22*ws,lambda x,z,h,i,r,ws,vv:i<.7,(.6,1.35))
for k in 'ABC': planta('natureza/Pedra_'+k,9,lambda x,z,r,ws,vv:.03+.10*ws+.35*(r<10)*(ws>.4),lambda x,z,h,i,r,ws,vv:(i<.9)&(vv<.2),(.5,1.9))
planta('natureza/Samambaia',3.2,lambda x,z,r,ws,vv:.28*real(x,z,SAM)*ws*((r<17)|(mata(x,z)>.2)),lambda x,z,h,i,r,ws,vv:(ws>.3)&(i<.8),(.7,1.5))
for k,o in (('Flor_Amarela',0),('Flor_Roxa',40)): planta('natureza/'+k,4,lambda x,z,r,ws,vv:.5*(R3(x,z+o,.06)>.35),lambda x,z,h,i,r,ws,vv:i<.5,(.9,1.5))
for ic,c_ in enumerate(canteiros):   # jardim da praca
    a,b,c2,d2=c_.bounds
    for k in range(int(c_.area*1.3)):
        x_,z_=rng.uniform(a,c2),rng.uniform(b,d2)
        if c_.buffer(-.5).contains(Point(x_,z_)): nome=(('Flor_Roxa','Flor_Amarela','Samambaia','Flor_Amarela','Arbusto','Flor_Roxa','Flor_Roxa') if ic<NG else ('Arbusto','Samambaia','Flor_Amarela','Arbusto','Samambaia','Samambaia','Flor_Roxa'))[k%7]; veg['natureza/'+nome].append([round(x_,2),round(TERRA[ic] or at(x_,z_),2),round(z_,2),round(k*1.7%6.28,2),round(float(rng.uniform(.55,.8) if nome=='Arbusto' else rng.uniform(1,1.5)),2)])
for k,(x_,z_,s) in enumerate(GRANDES): veg['natureza/Arvore_'+'ACA'[k%3]].append([x_,round(at(x_,z_)-.05,2),z_,k*1.3%6.28,round(s*1.08,2)])
L=veg['paredao/Pedra']=[]
for k in range(330):           # acompanham a ferradura, menos na boca da queda
    x=rng.uniform(-54,54)
    if abs(x)<9.2: continue
    bz=-91+min((x/22)**2*9,26); t=rng.uniform(-.06,1.0); a,b=mun((x,bz-.3-4.6*t+rng.normal(0,.5))); y=at(a,b); s=rng.uniform(2.6,5.2)
    if y-LW<-1.2 or (abs(x)<22 and y-LW<.2 and rng.random()<.5): continue
    L.append([round(a,2),round(y-.35*s,2),round(b,2),round(rng.uniform(0,6.28),2),round(s,2)])
for k in range(13):            # volta da nascente
    a=k/13*6.283
    if abs(a-4.7)<.45: continue
    x,z=mun((NASC[0]+np.cos(a)*3.5,NASC[1]+np.sin(a)*3.5)); veg['natureza/Pedra_'+'ABC'[k%3]].append([round(x,2),round(at(x,z)-.25,2),round(z,2),round(a*3,2),round(rng.uniform(.8,1.5),2)])
    for _ in range(2): q=a+rng.normal(0,.2); r=rng.uniform(4.2,5.4); x,z=mun((NASC[0]+np.cos(q)*r,NASC[1]+np.sin(q)*r)); veg['natureza/Samambaia'].append([round(x,2),round(at(x,z),2),round(z,2),round(q*5,2),round(rng.uniform(1,1.6),2)])
def lado(P,t,d): i=t*(len(P)-1); k=int(min(i,len(P)-2)); p=P[k]+(P[k+1]-P[k])*(i-k); e=P[k+1]-P[k]; e=e/np.hypot(*e); return p[0]-e[1]*d,p[1]+e[0]*d
RC=next(q for q,_,_,n in RUAS if 'Cemit' in n and q[:,0].min()<-250); RC=RC if RC[0][0]>RC[-1][0] else RC[::-1]; R2_=next(q for q,_,_,n in RUAS if 'Cemit' in n and q[:,0].max()>0); R2_=R2_ if R2_[0][0]>R2_[-1][0] else R2_[::-1]; lixo=[]
for k,(P,t,dd) in enumerate([(RC,t,d_) for t,d_ in ((.12,3.9),(.34,-4),(.55,3.9),(.78,-3.9))]+[(mun(TRILHA),t,d_) for t,d_ in ((.10,2.6),(.24,-2.8),(.42,-2.6),(.74,2.8),(.90,-2.7))]): x,z=lado(P,t,dd); lixo.append(dict(id='lixo%d'%k,m='lixo/'+('Garrafa','Lata','Saco')[k%3],x=round(x,2),z=round(z,2),y=round(at(x,z),2),g=k*50))
rz=mun(RIACHO); riacho=[[round(a,2),round(LW+3.05*(1-T)-.02,3),round(b,2)] for (a,b),T in zip(rz,np.linspace(0,1,len(rz)))]; PT=lambda x,z:[round(float(x),2),round(at(x,z),2),round(float(z),2)]; L_=lambda a:PT(*mun(a))
CAMINHO=np.vstack([[(146,46),(143,14),(136,-8),(122,-25)],R2_,RC,mun(TRILHA)[1:]]); mi=L_(MIR)
json.dump(dict(origem=[X0,Z0],celulas=[NX,NZ],passo=P_,serra=[CX,round(LW,3),CZ],inicio=PT(149,46),pontos=dict(nascente=L_(NASC),cachoeira=L_((-11,-70)),mirante=mi,ponte=L_((-2,-8)),vila=PT(149,60)),riacho=riacho,nascente_agua=round(LW+3.0,3),caminho=CAMINHO.round(1).tolist(),props=props,placas=placas,lixo=lixo,plantas=veg,malhas=ind),open(G+'/data/mapa.json','w'),separators=(',',':'))
print({k:len(v_) for k,v_ in veg.items()}); print('caminho m',round(LineString(CAMINHO).length),'nascente',L_(NASC),'cachoeira',L_((-11,-70)),'mirante',mi)
# ---------- mini mapa
T3=lambda s:K.hx(s)*255; r2=lambda a:np.array(Image.fromarray(a.astype('f4')).resize((W_//S,H_//S),Image.BOX)); mx,mz=px[::2,::2],pz[::2,::2]; C=np.ones(mx.shape+(3,))*T3('#86b05c')+(R2(mx,mz,.12)*8)[...,None]
for a,c in ((r2(rocha),'#8b8078'),(r2(ter),'#d9b98a'),(r2(areia),'#e0cf9e'),(r2(cal),'#cfc9bd'),(r2(cim),'#ddd8cc'),(r2(tij),'#c98563')): a=a[...,None].clip(0,1); C=C*(1-a)+T3(c)*a
C*=(1+np.clip(-(r2(rs(gx))+r2(rs(gz)))*.35,-.28,.22))[...,None]; ag=r2(((hp<.03)&((rr<10)|(poco<19))).astype('f4'))[...,None]; C=C*(1-ag)+T3('#4aa8dc')*ag; im=Image.fromarray(C.clip(0,255).astype('u1')).resize((W_,H_),Image.BICUBIC); d=ImageDraw.Draw(im)
for t in 'ABC':
    for x,y,z,_,s in veg['natureza/Arvore_'+t]: a,b=U((x,z)); r=2.6*s; d.ellipse([a-r,b-r,a+r,b+r],fill='#4f8439')
ct=lambda P,**k:d.polygon([U(q) for q in P.exterior.coords],**k)
for p in polis.values(): ct(p,fill='#c8623f',outline='#8f3f26')
ct(GI,fill='#d2304c',outline='#8a1c30'); ct(IG,fill='#fffdf5',outline='#d8a50f',width=3); ct(CEM,outline='#f4f2ea',width=2); ct(PIT,outline='#f4f2ea',width=2); d.line([U((x,z)) for x,_,z in riacho],fill='#4aa8dc',width=5)
for q in props:
    if 'Mirante' in q['m'] or 'Ponte' in q['m']: a,b=U((q['x'],q['z'])); r=7; d.rectangle([a-r,b-r,a+r,b+r],fill='#9a6436',outline='#5e3a1c',width=2)
im.save(G+'/textures/minimapa.png'); d.line([U(p) for p in CAMINHO],fill='red',width=2); im.save('v/minimapa.png')
# ---------- texturas de chao
def fbm(seed,o,T=512):
    g=np.random.default_rng(seed); r=np.hypot(np.fft.fftfreq(T)[:,None]*T,np.fft.fftfreq(T)[None]*T); Wf=np.fft.fft2(g.normal(size=(T,T))); a=0
    for c,k in o: q=np.real(np.fft.ifft2(Wf*np.exp(-((r-c)/(c*.5))**2))); a=a+k*q/q.std()
    return a/a.std()
def tex(nm,c,amp,s,o): a=fbm(s,o); b=fbm(s+50,((6,1),(12,.5))); q=np.stack([T3(c)[i]*(1+amp*a*.5+amp*b*(.35,.25,.15)[i]) for i in range(3)],-1); Image.fromarray(q.clip(0,255).astype('u1')).save(G+f'/textures/{nm}.png')
tex('grama','#7d9c4c',.10,1,((10,.7),(40,1),(90,.8))); tex('terra','#b99a78',.11,2,((6,1),(20,.6),(70,.7))); tex('rocha','#9c8270',.15,3,((3,1),(7,.8),(22,.6),(80,.4))); tex('areia','#d3ba8a',.06,4,((20,.5),(90,1)))
