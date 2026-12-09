"""Carros do jogo. A picape com paredao segue as medidas do molde OpenSCAD enviado (40 unidades = 1 m)."""
import sys,os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from estudio import *; new(); from itens import *
k_=lambda n,c,r=.45,**q: mat(n,c,r,**q)
VI=k_('vidro_carro','#16242c',.08); PR=k_('preto_carro','#17181a',.7); AR=k_('aro_carro','#c3c7cb',.3); LU=k_('farol_carro','#fff3c8',.2); VE=k_('lanterna_carro','#c81e17',.25); CI=k_('cinza_carro','#4b5056',.6)
def corpo(pf,wf,bev=.035,seg=2):
    "perfil de lado (x,z) com meia largura wf(z): frente em -x"
    bm=bmesh.new(); L=[[bm.verts.new((x,s*wf(z),z)) for x,z in pf] for s in (-1,1)]; n=len(pf)
    bm.faces.new(L[0]); bm.faces.new(L[1][::-1])
    for i in range(n): j=(i+1)%n; bm.faces.new((L[0][j],L[0][i],L[1][i],L[1][j]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.5,affect='EDGES'); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.verts.index_update()
    V=[tuple(v.co) for v in bm.verts]; F=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return V,F,boxuv(V,F)
def placa(P,n,e=.012):
    "chapa fina de pontos P, empurrada para fora na direcao n"
    P=A(P,float); n=unit(A(n,float)); q=len(P); V=[tuple(p) for p in np.r_[P-n*.02,P+n*e]]; f=list(range(q,2*q)); nr=np.cross(P[1]-P[0],P[2]-P[0]); f=f if nr@n>0 else f[::-1]
    F=[tuple(f)]+[(i,(i+1)%q,q+(i+1)%q,q+i) if nr@n>0 else ((i+1)%q,i,q+i,q+(i+1)%q) for i in range(q)]; return V,F,boxuv(V,F)
def lado(pts,wf): return [placa([(x,s*wf(z),z) for x,z in pts],(0,s,.0)) for s in (-1,1)]
def faixa(a,b,wf,m=.08,r=.07):
    "vidro da frente ou de tras, entre dois pontos do perfil"
    a,b=A(a,float),A(b,float); d=b-a; p,q=a+d*r,b-d*r; n=(-d[1],0,d[0]); n=A(n); n=n if n[2]>0 else -n
    return placa([(p[0],-wf(p[1])+m,p[1]),(p[0],wf(p[1])-m,p[1]),(q[0],wf(q[1])-m,q[1]),(q[0],-wf(q[1])+m,q[1])],n)
def rodas(xs,y,r,l):
    pn=[]; ar=[]; cu=[]
    for x in xs:
        for s in (-1,1):
            M=T(x,s*y,r)@R(90,'X'); pn.append(xf(lathe([(r*.58,-l/2),(r*.93,-l/2),(r,-l/2+.04),(r,l/2-.04),(r*.93,l/2),(r*.58,l/2)],18,(True,True)),M)); cu.append((x,s))
            ar.append(join([xf(box((r*.98,.085,.03),.006,1),T(x,s*(y+l/2+.004),r)@R(a,'Y')@R(90,'X')@T(0,0,0)) for a in (0,60,120)]+[xf(lathe([(.001,-.02),(.07,-.02),(.07,.02),(.001,.02)],10),T(x,s*(y+l/2+.012),r)@R(90,'X'))]))
    return join(pn),ar
def arco(xs,y,r): return join([xf(lathe([(r*.9,-.03),(r*1.16,-.03),(r*1.16,.03),(r*.9,.03)],18),T(x,s*y,r*1.02)@R(90,'X')) for x in xs for s in (-1,1)])
def frente(x,w,z,zl=None,lz=.14,lw=.3): return join([xf(box((.05,lw,lz),.015,1),T(x,s*(w-lw/2-.05),z)) for s in (-1,1)])
def picape(som):
    u=1/40.; h=26*u; W=40*u; lw=lambda z:W if z<1.0 else W-.02-(z-1.0)*.16
    base=corpo([(-2.25,.42),(-2.27,.62),(-2.25,.98),(-1.36,1.12),(-1.3,.92),(2.27,.92),(2.27,.42)],lambda z:W)
    cab=[(-1.5,.9),(-1.42,1.12),(-.98,1.70),(.16,1.74),(.26,1.1),(.26,.9)]; cabine=corpo(cab,lw,.04)
    lat=[xf(box((2.05,.12,.42),.025,1),T(1.24,s*(W-.07),1.12)) for s in (-1,1)]+[xf(box((.12,2*W-.04,.42),.025,1),T(2.2,0,1.12))]
    pi=[base,cabine]+lat; vi=lado([(-1.17,1.14),(-.80,1.60),(-.46,1.62),(-.46,1.14)],lw)+lado([(-.38,1.14),(-.38,1.62),(.07,1.63),(.13,1.14)],lw)+[faixa(cab[1],cab[2],lw),faixa(cab[4],cab[3],lw,.2)]
    xs=(-58*u,55*u); pn,ar=rodas(xs,W-.10,18*u,.32)
    pr=[pn,arco(xs,W-.01,18*u),xf(box((.16,2*W+.04,.2),.03,1),T(-2.28,0,.5)),xf(box((.14,2*W+.02,.16),.03,1),T(2.31,0,.5)),xf(box((.04,1.0,.2),.01,1),T(-2.27,0,.82)),xf(box((1.9,2*W-.2,.03),0),T(1.22,0,.94))]+[xf(box((.1,.2,.15),.03,1),T(-1.1,s*(W+.10),1.2)) for s in (-1,1)]
    cz=[xf(box((.16,.03,.035),.008,1),T(x,s*(W+.012),1.0)) for s in (-1,1) for x in (-.52,.1)]+[xf(box((.02,.9,.022),0),T(-2.295,0,z)) for z in (.77,.83,.89)]
    o=[('Pintura',join(pi),k_('pintura','#c62f23',.3,coat=.6)),('Vidros',join(vi),VI),('Preto',join(pr),PR),('Cinza',join(cz),AR),('Farol',frente(-2.26,W,.82),LU),('Lanterna',join([xf(box((.05,.1,.26),.015,1),T(2.27,s*(W-.07),.98+.12)) for s in (-1,1)]),VE)]
    if som:                                         # caixa 28 x 72 x 65 em (45, 0, 48): 4 graves, 6 medios e 6 cornetas
        c=T(45*u,0,48*u+h); fx=14*u; cx=[xf(box((28*u,72*u,65*u),.03,1),c)]; an=[]; co=[]; br=[]
        def alto(y,z,r):
            M=c@T(fx,y*u,z*u)@R(90,'Y'); an.append(xf(lathe([(r*.86,0),(r,.0),(r,.035),(r*.86,.035),(r*.84,.0)],16,(False,False)),M)); co.append(xf(lathe([(r*.86,.028),(r*.35,.004),(.001,.003)],16,(False,True)),M)); br.append(xf(ball((r*.3,r*.3,r*.2),10,5),M@T(0,0,.012)))
        for y in (-25.5,-8.5,8.5,25.5): alto(y,-17,8*u)
        for y in (-27,-16.2,-5.4,5.4,16.2,27): alto(y,3,5*u)
        for y in (-27,-16.2,-5.4,5.4,16.2,27): M=c@T(fx,y*u,19*u)@R(90,'Y'); an.append(xf(lathe([(2*u,0),(4.4*u,.11),(4.0*u,.11),(1.6*u,.01)],14,(False,True)),M))
        led=[xf(box((.03,72*u-.08,.035),.006,1),c@T(fx+.005,0,z*u)) for z in (-28.5,-5.5,11,28.5)]
        o+=[('Caixa',join(cx),k_('caixa_som','#22252b',.75)),('Aros',join(an),AR),('Cones',join(co),k_('cone_som','#0d0d0f',.8)),('Bolas',join(br),k_('bola_som','#e0a92c',.35)),('Led',join(led),k_('led_som','#27d3ff',.2))]
    return o,ar,(4.6,1.75,2.1)
def popular():
    W=.82; w=lambda z:W if z<1.0 else W-(z-1.0)*.28; pf=[(-1.93,.3),(-1.98,.6),(-1.9,.82),(-1.12,.98),(-.52,1.44),(.95,1.47),(1.62,1.02),(1.72,.8),(1.74,.3)]; xs=(-1.2,1.12); pn,ar=rodas(xs,W-.09,.3,.2)
    vi=lado([(-.92,1.0),(-.46,1.37),(.1,1.38),(.1,1.0)],w)+lado([(.17,1.0),(.17,1.38),(.88,1.38),(1.3,1.02)],w)+[faixa(pf[3],pf[4],w),faixa(pf[6],pf[5],w)]
    pr=[pn,arco(xs,W-.01,.3),xf(box((.12,2*W+.02,.17),.03,1),T(-1.95,0,.42)),xf(box((.12,2*W+.02,.17),.03,1),T(1.74,0,.42)),xf(box((.03,.6,.1),.01,1),T(-1.96,0,.68))]+[xf(box((.09,.15,.11),.03,1),T(-.82,s*(W+.07),1.03)) for s in (-1,1)]
    return [('Pintura',join([corpo(pf,w,.05)]),k_('pintura','#2f6fb5',.3,coat=.6)),('Vidros',join(vi),VI),('Preto',join(pr),PR),('Cinza',join([xf(box((.14,.03,.03),.008,1),T(x,s*(W+.012),.88)) for s in (-1,1) for x in (0,.85)]),AR),('Farol',frente(-1.94,W,.7,lz=.15,lw=.26),LU),('Lanterna',join([xf(box((.05,.14,.22),.015,1),T(1.71,s*(W-.12),.84)) for s in (-1,1)]),VE)],ar,(3.75,1.64,1.45)
def perua():
    W=.86; w=lambda z:W if z<1.08 else W-(z-1.08)*.10; ba=[(-2.1,.34),(-2.16,.6),(-2.12,1.1),(2.08,1.1),(2.1,.34)]; ci=[(-2.1,1.06),(-1.86,1.78),(-1.62,1.92),(1.85,1.92),(2.02,1.72),(2.08,1.06)]; xs=(-1.28,1.2); pn,ar=rodas(xs,W-.09,.31,.2); vi=[faixa(ci[0],ci[1],w,.08,.12),faixa(ci[5],ci[4],w,.22,.16)]
    for a,b in ((-1.72,-1.02),(-.92,-.06),(.04,.9),(1.0,1.8)): vi+=lado([(a+(0 if a>-1.7 else -.06),1.2),(a+(0 if a>-1.7 else .1),1.66),(b,1.66),(b,1.2)],w)
    pr=[pn,arco(xs,W-.01,.31)]+[xf(box((.07,.14,.2),.025,1),T(-1.85,s*(W+.09),1.28)) for s in (-1,1)]; cr=[xf(box((.1,2*W+.02,.13),.03,1),T(x,0,.45)) for x in (-2.15,2.12)]
    fa=[xf(lathe([(.001,0),(.115,0),(.10,.05),(.001,.06)],16),T(-2.12,s*.58,.82)@R(-90,'Y')) for s in (-1,1)]
    return [('Pintura',join([corpo(ba,w,.06)]),k_('pintura','#2e9c8f',.35,coat=.5)),('Teto',corpo(ci,w,.06),k_('creme_carro','#f3ead2',.4)),('Vidros',join(vi),VI),('Preto',join(pr),PR),('Cinza',join(cr),AR),('Farol',join(fa),LU),('Lanterna',join([xf(box((.05,.12,.24),.015,1),T(2.09,s*(W-.12),.82)) for s in (-1,1)]),VE)],ar,(4.25,1.72,1.9)
os.makedirs(D+'/../Jogo_Godot/assets/carros',exist_ok=True); studio(); bpy.data.objects['Alvo_Luz'].location=(0,0,.9); fs=[]; V=[('a',(-5.5,-7.5,3.2)),('b',(5.5,7.0,3.2))]
for n,f in (('Picape_Paredao',lambda:picape(True)),('Picape',lambda:picape(False)),('Popular',popular),('Perua',perua)):
    P,ar,dim=f(); G=R(90,'Z'); P=[(a,xf(g,G),m_) for a,g,m_ in P]; P+=[(f'Roda_{i}',xf(g,G),AR) for i,g in enumerate(ar)]; e=asset(n,P,'Carros'); bpy.context.view_layer.update(); co_=np.concatenate([A([tuple(v.co) for v in o.data.vertices]) for o in e.children]); print(n,np.round(co_.min(0),2),np.round(co_.max(0),2),'tri',tris(e.children))
    for o in e.children:                            # a roda gira em volta do proprio centro
        if '_Roda_' in o.name: c=sum((Vector(b) for b in o.bound_box),Vector())/8; o.data.transform(Matrix.Translation(-c)); o.location=c
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in [e]+list(e.children): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{D}/../Jogo_Godot/assets/carros/{n}.glb',export_format='GLB',use_selection=True,export_animations=False,export_yup=True)
    for s,l in V: e.rotation_euler.z=0; c=cam('C'+s,(l[0]*.85,(-abs(l[1]))*.85,l[2]),(0,0,.95),50); e.rotation_euler.z=0 if s=='a' else math.pi; shot(c,f'{D}/v/car_{n}_{s}.png',(760,520),16); fs.append(f'{D}/v/car_{n}_{s}.png')
    for o in list(e.children): bpy.data.objects.remove(o)
sheet(fs,D+'/v/carros.png',2)
