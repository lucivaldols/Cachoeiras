"""Casas da vila e natureza leve para o jogo."""
import sys,os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from estudio import *; new(); from cenarios import *
O=os.path.abspath(D+'/../Caca_as_Cachoeiras/jogo_glb'); tri=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
telha=lambda:mat('telha_barro','#a5573a',.8,kind='couro',tile=.25,bump=.4,vary=.10)
def reboco(h): return mat('reboco'+h,h,.92,kind='couro',tile=1.1,bump=.12,vary=.02)
def agua(w,d,z,h,lado=1,b=.35):
    """uma agua do telhado, ondulada; cumeeira em y=0"""
    L=d/2+b; n=int((w+2*b)/.22); G=[]
    for t in np.linspace(0,1,7): G.append([(x,lado*-L*t,z+h*(1-t)-h/(d/2)*0+.045*abs(math.cos(x*math.pi/.44))+.012*((t*6)%1)-(0 if t<1 else 0)-b*h/(d/2)*0) for x in np.linspace(-w/2-b,w/2+b,n*3+1)])
    return solid(A(G) if lado>0 else A(G)[::-1],.05)
def janela(x,y,z,w,h,cor,s=1,porta=False):
    fr,fo,pr=[],[],[]; t=.07; Y_=y-s*.02
    for a,b_,c_,d_ in ((-w/2-t/2,0,t,h+2*t),(w/2+t/2,0,t,h+2*t),(0,h/2+t/2,w,t))+(() if porta else ((0,-h/2-t/2,w+.22,t),)): fr.append(xf(box((c_,.12,d_),.012),T(x+a,Y_,z+b_)))
    for q in (-1,1):
        fo.append(xf(box((w/2-.012,.06,h-.01),.008),T(x+q*w/4,Y_+s*.0,z)))
        for k in ((-.25,.25) if not porta else (-.32,0,.32)): fo.append(xf(box((w/2-.14,.085,h*(.36 if not porta else .25)),.010),T(x+q*w/4,Y_,z+k*h)))
        pr.append(xf(ball((.022,.022,.022),8,6),T(x+q*.05,Y_-s*.055,z)))
    return fr,fo,pr
def casa(w,d,h,cor,barra,mad,jan,porta_x=0,ph=.95):
    """fachada colonial: porta e janelas de madeira colorida, barrado e telhado de barro"""
    o=[]; P=[xf(box((w,d,h),.03),T(0,0,h/2))]
    for s in (1,-1): e=prism([(-d/2,0),(d/2,0),(0,ph*d/4)],.16,0); P.append(xf(e,T(s*(w/2-.08),0,h-.01)@R(90,'Z')))
    br=[xf(box((w+.05,d+.05,.55),.02),T(0,0,.275))]; cr=[xf(box((w+.14,d+.14,.12),.03),T(0,0,h-.10))]; fr,fo,pr=[],[],[]
    for a in [janela(porta_x,-d/2,1.06,1.0,2.10,mad,1,True)]+[janela(x,-d/2,1.55,.85,1.10,mad) for x in jan]+[janela(0,d/2,1.55,.85,1.10,mad,-1)]: fr+=a[0]; fo+=a[1]; pr+=a[2]
    dg=xf(box((1.5,.5,.14),.03),T(porta_x,-d/2-.25,.07)); H=ph*d/4; k=.35*H/(d/2); tl=[agua(w,d,h-k+.06,H+k,1),agua(w,d,h-k+.06,H+k,-1),xf(sweep([(-w/2-.38,0,0),(w/2+.38,0,0)],[(0,.10,.07),(1,.10,.07)],hint=Z,n=2).mesh(10),T(0,0,h+H+.11))]
    return [('Paredes',join(P),reboco(cor)),('Barrado',join(br),reboco(barra)),('Cornija',join(cr),reboco('#f3efe4')),('Molduras',join(fr),reboco('#f3efe4')),('Madeira',join(fo),mat('porta'+mad,mad,.6,kind='madeira',tile=.5,bump=.5)),('Metais',join(pr),m('latao')),('Degrau',dg,mstone()),('Telhado',join(tl),telha())]
