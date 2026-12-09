"""Constroi as casas de Itaitu: contorno real + fachadas no jeito das fotos da vila.
Tudo vira malha por bloco, com a cor no vertice e o tipo de material no alfa."""
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
REBOCO,TELHA,MADEIRA,AZULEJO,ONDA,TIJOLO,CIMENTO,LISO,VIDRO,PEDRA,ZINCO=range(11)
A=np.array
def hx(s): return A([int(s[i:i+2],16) for i in (1,3,5)],float)/255
LAJE=11
class Malhas:
    """junta as pecas por bloco; col guarda a colisao simples"""
    def __init__(s,x0,z0,bloco): s.x0,s.z0,s.b=x0,z0,bloco; s.m={}; s.col={}
    def chave(s,x,z): return int((x-s.x0)//s.b),int((z-s.z0)//s.b)
    def poe(s,k,P,N,UV,F,cor,tipo):
        P=np.asarray(P,float); n=len(P); L=s.m.setdefault(k,dict(p=[],n=[],u=[],c=[],f=[],q=0)); cor=np.broadcast_to(hx(cor) if isinstance(cor,str) else A(cor),(n,3))
        L['p'].append(P); L['n'].append(np.broadcast_to(N,(n,3))); L['u'].append(np.asarray(UV,float)); L['c'].append(np.c_[cor*255,np.full(n,tipo*16+8)]); L['f'].append(np.asarray(F).reshape(-1)+L['q']); L['q']+=n
    def bate(s,k,T): s.col.setdefault(k,[]).append(np.asarray(T,float).reshape(-1,3))
class Quadro:
    """eixos locais da peca: u ao longo da fachada, v para fora (rua), y para cima"""
    def __init__(s,M,o,u,base,k=None):
        s.M=M; s.o=A([o[0],base,o[1]],float); s.u=A([u[0],0,u[1]],float); s.v=A([-u[1],0,u[0]],float); s.y=A([0,1.,0]); s.k=k or M.chave(*o)   # de frente para a fachada, u vai para a direita
    def w(s,u,v,y): return s.o+np.multiply.outer(u,s.u)+np.multiply.outer(v,s.v)+np.multiply.outer(y,s.y)
    def quad(s,a,b,c,d,cor,t,uv=None):
        P=A([s.w(*q) for q in (a,b,c,d)]); n=np.cross(P[1]-P[0],P[3]-P[0]); l=np.linalg.norm(n)
        if l<1e-9: n=np.cross(P[2]-P[1],P[3]-P[1]); l=np.linalg.norm(n)+1e-9
        e1,e2=np.linalg.norm(P[1]-P[0]),np.linalg.norm(P[3]-P[0]); uv=uv or [(a[0]+a[1],a[2]),(b[0]+b[1],b[2]),(c[0]+c[1],c[2]),(d[0]+d[1],d[2])]
        if abs(n[1])/l>.7: uv=[(q[0],q[1]) for q in (a,b,c,d)]
        s.M.poe(s.k,P,n/l,uv,[0,2,1,0,3,2],cor,t)          # frente = sentido horario no Godot
    def poli(s,pts,v,cor,t):
        """poligono convexo na fachada (u,y), virado para fora"""
        P=A([s.w(a,v,b) for a,b in pts]); n=len(pts); s.M.poe(s.k,P,s.v,[(a,b) for a,b in pts],[q for i in range(1,n-1) for q in (0,i+1,i)],cor,t)
    def caixa(s,u0,u1,v0,v1,y0,y1,cor,t,faces='fblrtd'):
        Q=dict(f=((u0,v1,y0),(u1,v1,y0),(u1,v1,y1),(u0,v1,y1)),b=((u1,v0,y0),(u0,v0,y0),(u0,v0,y1),(u1,v0,y1)),l=((u0,v0,y0),(u0,v1,y0),(u0,v1,y1),(u0,v0,y1)),r=((u1,v1,y0),(u1,v0,y0),(u1,v0,y1),(u1,v1,y1)),t=((u0,v1,y1),(u1,v1,y1),(u1,v0,y1),(u0,v0,y1)),d=((u0,v0,y0),(u1,v0,y0),(u1,v1,y0),(u0,v1,y0)))
        for f in faces: s.quad(*Q[f],cor,t)
    def bate_caixa(s,u0,u1,v0,v1,y0,y1,rampa=0):
        P=lambda u,v,y:s.w(u,v,y); T=[]
        def q(a,b,c,d): T.extend([P(*a),P(*b),P(*c),P(*a),P(*c),P(*d)])
        r=rampa
        q((u0,v1+r,y0),(u1,v1+r,y0),(u1,v1,y1),(u0,v1,y1)); q((u1,v0,y0),(u0,v0,y0),(u0,v0,y1),(u1,v0,y1)); q((u0-r,v0,y0),(u0-r,v1,y0),(u0,v1,y1),(u0,v0,y1)); q((u1+r,v1,y0),(u1+r,v0,y0),(u1,v0,y1),(u1,v1,y1)); q((u0,v1,y1),(u1,v1,y1),(u1,v0,y1),(u0,v0,y1)); s.M.bate(s.k,T)
    def telhado(s,u0,u1,v0,y0,v1,y1,tom,onda=.30):
        """agua do telhado em telha canal: de (v0,y0) na cumeeira ate (v1,y1) no beiral"""
        n=max(2,int(round((u1-u0)/onda*2))); u=np.linspace(u0,u1,n+1); z=A([0,1.])[np.arange(n+1)%2]*.085; L=np.hypot(v1-v0,y1-y0); sg=np.sign(v1-v0); nn=(sg*(y0-y1)*s.v+abs(v1-v0)*s.y)/L
        P=np.concatenate([s.w(u,np.full(n+1,v),y+z) for v,y in ((v0,y0),(v1,y1))]); N=np.tile(nn,(2*n+2,1)); UV=np.concatenate([np.c_[u,np.full(n+1,0.)],np.c_[u,np.full(n+1,L)]]); g=np.random.default_rng(int(abs(s.o[0]*31+s.o[2]*17))); c=hx(tom)*(g.uniform(.86,1.1,(n+1,1))); F=[]
        for i in range(n):
            a,b,d,e=i,i+1,n+1+i,n+2+i; F+=[a,b,e,a,e,d] if sg>0 else [a,e,b,a,d,e]
        s.M.poe(s.k,P,N,UV,F,np.tile(c,(2,1)).clip(0,1),TELHA)
        # testa do beiral e forro
        e=A([s.w(a,v1,y1+b) for a,b in zip(u,z)]); q=A([s.w(a,v1,y1-.05) for a in u]); F=[]
        for i in range(n): a,b,d,f=i,i+1,n+1+i,n+2+i; F+=[a,b,f,a,f,d] if sg>0 else [a,f,b,a,d,f]
        s.M.poe(s.k,np.r_[e,q],s.v*sg,np.r_[np.c_[u,z],np.c_[u,z*0]],F,hx(tom)*.62,LISO)
        a,b=(u0,v1,y1-.05),(u1,v1,y1-.05); c_,d_=(u1,v0,y0-.05),(u0,v0,y0-.05); s.quad(*((d_,c_,b,a) if sg>0 else (c_,d_,a,b)),'#6b4a33',MADEIRA)
def abertura(q,u,y0,w,h,mad,mold,porta=False,arco=False,folhas=2,vidro=False):
    """porta ou janela de madeira com moldura"""
    t=.10; z=.07; topo=y0+h; e=.012
    if arco:
        n=9; f=.30 if arco is True else arco; ar=lambda r,k:[(u+np.cos(a)*(w/2+r),topo-f+np.sin(a)*(f+r)) for a in np.linspace(0,np.pi,k)]; b=0 if porta else -t; q.poli([(u-w/2-t,y0+b),(u+w/2+t,y0+b)]+ar(t,n),.035,mold,REBOCO); q.poli([(u-w/2,y0),(u+w/2,y0)]+ar(0,n),.05,mad,VIDRO if vidro else MADEIRA)
    else:
        q.caixa(u-w/2-t,u-w/2,0,z,y0,topo+t,mold,REBOCO,'flr'); q.caixa(u+w/2,u+w/2+t,0,z,y0,topo+t,mold,REBOCO,'flr'); q.caixa(u-w/2,u+w/2,0,z,topo,topo+t,mold,REBOCO,'fd'); q.quad((u-w/2,e,y0),(u+w/2,e,y0),(u+w/2,e,topo),(u-w/2,e,topo),mad,VIDRO if vidro else MADEIRA)
        if not porta: q.caixa(u-w/2-t*1.5,u+w/2+t*1.5,0,z+.05,y0-t,y0,mold,REBOCO,'fltrd')
        if not vidro:
            g=.035; m=A(hx(mad) if isinstance(mad,str) else mad)
            for k in range(folhas):
                a=u-w/2+w*k/folhas+g; b=u-w/2+w*(k+1)/folhas-g
                for c,d in (((.06,.36),(.42,.94)) if porta else ((.07,.47),(.53,.93))): q.caixa(a+.05,b-.05,e,.035,y0+h*c,y0+h*d,np.clip(m*1.12,0,1),LISO,'flrt')
def casa(q,w,d,est,chao,g):
    """lote: frente na linha v=0, fundos em v=-d. chao(u,v)= altura do terreno relativa a base"""
    h=est.get('h',3.25); cor=est['cor']; mad=est['mad']; mo=est.get('mold','#f3efe4'); barra=est.get('barra'); bh=est.get('bh',.65); tk=est.get('tipo',REBOCO); bk=est.get('btipo',REBOCO); tom=est.get('tom','#a95f3d'); W=w/2; fundo=min(0,min(chao(a,b) for a in (-W,W) for b in (0,-d)))-.4; plat=est.get('plat',0)
    q.quad((-W,0,fundo),(W,0,fundo),(W,0,h),(-W,0,h),cor,tk)
    for s in (1,-1):
        a,b=(W,0),(W,-d)
        if s<0: a,b=(-W,-d),(-W,0)
        q.quad((a[0],a[1],fundo),(b[0],b[1],fundo),(b[0],b[1],h),(a[0],a[1],h),cor,tk)
    q.quad((W,-d,fundo),(-W,-d,fundo),(-W,-d,h),(W,-d,h),cor,tk)
    if barra:
        z=.025
        q.caixa(-W-(z if est.get('livre') else 0),W+(z if est.get('livre') else 0),-d,z,fundo,bh,barra,bk,'ft'+('lr' if est.get('livre') else ''))
    pit=est.get('pit',.36); R=d/2*pit; b=est.get('beiral',.42)
    if plat:   # platibanda reta com recortes
        n=est.get('deg',0); q.caixa(-W,W,-.22,0,h,h+plat,cor,tk,'fblrt'); q.caixa(-W-.03,W+.03,-.24,.06,h+plat,h+plat+.09,mo,REBOCO,'fblrtd')
        if n: q.caixa(-W*.45,W*.45,-.22,.004,h+plat,h+plat+.42,cor,tk,'fblrt'); q.caixa(-W*.48,W*.48,-.24,.06,h+plat+.42,h+plat+.51,mo,REBOCO,'fblrtd')
        b=-.2;
    else: q.caixa(-W,W,0,.10,h-.16,h,mo if est.get('corn',1) else cor,REBOCO,'fd')
    y0=h+R; s=pit; x=.16 if est.get('livre') else .02
    q.telhado(-W-x,W+x,-d/2,y0,b,h-b*s,tom); q.telhado(-W-x,W+x,-d/2,y0,-d-.3,h-.3*s,tom)
    q.caixa(-W-x,W+x,-d/2-.13,-d/2+.13,y0,y0+.15,tom,LISO,'fbtlr')
    for s_ in (1,-1):   # oitao
        P=[(s_*W,0,h),(s_*W,-d,h),(s_*W,-d/2,y0)]
        if s_<0: P=[P[1],P[0],P[2]]
        q.quad(P[0],P[1],P[2],P[2],cor,tk)
    # porta e janelas: o plano vem pronto (foto) ou e sorteado pela largura
    pl=est.get('plano')
    if not pl:
        n=max(2,int(w/2.15)); iv=w/n; p=est.get('p',int(g.integers(0,n))); pl=[('p' if i==p else 'j',-W+iv*(i+.5)) for i in range(n)]
    ar=est.get('arco',False); fo=est.get('folhas',2)
    for t,u in pl:
        if t=='p': abertura(q,u,.02,est.get('pw',1.0),2.25,mad,mo,True,ar,1 if est.get('pw',1)<1 else fo)
        elif t=='j': abertura(q,u,est.get('jy',1.0),est.get('jw',.95),est.get('jh',1.3),est.get('jan',mad),mo,False,ar,fo)
        elif t=='v': abertura(q,u,.1,2.3,2.4,'#4a5a62','#5c3a24',True,False,1,True)
    if est.get('lado'):   # janelas na parede do lado (esquina)
        for s_ in est['lado']:
            o=q.w(s_*W,0,0) if s_>0 else q.w(-W,-d,0); u=-q.v if s_>0 else q.v; z=Quadro(q.M,(o[0],o[2]),(u[0],u[2]),q.o[1],q.k); n=int(d/2.1)
            for i in range(n): abertura(z,d*(i+.5)/n,est.get('jy',1.0),.75,1.35,est.get('jan',mad),mo,False,ar,fo)
            z.caixa(0,d,0,.1,h-.16,h,mo,REBOCO,'fd')
    c=est.get('calc',1.35); ck=est.get('ctipo',CIMENTO); cc=est.get('ccor','#a8a296'); fr=min(chao(-W,c),chao(W,c),0)-.3
    q.caixa(-W,W,0,c,fr,0.0,cc,ck,'flrt'); q.caixa(-W,W,c-.14,c+.02,fr,.012,'#dcd6c8',CIMENTO,'flrt')
    q.bate_caixa(-W,W,0,c,fr,0,.55)
    if est.get('varanda'):
        v=c-.12; hp=2.45; pc=est.get('pilar','#f2efe8'); q.telhado(-W,W,.0,h-.12,v+.35,hp+.1,est.get('tom2','#c4683f')); q.caixa(-W,W,v-.08,v+.06,hp-.12,hp+.02,'#7a5233',MADEIRA)
        for i in range(4): u=-W+.12+(w-.24)*i/3; q.caixa(u-.07,u+.07,v-.08,v+.06,0,hp-.1,pc,LISO if pc[1]>'a' else MADEIRA,'fblr')
        if est.get('guarda'):
            for i in (0,2):
                a=-W+.19+(w-.24)*i/3; e=a-.14+(w-.24)/3
                for y in (.15,.95): q.caixa(a,e,v-.05,v+.03,y,y+.09,'#b07a3c',MADEIRA,'fbtd')
                for k in range(5): r=a+(e-a)*k/4; q.caixa(r-.03,r+.03,v-.04,v+.02,.2,.95,'#b07a3c',MADEIRA,'fblr')
    q.bate_caixa(-W,W,-d,0,fundo,h+R*.6)
PAL=[('#f4f1e8','#2f62a8','#f3efe4','#3f78b0'),('#f2ede0','#3f7a4a','#f3efe4','#4f8a5b'),('#e7b84c','#6b4128','#f6f0df','#b5742a'),('#7fb7cf','#f2efe6','#f6f3ea','#4b7fa3'),('#e79a7c','#2f6b46','#f5eee0',None),('#8fc79a','#6f4c31','#f3efe4','#6aa277'),('#e8c3bd','#7d5a36','#f3efe4',None),('#c9423c','#e7d6a4','#f0e3c4','#e9dfc0'),('#efa055','#f1e6cf','#f6efe0','#e8d4a0'),('#d7c3a0','#8a5a36','#f2ebdc',None),('#a9d3cf','#f4f1e8','#f6f3ea','#79b3ae'),('#f4f1e8','#8a3f2a','#e9c45a','#d9a441'),('#b9b3a6','#8d5a34','#d8d2c4',None),('#3f5fae','#e8c03c','#e7dcb8',None),('#d98a9a','#5d3b2a','#f5ece4',None),('#9fc06a','#4a3327','#f4f1e8',None)]
TONS=['#a95f3d','#b5683f','#9a5a40','#8f5840','#c06c42','#7f5443','#c97a50']
def sorteio(g):
    c,m,mo,b=PAL[g.integers(len(PAL))]; e=dict(cor=c,mad=m,mold=mo,barra=b,h=float(g.uniform(3.0,3.6)),tom=TONS[g.integers(len(TONS))],pit=float(g.uniform(.32,.42)),folhas=int(g.integers(1,3)))
    r=g.random()
    if r<.16: e.update(plat=float(g.uniform(.5,.9)),deg=int(g.integers(0,2)))
    elif r<.26: e.update(varanda=1,calc=2.0)
    elif r<.31: e.update(cor='#b5633f',tipo=TIJOLO,barra=None,mold='#b9b1a4',corn=0)
    elif r<.36: e.update(arco=True)
    if b and g.random()<.12: e.update(btipo=AZULEJO,barra='#1d1d22',bh=.95)
    return e
# ---------- fachadas das fotos
F=dict(
 cinza=dict(cor='#b9b7b0',mad='#9db5a0',mold='#a9b8a6',barra='#a9bfa8',bh=.4,h=3.5,plat=.9,deg=1,jh=1.55),
 pessego=dict(cor='#e59478',mad='#256b48',mold='#e59478',h=3.2,plat=.9,deg=1,plano=[('p',-1.1),('p',.9)]),
 bege=dict(cor='#dcc09a',mad='#f0ebdf',mold='#e9d6b6',h=3.1,plat=.55),
 agua=dict(cor='#a6dbd3',mad='#f4f3ec',mold='#f4f3ec',barra='#7cbcb3',h=3.2),
 amarela=dict(cor='#f0c53a',mad='#3a2c25',mold='#f7efd2',h=3.2),
 confeitaria=dict(cor='#cbc4b6',mad='#5c3a24',mold='#5c3a24',h=3.35,plano=[('v',0)],tom='#d9a58c',placa='Confeitaria'),
 lojinha=dict(cor='#2f93c4',mad='#d8316b',mold='#f0d62e',h=3.25,plano=[('p',-1.9),('j',1.2)],tom='#d9a58c',placa='Lojinha',jw=1.3,ctipo=CIMENTO,ccor='#c3cdd0'),
 verdinha=dict(cor='#a5c878',mad='#4a3327',mold='#f4f3ec',h=3.1,plano=[('p',-.9),('j',.9)],tom='#c98a6c',jw=.8),
 restaurante=dict(cor='#f5f4ef',mad='#3b3531',mold='#c9c4b8',h=3.2,plat=.5,placa='Restaurante'),
 vinho=dict(cor='#5c2136',mad='#1f6a45',mold='#f6f4ee',h=3.5,arco=.28,tom='#6f5145',plano=[('p',-5.0),('p',-2.9),('j',-.6),('j',1.4),('j',2.7),('j',4.0),('j',5.3)],jw=.85,jh=1.25,jy=1.15,ccor='#b98a68'),
 creme=dict(cor='#ebe2cb',mad='#4f3a2c',mold='#d9cdb0',h=3.0),
 cultura=dict(cor='#55b05f',mad='#f0b21f',mold='#f3f1ea',h=3.5,folhas=2,jw=1.25,jh=1.65,jy=.75,tom='#a5573a',plano=[('j',-5.4),('j',-3.9),('p',-2.5),('j',-.7),('j',1.8),('j',4.6)],placa='Casa de Cultura'),
 correios=dict(cor='#f5f5f1',mad='#2b86bd',mold='#2b86bd',barra='#2b79ad',bh=.75,h=3.6,jw=.75,jh=1.55,tom='#7d6a5a',plano=[('j',-4.6),('j',-2.7),('j',-.8),('j',1.1),('p',4.0)],pw=1.4),
 anil=dict(cor='#2c3f9a',mad='#f4f4f2',mold='#f4f4f2',h=3.1,jw=1.5,jh=1.1,plano=[('p',-3.4),('j',-1.1),('j',1.1),('p',3.6)],tom='#c9744a'),
 cantinho=dict(cor='#3a62ae',mad='#f2bd1c',mold='#e8e0c2',h=3.1,plat=.45,plano=[('p',-3.0),('p',-1.1),('p',.9),('j',2.9)],jw=.8,tom='#cf7a4c'),
 torre=dict(cor='#f6f6f2',mad='#1f4fa0',mold='#2d6a4a',h=3.1,tom='#b98058',jw=1.2,jh=1.2,barra=None),
 carmim=dict(cor='#c22a45',mad='#ecd6a0',mold='#e6c98f',barra='#e9dcab',bh=.95,h=3.3,tom='#8f5840'),
 laranja=dict(cor='#f09a4c',mad='#f1ead8',mold='#f3dfb8',barra='#ecdfae',bh=.9,h=3.1,tom='#d9703a'),
 cimento=dict(cor='#a9a59b',mad='#b06a35',mold='#a9a59b',h=3.0,tom='#b5633f',corn=0),
 azulejo=dict(cor='#f7f7f4',mad='#1c3da0',mold='#f7f7f4',barra='#17171c',btipo=AZULEJO,bh=1.05,h=3.15,tom='#8a5540',plano=[('j',-1.9),('j',.3),('p',2.5)],jy=1.08,jh=1.5,jw=1.0,ctipo=ONDA,ccor='#f1efe8',calc=1.8),
 ondas=dict(cor='#d81e1e',mad='#8d3b2c',mold='#8d3b2c',barra='#f1efe8',btipo=ONDA,bh=1.0,h=3.3,tom='#d2683f',varanda=1,calc=2.1,ctipo=ONDA,ccor='#f1efe8',plano=[('p',-3.3),('p',-.6),('p',1.9)]),
 rosa=dict(cor='#eec3cd',mad='#7d6138',mold='#eec3cd',h=3.0,tom='#8f5f45',plano=[('p',-1.1),('j',.9)],ctipo=ONDA,ccor='#f1efe8'),
 menta=dict(cor='#8fd3a4',mad='#6e5334',mold='#8fd3a4',h=3.0,tom='#9a6a4a',ctipo=ONDA,ccor='#f1efe8'),
 celeste=dict(cor='#e4eef4',mad='#5cb4d8',mold='#e4eef4',h=2.9,tom='#9a6a4a'),
 fole=dict(cor='#d8642c',mad='#1f7a35',mold='#1f7a35',h=3.0,tom='#8a4d35',corn=0,jw=.8,placa='Forró'),
 quintal=dict(cor='#e2421f',mad='#f1ede2',mold='#f6f1e6',h=3.3,tom='#8f7358',varanda=1,guarda=1,pilar='#b07a3c',calc=1.9,tom2='#c97e5c',plano=[('j',-2.3),('p',.1),('j',2.3)]))
FILAS={148:[('cinza',9.2),('pessego',5),('bege',9.4),('agua',6),('amarela',5.6),('confeitaria',5),('lojinha',7.4),('verdinha',5),('restaurante',5.8),('vinho',13.6)],
 128:[('anil',11),('correios',11.4),('cultura',13.4)],102:[('cantinho',8.6)],65:[('carmim',7.4),('laranja',5.2),('cimento',8.2),('azulejo',7.2)],45:[('ondas',9),('rosa',5.4),('menta',7.4),('celeste',6)],71:[('fole',9)],58:[('quintal',7.6)]}
def retalha(P): return [q for q in getattr(P,'geoms',[P]) if q.geom_type=='Polygon' and q.area>3]
def triang(P):
    T=shapely.constrained_delaunay_triangles(P); return [A(t.exterior.coords)[:3] for t in T.geoms]
def constroi(M,polis,ruas,alt,g):
    """polis: {indice: Polygon}. Devolve os lotes (para pintar o chao) e as placas"""
    RU=unary_union(ruas); lotes=[]; placas=[]; usados=[]
    def lote(a,b,d,est):
        """a->b: frente, com a rua do lado esquerdo de quem... (normal ja conferida)"""
        a,b=A(a,float),A(b,float); w=np.hypot(*(b-a)); u=(b-a)/w; c=(a+b)/2; v=A([-u[1],u[0]]); e=est.get('calc',1.35); f=[alt(*(a+(b-a)*t+v*e)) for t in (0,.25,.5,.75,1)]; base=float(np.mean(f)*.5+max(f)*.5)+.14
        q=Quadro(M,c,u,base); casa(q,w,d,est,lambda x,y:alt(*(c+u*x+v*y))-base,g); lotes.append((a,b,v,d,e)); n=est.get('placa')
        if n: p=q.w(est.get('px',0),.12,est['h']-.42+(est.get('plat',0) and .45)); placas.append(dict(t=n,x=round(p[0],2),y=round(p[1],2),z=round(p[2],2),g=round(float(np.degrees(np.arctan2(v[0],v[1]))),1)))
        # fundos do lote: mais baixos, ja dentro da casa
    def fila(a,b,prof,nomes,livre=(0,0),fim=False):
        a,b=A(a,float),A(b,float); L=np.hypot(*(b-a)); L_=list(nomes or []); t=0; R=[]
        while t<L-.1:
            if L_: n,w=L_.pop(0); e=dict(F[n])
            else: n=None; w=float(g.uniform(5.4,8.8)); e=sorteio(g)
            if L-t-w<4.2: w=L-t
            w=min(w,L-t); R.append((t,w,e,n)); t+=w
        if fim: R=[(L-t-w,w,e,n) for t,w,e,n in R[::-1]]
        for i,(t,w,e,n) in enumerate(R):
            if e.get('plano') and n and w<max(abs(p[1]) for p in e['plano'])*2+1.0: e.pop('plano')
            if (i==0 and livre[0]) or (i==len(R)-1 and livre[1]): e['livre']=1
            if n=='cultura': e['lado']=[1]
            lote(a+(b-a)*t/L,a+(b-a)*(t+w)/L,prof(t,w) if callable(prof) else prof,e)
    def frente(P,a,b):
        m=(a+b)/2; r=RU.interpolate(RU.project(Point(m))); d=A([r.x,r.y])-m; l=np.hypot(*d); u=(b-a)/np.hypot(*(b-a)); v=A([-u[1],u[0]]); return l,float(v@d/(l+1e-6))
    for i,P in polis.items():
        if P.area<9: continue
        P=shapely.geometry.polygon.orient(P.simplify(.6),-1)                  # sentido em que a normal (u[1],-u[0]) aponta para fora
        C=A(P.exterior.coords); v=C[1]-C[0]; v=A([-v[1],v[0]])/np.hypot(*v)
        if P.contains(Point(*((C[0]+C[1])/2+v*.3))): P=shapely.geometry.polygon.orient(P,1); C=A(P.exterior.coords)
        MR=P.minimum_rotated_rectangle; simples=P.area/MR.area>.80 and P.area<265 and i not in FILAS
        if simples:
            Q=A(shapely.geometry.polygon.orient(MR,1).exterior.coords); w0=Q[1]-Q[0]
            if MR.contains(Point(*((Q[0]+Q[1])/2+A([-w0[1],w0[0]])/np.hypot(*w0)*.3))): Q=Q[::-1]
            E=[(Q[k],Q[k+1],Q[(k+2)%4 if k+2>4 else k+2]) for k in range(4)]; nota=[frente(P,a,b)[0]-4*frente(P,a,b)[1] for a,b,_ in E]; k=int(np.argmin(nota)); a,b=Q[k],Q[k+1]; d=np.hypot(*(Q[(k+1)%4+1]-Q[(k+1)%4])); w=np.hypot(*(b-a))
            if P.area<26 or frente(P,a,b)[0]>26 and P.area<60: e=dict(cor='#b5633f' if g.random()<.5 else '#e6e0d2',tipo=TIJOLO if g.random()<.4 else REBOCO,mad='#7a5233',h=2.5,livre=1,corn=0,calc=.6); lote(a,b,d,e); continue
            if i in (203,): e=dict(F['torre'],lado=[-1,1],livre=1); lote(a,b,d,e); continue
            if w>11: fila(a,b,d,None,(1,1))
            else: lote(a,b,d,dict(sorteio(g),livre=1))
            continue
        E=[]
        for a,b in zip(C[:-1],C[1:]):
            L=np.hypot(*(b-a)); l,c=frente(P,a,b)
            if L>4.6 and l<17 and c>.55: E.append((l-L*.25,a,b))
        E.sort(key=lambda t:t[0]); us=[]; E=E or [(0,)+max(zip(C[:-1],C[1:]),key=lambda e:np.hypot(*(e[1]-e[0])))]; primeira=True
        for _,a,b in E:
            S=LineString([a,b]); r=S.difference(unary_union(us).buffer(.25)) if us else S
            for s in getattr(r,'geoms',[r]):
                if s.length<4.4: continue
                p,q_=A(s.coords[0]),A(s.coords[-1]); u=(q_-p)/s.length; v=A([-u[1],u[0]]); L=s.length; U=unary_union(us) if us else None
                def prof(t,w):
                    for d in np.arange(10.5,3.4,-.5):
                        R=Polygon([p+u*(t+.1),p+u*(t+w-.1),p+u*(t+w-.1)-v*d,p+u*(t+.1)-v*d])
                        if R.intersection(P).area>.93*R.area and (U is None or R.intersection(U).area<.8): break
                    us.append(Polygon([p+u*t,p+u*(t+w),p+u*(t+w)-v*d,p+u*t-v*d])); return float(d)
                nomes=FILAS.get(i) if primeira and L>7 else None
                if i==148 and nomes and abs(u[1])<.9: nomes=None
                if nomes: primeira=False
                fila(p,q_,prof,nomes,fim=i==102 and bool(nomes))
        for R in retalha(P.difference(unary_union(us).buffer(.05))):           # fundos
            R=R.simplify(.3).buffer(-.02)
            for R in retalha(R):
                c=R.representative_point(); k=M.chave(c.x,c.y); X=A(R.exterior.coords)[:-1]; y=[alt(*p) for p in X]; top=float(np.mean(y))+2.65; bo=min(y)-.4; cor=hx(('#d9d2c2','#c9bfae','#b5633f')[g.integers(3)] if i!=128 else '#55b05f'); s=1 if R.exterior.is_ccw else -1; T=[]
                for a,b in zip(X,np.roll(X,-1,0)):
                    if s>0: a,b=b,a
                    L=np.hypot(*(b-a))
                    if L<.05: continue
                    q=Quadro(M,(a+b)/2,(b-a)/L,0,k); n=q.v
                    if R.contains(Point(*((a+b)/2+n[[0,2]]*.1))): q=Quadro(M,(a+b)/2,(a-b)/L,0,k)
                    q.quad((-L/2,0,bo),(L/2,0,bo),(L/2,0,top),(-L/2,0,top),cor,REBOCO); q.caixa(-L/2,L/2,-.15,.04,top,top+.28,cor,REBOCO,'fbt'); T+=[q.w(-L/2,0,bo),q.w(L/2,0,bo),q.w(L/2,0,top),q.w(-L/2,0,bo),q.w(L/2,0,top),q.w(-L/2,0,top)]
                for t in triang(R):
                    if np.cross(np.r_[t[1]-t[0],0],np.r_[t[2]-t[0],0])[2]<0: t=t[::-1]
                    P3=np.c_[t[:,0],np.full(3,top+.05),t[:,1]]; M.poe(k,P3,A([0,1.,0]),t,[0,1,2],'#9c6a50',ZINCO); T+=list(P3)
                if T: M.bate(k,T)
    return lotes,placas
def igreja(M,o,u,w,L,alt):
    """Matriz de Itaitu pela foto: branca com amarelo, corpo central e duas naves laterais"""
    BR,AM='#f7f7f5','#f0bd16'; c=A(o,float); v=A([-u[1],u[0]]); base=max(alt(*(c+A(u)*a+v*b)) for a in (-w/2,0,w/2) for b in (0,-L/2,-L))+.25; q=Quadro(M,o,u,base); W=w/2; N=4.65; bo=-2.2
    def mural(u0,u1,v0,v1,h): q.caixa(u0,u1,v0,v1,bo,h,BR,REBOCO,'fblr')
    F_=-L*.60
    for a,b in ((-W,-N),(N,W)): mural(a,b,F_,0,5.7); mural(a,b,-L,F_,4.95); q.caixa(a,b,-.35,0,5.7,6.6,BR,REBOCO)
    mural(-N,N,F_,.25,7.95); mural(-N,N,-L,F_,7.2); q.caixa(-N,N,-.35,.25,7.95,8.4,BR,REBOCO); q.caixa(-N,N,-.35,.25,8.4,9.35,BR,REBOCO); q.caixa(-1.8,1.8,-.35,.25,9.35,10.35,BR,REBOCO)
    q.poli([(-1.8,10.35),(1.8,10.35),(1.1,10.62),(0,10.74),(-1.1,10.62)],.25,BR,REBOCO)
    for a,b,y in ((-N-.1,-1.8,9.35),(1.8,N+.1,9.35),(-1.95,1.95,10.35),(-W-.1,-N,6.6),(N,W+.1,6.6)): q.telhado(a,b,-.05,y+.14,.5 if abs(a)<N+.2 and y>7 else .28,y+.02,'#8b8f98',.24)
    q.caixa(-.07,.07,-.02,.12,10.7,11.85,AM,LISO); q.caixa(-.36,.36,-.02,.12,11.35,11.5,AM,LISO)
    q.caixa(-N-.03,N+.03,.25,.33,7.95,8.07,AM,REBOCO,'ftdlr')
    for a,b in ((-W-.03,-N),(N,W+.03)): q.caixa(a,b,0,.08,5.2,5.32,AM,REBOCO,'ftdlr')
    f=Quadro(M,tuple((q.w(0,.25,0))[[0,2]]),u,base,q.k)
    f.poli([(-.68,8.95),(-.68,8.45),(0,8.15),(.68,8.45),(.68,8.95)],.02,AM,REBOCO); f.poli([(-.56,8.85),(-.56,8.5),(0,8.26),(.56,8.5),(.56,8.85)],.03,'#2c2a2a',LISO)
    for x in (-.28,0,.28): f.caixa(x-.09,x+.09,.03,.1,8.48,8.68,'#8b7440',LISO)
    def jan(x,w_,y,h):
        abertura(f,x,y,w_,h,'#24463f',AM,False,w_/2,1,True); n=5 if h>2.3 else 4
        for i in range(1,n+1): f.caixa(x-w_/2,x+w_/2,.05,.075,y+(h-w_/2)*i/n-.03,y+(h-w_/2)*i/n+.02,AM,LISO,'f')
        for a in (-1/6,1/6): f.caixa(x+w_*a-.02,x+w_*a+.02,.05,.078,y,y+h-.12,AM,LISO,'f')
    jan(0,.86,4.1,2.8); jan(-2.5,.66,4.1,2.0); jan(2.5,.66,4.1,2.0); f.caixa(-3.1,3.1,0,.14,3.9,4.03,AM,REBOCO,'ftdlr')
    abertura(f,0,.0,1.6,3.05,AM,AM,True,.8,2); f.caixa(-.02,.02,.05,.07,0,2.9,'#9c7709',LISO,'f')
    for s in (-1,1): abertura(q,s*6.55,0,1.65,3.0,AM,AM,True,.5,2); q.caixa(s*6.55-.02,s*6.55+.02,.05,.07,0,2.8,'#9c7709',LISO,'f')
    for a,b,z in ((-N,-.92,.25),(.92,N,.25)): q.caixa(a,b,z,z+.03,-.6,.95,'#fbfaf5',PEDRA,'ft')
    for s in (-1,1):
        for a,b in ((N,6.55-.95),(6.55+.95,W)): q.caixa(*sorted((s*a,s*b)),0,.03,-.6,.95,'#fbfaf5',PEDRA,'ft')
    T='#a98468'; z=Quadro(M,o,tuple(v),base,q.k); F0=-L*.60      # u do quadro z = profundidade; F0 = onde comeca o fundo, mais baixo
    for a,b,k in ((F0,-.3,0.),(-L,F0,.75)):
        for s in (-1,1): z.telhado(a-.25,b,0,9.7-k,s*(N+.35),8.0-k,T); z.telhado(a-.25,b,s*N,6.75-k,s*(W+.35),5.75-k,T)
    for d,k in ((F0,0.),(-L,.75)):      # empenas viradas para o fundo
        q.quad((N,d,7.9-k),(-N,d,7.9-k),(0,d,9.65-k),(0,d,9.65-k),BR,REBOCO)
        for s in (-1,1): a,b=sorted((s*N,s*W)); ya,yb=(6.7-k,5.6-k) if s>0 else (5.6-k,6.7-k); q.quad((b,d,5.5-k),(a,d,5.5-k),(a,d,ya),(b,d,yb),BR,REBOCO)
    for s in (1,-1):
        a=0 if s>0 else -L; e=Quadro(M,tuple(q.w(s*W,a,0)[[0,2]]),tuple(A(v)*(-1 if s>0 else 1)),base,q.k); pos=lambda d:d if s>0 else L-d      # d = distancia da frente
        for d,tipo in ((4,'j'),(9,'p'),(14.5,'j'),(21,'p'),(27,'r')):
            if tipo=='r': abertura(e,pos(d),1.5,1.15,1.9,AM,'#e2ab12',False,False,2)
            else: abertura(e,pos(d),0 if tipo=='p' else 1.3,1.3,2.75 if tipo=='p' else 1.75,AM,'#e2ab12',tipo=='p',.4,2)
    q.caixa(-W-1.2,W+1.2,-L-1,2.2,bo,-.02,'#b3aca0',CIMENTO,'fblrt'); q.bate_caixa(-W-1.2,W+1.2,-L-1,2.2,bo,-.02,1.6); q.bate_caixa(-W,W,-L,0.1,bo,9)
    return base
def mureta(M,P,cor,alt,h=.45):
    """canteiro de alvenaria: mureta baixa pintada, com a terra um pouco abaixo da borda"""
    X=A(P.exterior.coords)[:-1]; a2=sum(X[i-1][0]*X[i][1]-X[i][0]*X[i-1][1] for i in range(len(X))); X=X if a2<0 else X[::-1]; topo=max(alt(*p) for p in X)+h
    for a,b in zip(X,np.roll(X,-1,0)):
        L=np.hypot(*(b-a)); u=(b-a)/L; m=(a+b)/2; q=Quadro(M,m,u,topo); q.caixa(-L/2-.08,L/2+.08,-.11,.11,-h-1,0,cor,REBOCO,'fblrt'); q.bate_caixa(-L/2-.08,L/2+.08,-.11,.11,-h-1,0)
    c=A([P.centroid.x,P.centroid.y]); q=Quadro(M,c,(1,0),topo-.1)
    for a,b in zip(X,np.roll(X,-1,0)):
        V=A([[c[0],topo-.1,c[1]],[a[0],topo-.1,a[1]],[b[0],topo-.1,b[1]]]); n=np.cross(V[1]-V[0],V[2]-V[0])[1]; M.poe(q.k,V,A([0,1.,0]),V[:,[0,2]],[0,1,2] if n<0 else [0,2,1],'#7d5a3c',CIMENTO); M.bate(q.k,list(V))
    return topo-.1
def palmeira(M,x,z,y,g):
    """touceira de palmeira-areca: troncos finos e folhas arqueadas"""
    q=Quadro(M,(x,z),(1,0),y)
    def tri(V,n,cor): V=A(V); k=len(V)//3; I=np.arange(k*3).reshape(-1,3); M.poe(q.k,np.r_[V,V],n,[(0,0)]*(6*k),np.r_[I,I[:,::-1]+3*k].ravel().tolist(),cor,LISO)
    for t in range(4):
        a=t*1.6+g.uniform(0,.8); dr=A([np.cos(a),0,np.sin(a)]); H=g.uniform(3.0,5.0); inc=g.uniform(.12,.28); b=A([x,y,z])+dr*.22; C=[b+dr*inc*H*(s**1.6)+A([0,H*s,0]) for s in np.linspace(0,1,6)]
        for i in range(5):
            r0,r1=.085-.008*i,.077-.008*i; V=[]
            for k in range(6): p=lambda c,r,k:c+A([np.cos(k*np.pi/3)*r,0,np.sin(k*np.pi/3)*r]); V+=[p(C[i],r0,k),p(C[i],r0,k+1),p(C[i+1],r1,k+1),p(C[i],r0,k),p(C[i+1],r1,k+1),p(C[i+1],r1,k)]
            tri(V,A([dr[0]*.5,.6,dr[2]*.5]),('#8d8a6a','#a3a05a')[i%2] if i<4 else '#7fa045')
        for f in range(9):
            b=f*2.4+g.uniform(-.2,.2); d=A([np.cos(b),0,np.sin(b)]); lado=A([-d[2],0,d[0]]); Lf=g.uniform(1.7,2.3); sobe=g.uniform(.5,1.5) if f%3 else 1.9; E=[C[-1]+d*Lf*s*(.9 if sobe<1.6 else .6)+A([0,sobe*Lf*(.62*s-.62*s*s*1.25),0]) for s in np.linspace(0,1,12)]; V=[]
            for i in range(1,11):
                w=.62*np.sin(np.pi*min(1,(i+1.2)/12.5))**.7; e=E[i+1]-E[i-1]; e/=np.linalg.norm(e)
                for sd in (-1,1): V+=[E[i]-e*.055,E[i]+e*.075,E[i]+lado*sd*w+e*w*.62-A([0,w*.34,0])]
            tri(V,A([d[0]*.25,.95,d[2]*.25]),('#4f8f35','#63a33c','#3f7d30')[f%3])
    q.bate_caixa(-.4,.4,-.4,.4,-.3,2.5)
def refletor(M,x,z,alt):
    """poste alto da praca com quatro refletores"""
    q=Quadro(M,(x,z),(1,0),alt(x,z)); q.caixa(-.11,.11,-.11,.11,-.4,5,'#8e9496',LISO,'fblr'); q.caixa(-.07,.07,-.07,.07,5,11.2,'#8e9496',LISO,'fblrt'); q.bate_caixa(-.15,.15,-.15,.15,-.4,5)
    for a,b in ((-.8,.8),): q.caixa(a,b,-.04,.04,11.0,11.08,'#6d7375',LISO); q.caixa(-.04,.04,a,b,11.0,11.08,'#6d7375',LISO)
    for a,b in ((-.8,0),(.8,0),(0,-.8),(0,.8)): q.caixa(a-.24,a+.24,b-.18,b+.18,11.08,11.26,'#5a5f62',LISO)
def ginasio(M,P,alt):
    Q=A(P.minimum_rotated_rectangle.exterior.coords); a,b,c=Q[0],Q[1],Q[2]
    if np.hypot(*(b-a))>np.hypot(*(c-b)): a,b,c=b,c,Q[3]
    w,L=np.hypot(*(b-a)),np.hypot(*(c-b)); u=(b-a)/w; v=A([-u[1],u[0]]);
    if (c-b)@v>0: a,b=b,a; u=-u; v=-v
    base=max(alt(*p) for p in Q)+.1; q=Quadro(M,(a+b)/2,u,base); W=w/2; n=12; an=np.linspace(0,np.pi,n+1); ar=[(-W*np.cos(t),5+2.6*np.sin(t)) for t in an]
    q.caixa(-W,W,-L,0,-3,0,'#cfc9ba',CIMENTO,'fblrt')                     # piso de cimento
    m=1.0; cl=lambda u0,u1,v0,v1: q.caixa(u0,u1,v0,v1,0,.012,'#f2efe6',LISO,'t')
    q.caixa(-W+m,W-m,-L+m,-m,0,.008,'#3f7e6e',LISO,'t')                    # quadra pintada
    e=.06; cl(-W+m,W-m,-m-e,-m); cl(-W+m,W-m,-L+m,-L+m+e); cl(-W+m,-W+m+e,-L+m,-m); cl(W-m-e,W-m,-L+m,-m); cl(-W+m,W-m,-L/2-e/2,-L/2+e/2)
    r=min(W-m,L/2-m)*.28; t_=np.linspace(0,2*np.pi,25)
    for i in range(24): x0,y0,x1,y1=r*np.cos(t_[i]),-L/2+r*np.sin(t_[i]),r*np.cos(t_[i+1]),-L/2+r*np.sin(t_[i+1]); cl(min(x0,x1)-e/2,max(x0,x1)+e/2,min(y0,y1)-e/2,max(y0,y1)+e/2)
    for s in (-1,1): a_=min(W-m,4.0); cl(-a_,a_,(-m-5) if s>0 else (-L+m+5)-e,(-m-5)+e if s>0 else (-L+m+5))    # area
    g=1.6   # mureta clara com faixa verde e uma entrada no meio de cada lado comprido
    for s in (-1,1):
        for v0,v1 in ((-L,-L/2-g),(-L/2+g,0)): q.caixa(s*W-.12,s*W+.12,v0,v1,0,1.0,'#ebe6d8',REBOCO); q.caixa(s*W-.13,s*W+.13,v0,v1,.75,.85,'#2f7a4e',LISO,'fblr'); q.bate_caixa(s*W-.12,s*W+.12,v0,v1,-.5,1.0)
    for v in (-L,0): q.caixa(-W,W,v-.12,v+.12,0,1.0,'#ebe6d8',REBOCO); q.caixa(-W,W,v-.13,v+.13,.75,.85,'#2f7a4e',LISO,'fblr'); q.bate_caixa(-W,W,v-.12,v+.12,-.5,1.0)
    for i in range(7):
        for s in (-1,1): y=-L*i/6; q.caixa(s*W-.2,s*W+.2,max(y-.2,-L),min(y+.2,0),0,5,'#d9d6cc',REBOCO)
    for i in range(n):
        (x0,y0),(x1,y1)=ar[i],ar[i+1]
        for e in (0,1): p=[(x0,.4,y0),(x1,.4,y1),(x1,-L-.4,y1),(x0,-L-.4,y0)]; q.quad(*(p if e==0 else p[::-1]),'#d2304c',ZINCO,[(0,x0),(0,x1),(L,x1),(L,x0)])
    for z in (0,-L):
        for e in (1,-1): pts=ar if e<0 else ar; P_=A([q.w(x,z,y) for x,y in pts]); q.M.poe(q.k,P_,q.v*e,[(x,y) for x,y in pts],[k for i in range(1,n) for k in ((0,i,i+1) if e>0 else (0,i+1,i))],'#c9485c',ZINCO)
def torre(M,x,z,alt,H=42):
    b=alt(x,z); q=Quadro(M,(x,z),(1,0),b); r=lambda y:1.9*(1-y/H)+.35; n=14; ys=np.linspace(0,H,n+1)
    def barra(p,k,e,cor):
        p,k=A(p,float),A(k,float); d=k-p; l=np.linalg.norm(d); d/=l; s=np.cross(d,A([.3,.2,.9])); s/=np.linalg.norm(s); t=np.cross(d,s); cs=[s*e,t*e,-s*e,-t*e]
        for i in range(4):
            a_,b_=cs[i],cs[(i+1)%4]; P=A([p+a_,p+b_,k+b_,k+a_]); nn=a_+b_; nn/=np.linalg.norm(nn); M.poe(q.k,P,nn,[(0,0)]*4,[0,2,1,0,3,2] if np.cross(P[1]-P[0],P[3]-P[0])@nn>0 else [0,1,2,0,2,3],cor,LISO)
    C_=[(-1,-1),(1,-1),(1,1),(-1,1)]; pt=lambda c,y:A([x+c[0]*r(y),b+y,z+c[1]*r(y)])
    for i in range(n):
        cor='#c9402e' if i//2%2==0 else '#e8e6e0'; y0,y1=ys[i],ys[i+1]
        for j in range(4): c,e=C_[j],C_[(j+1)%4]; barra(pt(c,y0),pt(c,y1),.07,cor); barra(pt(c,y0),pt(e,y1),.035,cor); barra(pt(c,y1),pt(e,y1),.035,cor)
    for y in (33,37,40): q.caixa(-.25,.25,r(y),r(y)+.2,y,y+1.6,'#eceae4',LISO); q.caixa(r(y),r(y)+.2,-.25,.25,y,y+1.6,'#eceae4',LISO)
    q.bate_caixa(-2.1,2.1,-2.1,2.1,-1,5)
    return barra
def carro(M,x,z,gr,cor,alt):
    a=np.radians(gr); u=(np.cos(a),-np.sin(a)); b=(alt(x+u[0]*1.2,z+u[1]*1.2)+alt(x-u[0]*1.2,z-u[1]*1.2))/2; q=Quadro(M,(x,z),u,b+.02); pf=[(-1.95,.35),(-2.0,.75),(-1.75,.98),(-1.35,1.02),(-.85,1.46),(.55,1.48),(1.15,1.02),(1.85,.88),(2.0,.62),(1.97,.35)]; W=.8
    for s in (1,-1):
        P=A([q.w(a_,s*W*(1 if y<1.1 else .84),y) for a_,y in pf]); c=A([q.w(0,s*W,.7)]); n=len(pf); q.M.poe(q.k,np.r_[c,P],q.v*s,[(0,0)]*(n+1),[k for i in range(n) for k in ((0,1+(i+1)%n,1+i) if s<0 else (0,1+i,1+(i+1)%n))],cor,LISO)
        for g_ in ([(-1.12,1.05),(-.3,1.05),(-.3,1.40),(-.80,1.40)],[(-.22,1.05),(.98,1.05),(.5,1.41),(-.22,1.40)]): P=A([q.w(a_,s*(W*(.99 if y<1.1 else .845)+.012),y) for a_,y in g_]); q.M.poe(q.k,P,q.v*s,[(0,0)]*4,[0,2,1,0,3,2] if s>0 else [0,1,2,0,2,3],'#1b2228',VIDRO)
        for x_ in (-1.25,1.25):
            t=np.linspace(0,2*np.pi,13)[:-1]
            for r,e,co in ((.31,.02,'#18181a'),(.19,.03,'#b9bcc0')): P=A([q.w(x_+np.cos(k)*r,s*(W+e),.31+np.sin(k)*r) for k in t]); q.M.poe(q.k,P,q.v*s,[(0,0)]*12,[k for i in range(1,11) for k in ((0,i+1,i) if s>0 else (0,i,i+1))],co,LISO)
    for (a0,y0),(a1,y1) in zip(pf[:-1],pf[1:]):
        w0,w1=[W*(1 if y<1.1 else .84) for y in (y0,y1)]; vid=(y0>1 and y1>1.4 and a0<-1) or (y0>1.4 and y1<1.1); q.quad((a0,w0,y0),(a1,w1,y1),(a1,-w1,y1),(a0,-w0,y0),'#1b2228' if vid else cor,VIDRO if vid else LISO)
    for s in (-.55,.55): q.caixa(1.93,2.0,s-.17,s+.17,.62,.76,'#f4f1dc',LISO); q.caixa(-2.01,-1.93,s-.15,s+.15,.72,.9,'#b3241c',LISO)
    q.bate_caixa(-2,2,-W,W,0,1.4)