def capela():
    w,d,h=5.2,8.5,4.4; o=casa(w,d,h,'#f6f2e7','#3f73a8','#2f6496',(),0,1.5); fr=o; H=1.5*d/4
    # corpo com cumeeira no comprimento: refaz telhado e frontao
    o=[q for q in o if q[0] not in('Telhado','Paredes')]; a,b=agua(d-.95,w,h-.25,2.1,1),agua(d-.95,w,h-.25,2.1,-1); tl=[xf(a,T(0,.22,0)@R(90,'Z')),xf(b,T(0,.22,0)@R(90,'Z')),xf(sweep([(-d/2+.35,0,0),(d/2-.05,0,0)],[(0,.11,.08),(1,.11,.08)],hint=Z,n=2).mesh(10),T(0,.3,h+1.92)@R(90,'Z'))]; P=[xf(box((w,d,h),.03),T(0,0,h/2))]
    fp=[(-w/2-.15,0),(w/2+.15,0),(w/2+.15,.45),(w/2-.5,.75),(w/2-1.0,1.55),(w/2-1.75,2.0),(w/2-2.05,2.75),(0,3.15),(-w/2+2.05,2.75),(-w/2+1.75,2.0),(-w/2+1.0,1.55),(-w/2+.5,.75),(-w/2-.15,.45)]; P.append(xf(prism(fp,.35,.02),T(0,-d/2+.10,h-.05))); P.append(xf(prism([(-w/2,0),(w/2,0),(0,2.0)],.2,0),T(0,d/2-.1,h-.02)))
    cr=[xf(box((.10,.10,1.0),.015),T(0,-d/2+.1,h+3.55)),xf(box((.55,.10,.10),.015),T(0,-d/2+.1,h+3.72))]; sino=[xf(lathe([(.02,.36),(.10,.34),(.14,.2),(.19,.06),(.24,0),(.2,0)],20),T(0,-d/2-.16,h+1.55))]; ni=[xf(E((0,0,0),(.42,.05,.55)),T(0,-d/2-.07,h+1.65))]; jl=[janela(x,-d/2,3.2,.75,1.0,'') for x in (-1.35,1.35)]
    return o+[('Paredes',join(P),reboco('#f6f2e7')),('Telhado',join(tl),telha()),('Cruz',join(cr),m('madeira2')),('Sino',join(sino),m('latao')),('Nicho',join(ni),reboco('#3f73a8')),('Janelas_Moldura',join(sum((j[0] for j in jl),[])),reboco('#f3efe4')),('Janelas',join(sum((j[1] for j in jl),[])),mat('porta#2f6496','#2f6496',.6))]
def banco(): return [('Madeira',join([beam((-.8,y,.45),(.8,y,.45),.13,.05) for y in (-.15,0,.15)]+[beam((-.8,.24,z),(.8,.24,z),.04,.12) for z in (.66,.84)]),m('madeira')),('Pes',join([xf(box((.10,.46,.43),.02),T(x,.02,.215)) for x in (-.6,.6)]+[beam((x,.25,.3),(x,.25,.92),.07) for x in (-.6,.6)]),m('madeira2'))]
def poste(): L=lantern(); return [('Haste',join([beam((0,0,0),(0,0,3.0),.12),beam((0,0,2.85),(0,-.55,2.85),.08),beam((0,0,2.45),(0,-.38,2.82),.06)]),m('madeira2'))]+[('L_'+n,xf(g,T(0,-.50,2.30)@np.diag([1.5,1.5,1.5,1])),mt) for n,g,mt in L]
def cerca(): return [('Madeira',join([beam((x,0,-.3),(x,0,1.0),.11) for x in (-1,1)]+[beam((-1.05,-.03,z),(1.05,-.03,z),.10,.045) for z in (.42,.80)]),m('madeira2'))]
def arvore(v=0,longe=False):
    g=np.random.default_rng(40+v); k=(1,.82,1.15)[v]; p=[(0,0,-.2),(.04,0,.7*k),(-.05,.02,1.4*k),(.02,0,2.1*k)]; tr=[C(p,[.27,.18,.15,.12],2,N=8)]+[C([(0,0,1.5*k),(a*.45,b*.45,2.0*k),(a*.9,b*.9,2.45*k)],[.10,.07,.04],1,N=6) for a,b in ((1,-.1),(-.9,.3),(.1,.9),(-.2,-.9))]
    bl=[((1.0,-.1,2.65*k),(.72,.64,.46)),((-.95,.25,2.6*k),(.72,.64,.46)),((.15,.85,2.75*k),(.74,.64,.46)),((-.2,-.85,2.75*k),(.74,.64,.46)),((0,0,3.2*k),(.95,.88,.60))]; lv,q=leaves(bl,2.6 if longe else 17,.80 if longe else .46,.32 if longe else .17,v); c=join([E(a,A(b)*(1.02 if longe else .93),N=8 if longe else 10,M=5 if longe else 6) for a,b in bl]); z=A(c[0])[:,2]; kk=np.clip((z-z.min())/(z.max()-z.min())*.55,0,1); gg=join([c,lv]); K=np.concatenate([kk,q])
    return [('Tronco',join(tr),vmat('casca_arvore',.85),lambda P:lay(P,'#80502c',(.6*sm(0,.8,noise(P,14)),'#5f3a1d'))),('Folhas',gg,mleaf(),greens(K,*(('#2c5a1c','#4f8f2a','#86b83c'),('#3d5f1e','#6a9030','#a5b848'),('#24532a','#3d8036','#6fae4a'))[v]))]
def arvore_longe(v):
    t,f=arvore(v,True); k=(1,.82,1.15)[v]; return [('Tronco',C([(0,0,-.2),(0,0,2.3*k)],[.24,.11],1,N=5),t[2],t[3]),f]
def cacto():
    G=[];n=8
    def col(P,r):
        P=catmull(P,3); w=np.linspace(0,1.45,4)[1:]; d=unit(P[-1]-P[-2]); q=np.r_[np.full(len(P),r),r*np.cos(w)]; P=np.concatenate([P,P[-1]+np.sin(w)[:,None]*d*r]); D_=unit(np.gradient(P,axis=0)); a=np.linspace(0,2*np.pi,2*n+1)[:-1]; R_=[]
        for p,dd,rr in zip(P,D_,q): u=unit(np.cross(Y,dd)); v=np.cross(dd,u); k=rr*np.where(np.arange(2*n)%2==0,1.06,.80); R_.append(p+np.cos(a)[:,None]*u*k[:,None]+np.sin(a)[:,None]*v*k[:,None])
        V=A(R_).reshape(-1,3); M_=len(P); F=[(i*2*n+j,i*2*n+(j+1)%(2*n),(i+1)*2*n+(j+1)%(2*n),(i+1)*2*n+j) for i in range(M_-1) for j in range(2*n)]+[tuple((M_-1)*2*n+j for j in range(2*n))]; G.append(([tuple(v) for v in V],F,boxuv(V,F))); return np.tile(np.arange(2*n)%2==0,M_)
    K=np.concatenate([col(*q) for q in (([(0,0,-.2),(0,0,1.2),(0,0,2.9)],.21),([(.1,0,1.0),(.45,0,1.02),(.6,0,1.3),(.6,0,2.2)],.14),([(-.1,0,1.3),(-.38,0,1.32),(-.52,0,1.6),(-.52,0,2.1)],.13))]).astype(float); return [('Corpo',join(G),vmat('cacto',.6),lambda P:lay(P,'#2a6424',(K,'#6fae49')))]
def capim(n,L,h,w,s):
    g=np.random.default_rng(s); V,F,K=[],[],[]
    for i in range(n):
        k=len(V); q=g.uniform(.7,1.2); a=i*2.4; d=A([math.cos(a),math.sin(a),0]); e=A([-d[1],d[0],0]); b=d*.04
        V+=[b-e*w,b+e*w,b+d*L*.45*q+e*w*.8+Z*h*.75*q,b+d*L*.45*q-e*w*.8+Z*h*.75*q,b+d*L*q+Z*h*q]; F+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]; K+=[.1,.1,.6,.6,1]
    V=[tuple(v) for v in V]; return [('Folhas',(V,F,boxuv(V,F)),mleaf(),greens(A(K),'#39601f','#5f9530','#a8c653'))]
def arbusto(): bl=[((0,0,.42),(.62,.55,.46)),((.5,.1,.30),(.40,.38,.34)),((-.45,-.1,.28),(.42,.4,.32))]; lv,q=leaves(bl,26,.28,.11,9); c=join([E(a,A(b)*.9,N=9,M=6) for a,b in bl]); return [('Folhas',join([c,lv]),mleaf(),greens(np.r_[np.full(len(c[0]),.15),q]))]
def flor(cor,s): L=capim(7,.14,.16,.016,s)[0]; g=np.random.default_rng(s); Q=[(g.uniform(-.14,.14),g.uniform(-.14,.14),.28+g.uniform(-.05,.06)) for _ in range(5)]; H=[E(q,(.045,.045,.028),N=7,M=4) for q in Q]; H2=[C([(q[0]*.15,q[1]*.15,-.02),(q[0]*.7,q[1]*.7,q[2]*.55),q],[.007,.006,.005],1,N=4) for q in Q]; return [L,('Hastes',join(H2),mat('haste','#4f8a2c',.7)),('Flores',join(H),mat('flor'+cor,cor,.6))]
def pedra(s): return [('Rocha',rock((0,0,.28),(.62,.52,.46),s,18),mstone())]

def garrafa(): return [('Pet',xf(lathe([(0,0),(.055,0),(.06,.02),(.06,.17),(.045,.21),(.02,.25),(.02,.275)],14),T(0,0,.06)@R(82,'X')@R(0,'Z')),mat('pet','#9fd8ea',.12)),('Rotulo',xf(lathe([(.0615,.07),(.0625,.075),(.0625,.135),(.0615,.14)],14),T(0,0,.06)@R(82,'X')),mat('rotulo_pet','#d8432f',.5)),('Tampa',xf(lathe([(.023,.262),(.025,.265),(.025,.292),(0,.294)],12),T(0,0,.06)@R(82,'X')),mat('tampa_pet','#2d7fd0',.5))]
def lata(): return [('Lata',xf(lathe([(0,0),(.04,0),(.05,.015),(.05,.145),(.042,.16),(.040,.155),(0,.155)],16),T(0,.07,.05)@R(90,'X')),mat('lata','#e0a21f',.3,metal=.7)),]
def saco(): return [('Saco',E((0,0,.13),(.17,.14,.15),N=12,M=8),mat('saco','#2c2f36',.45)),('No',join([E((0,0,.29),(.035,.035,.04),N=8,M=5),E((.05,0,.34),(.05,.015,.035),N=8,M=5),E((-.05,0,.34),(.05,.015,.035),N=8,M=5)]),mat('saco','#2c2f36',.45))]
L_=dict(Lixo=dict(Garrafa=garrafa,Lata=lata,Saco=saco),Vila=dict(Casa_Amarela=lambda:casa(6.4,5.2,3.2,'#e9b54a','#b5742a','#2f6f4c',(-1.95,1.95)),Casa_Azul=lambda:casa(5.2,5.0,3.1,'#7fb2cf','#4b7fa3','#8a3f2a',(1.1,),-1.1),Casa_Rosa=lambda:casa(7.6,5.4,3.3,'#dd8f7c','#a85546','#f0e6cf',(-2.6,.6,2.5),-1.0),Casa_Branca=lambda:casa(5.6,5.0,3.1,'#f1ecdf','#4f8a5b','#3c7a4c',(-1.6,1.6)),Capela=capela,Banco=banco,Poste=poste,Cerca=cerca),
 Natureza=dict(Arvore_A=lambda:arvore(0),Arvore_B=lambda:arvore(1),Arvore_C=lambda:arvore(2),Arvore_A_Longe=lambda:arvore_longe(0),Arvore_B_Longe=lambda:arvore_longe(1),Arvore_C_Longe=lambda:arvore_longe(2),Cacto_Leve=cacto,Capim=lambda:capim(9,.26,.42,.024,1),Samambaia=lambda:capim(13,.55,.42,.05,2),Arbusto=arbusto,Flor_Amarela=lambda:flor('#f2c12e',3),Flor_Roxa=lambda:flor('#a05fc4',4),Pedra_A=lambda:pedra(71),Pedra_B=lambda:pedra(72),Pedra_C=lambda:pedra(73)))
studio(); alvo=bpy.data.objects['Alvo_Luz']; c=cam('C',(0,-3,1),(0,0,0),62); fs=[]
for w,I in L_.items():
    os.makedirs(f'{O}/{w}',exist_ok=True)
    for n,f in I.items():
        e,ob=cena(n,f(),where=w); bpy.context.view_layer.update()
        for o in bpy.context.view_layer.objects: o.select_set(o in ob or o==e)
        bpy.ops.export_scene.gltf(filepath=f'{O}/{w}/{n}.glb',export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=85)
        V=np.concatenate([A([tuple(v.co) for v in o.data.vertices]) for o in ob]); lo,hi=V.min(0),V.max(0); k=2.1/np.linalg.norm(hi-lo); ce=(lo+hi)/2*k; e.scale=(k,)*3; e.location=(-ce[0],-ce[1],0); d=unit((.5,-1,.3))*4; c.location=d+A([0,0,ce[2]]); c.rotation_euler=Vector(-d).to_track_quat('-Z','Y').to_euler(); p=f'{D}/v/c/{n}.png'; shot(c,p,(420,420),12); fs.append(p); print(n,np.round(hi-lo,1),sum(map(tri,ob)))
        for o in ob: o.hide_render=True
sheet(fs,D+'/v/vila.png',5)
