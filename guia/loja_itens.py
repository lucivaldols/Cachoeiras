"""Frutas, bebidas, protecao e banca da loja: icones em p/ e Banca.glb no jogo."""
import sys,os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from estudio import *; new(); from itens import *
rng=np.random.default_rng(4); k_=lambda n,c,r=.45,**q: mat(n,c,r,**q)
VD=k_('folha_loja','#3f8f35',.6); CB=k_('cabo_loja','#6b4423',.8)
def esf(c,r,sx=1,sz=1,N=20): return xf(ball((r*2*sx if False else r*sx,r,r*sz),N,N//2+2),T(*c))
def folha(p,d,L=.1,w=.035):
    d=unit(A(d,float)); s=unit(np.cross(d,Z)); G=[]
    for t in np.linspace(0,1,8): c=A(p)+d*L*t+Z*(.025*math.sin(t*3)); h=w*math.sin(math.pi*min(1,t*.95+.03))**.8; G.append([c-s*h+Z*h*.3,c,c+s*h+Z*h*.3])
    return solid(A(G),.003)
def umbu():
    g=[esf((x,y,z),.07,1,.94) for x,y,z in ((-.075,.0,.066),(.075,.01,.066),(0,-.09,.066),(0,-.02,.175))]; c=[tube([(x,y,z),(x+.005,y,z+.03)],.005,6) for x,y,z in ((-.075,0,.13),(.075,.01,.13),(0,-.09,.13),(0,-.02,.24))]
    return [('Frutos',join(g),k_('umbu','#b9c93a',.35,coat=.3)),('Cabos',join(c),CB),('Folhas',join([folha((0,-.02,.25),(.8,-.3,.3),.13),folha((0,-.02,.25),(-.8,-.2,.2),.12)]),VD)]
def manga():
    S=sweep([(-.13,0,.10),(-.08,0,.107),(0,0,.11),(.07,0,.12),(.13,0,.15)],[(0,.005,.005),(.12,.06,.06),(.45,.105,.10),(.75,.09,.085),(.93,.05,.05),(1,.005,.005)],m=26)
    v=xf(esf((-.03,-.012,.128),.0955,1.05,.80),T()); return [('Fruto',S.mesh(30),k_('manga','#f4a21d',.35,coat=.35)),('Rosado',v,k_('manga_rosa','#ef8420',.35,coat=.35)),('Cabo',tube([(.128,0,.15),(.15,0,.18)],.007,8),CB),('Folha',join([folha((.145,0,.175),(-.7,-.6,.3),.15,.035)]),VD)]
def agua():
    a=lathe([(.001,0),(.052,0),(.058,.01),(.058,.07),(.053,.08),(.058,.09),(.058,.19),(.045,.225),(.021,.25),(.021,.268),(.001,.268)],28)
    return [('Garrafa',a,k_('agua_garrafa','#58bdf0',.08,coat=1.)),('Rotulo',lathe([(.0592,.10),(.0592,.175)],28,(False,False)),k_('rotulo_agua','#ffffff',.5)),('Faixa',lathe([(.0597,.122),(.0597,.15)],28,(False,False)),k_('faixa_agua','#1b78c8',.5)),('Tampa',lathe([(.001,.262),(.026,.262),(.026,.292),(.023,.296),(.001,.296)],20),k_('tampa_agua','#1b5fae',.4))]
def coco():
    c=lathe([(.001,0),(.06,.004),(.10,.04),(.115,.10),(.105,.155),(.078,.19),(.06,.196)],30,(True,False)); t=lathe([(.06,.196),(.052,.2),(.048,.188),(.001,.186)],30,(False,True))
    return [('Coco',c,k_('coco','#4c9b3a',.45,coat=.2)),('Polpa',t,k_('coco_polpa','#f4f1df',.6)),('Canudo',tube([(.01,0,.15),(.03,-.0,.27),(.075,-.01,.31)],.008,10),k_('canudo','#e8453c',.4)),('Flor',join([xf(ball((.017,.017,.008),8,5),T(-.045+.02*math.cos(a),-.05+.02*math.sin(a),.2)) for a in np.linspace(0,6.28,6)[:-1]]),k_('flor_coco','#f7bf3a',.5))]
def perneira():
    c=k_('perneira','#7a4a26',.55); o=[]; f=[]; b=[]
    for x in (-.085,.085):
        o.append(xf(lathe([(.058,0),(.062,.004),(.066,.10),(.078,.22),(.074,.33),(.070,.334),(.066,.33),(.07,.22),(.058,.1),(.054,.004),(.058,0)],28,(False,False)),T(x,0,0)))
        for z,r in ((.07,.0665),(.18,.0765),(.28,.0785)): f.append(xf(lathe([(r,z-.012),(r+.004,z-.01),(r+.004,z+.01),(r,z+.012)],28,(False,False)),T(x,0,0))); b.append(xf(box((.032,.01,.03),.003),T(x+.02,-r-.003,z)))
    return [('Couro',join(o),c),('Tiras',join(f),k_('tira_perneira','#2e2420',.6)),('Fivelas',join(b),m('latao'))]
def bota():
    b=boot(); return [('Couro',b['couro'],k_('bota_c','#8a4f22',.5)),('Sola',b['sola'],k_('bota_s','#2b2422',.8)),('Gola',b['gola'],k_('bota_g','#3a2c24',.6)),('Costura',b['costura'],k_('bota_l','#e8c26a',.7)),('Ilhos',b['ilhos'],m('latao')),('Cadarco',b['cadarco'],k_('bota_l','#e8c26a',.7))]
def caixa(w,d,h):
    o=[]
    for s in (-1,1):
        for z in (.3,.75): o+=[xf(box((w,.018,h*.36),.003,1),T(0,s*d/2,h*z)),xf(box((.018,d,h*.36),.003,1),T(s*w/2,0,h*z))]
    return join(o+[xf(box((w,d,.015),.002,1),T(0,0,.01))])
def banca():
    W,P=2.3,.95; md=k_('banca_madeira','#a5682f',.75); me=k_('banca_madeira_escura','#74441f',.8); o=[xf(box((W,P,.05),.006,1),T(0,0,.86))]
    for x in (-1,1):
        for y in (-1,1): o.append(xf(box((.075,.075,2.35 if y>0 else 2.05),.006,1),T(x*(W/2-.05),y*(P/2-.05),1.175 if y>0 else 1.025)))
    fr=[xf(box((W/8-.012,.025,.72),.004,1),T(-W/2+W/16+i*W/8,-P/2+.02,.47)) for i in range(8)]; L={0:[],1:[]}; n=10; pr=[(.60,2.42),(.0,2.32),(-.68,2.05),(-.74,1.86)]
    for i in range(n):
        x0,x1=-W/2-.12+i*(W+.24)/n,-W/2-.12+(i+1)*(W+.24)/n; L[i%2].append(solid(A([[(x0,y,z),(x1,y,z)] for y,z in pr]),.02))
    cx=[]; fu={'umbu':[],'manga':[],'coco':[],'agua':[]}
    for j,(nm,x) in enumerate((('umbu',-.78),('manga',-.22),('coco',.34))):
        M=T(x,-.12,.885)@R(14,'X'); cx.append(xf(caixa(.5,.46,.16),M)); r={'umbu':.05,'manga':.065,'coco':.10}[nm]; q=int(.46/(2*r)); 
        for a in range(q):
            for b in range(q): c=(-.21+r+a*(.42-2*r)/max(1,q-1),-.19+r+b*(.38-2*r)/max(1,q-1),.10+r*.5+rng.uniform(0,.02)); fu[nm].append(xf(ball((r*(1.25 if nm=='manga' else 1),r,r*.95),8,5),M@T(*c)))
    for a in range(4):
        for b in range(2): fu['agua'].append(xf(lathe([(.04,0),(.042,.16),(.016,.21),(.016,.24)],9),T(.70+a*.105,-.2+b*.14,.885)))
    pl=Plane((0,-P/2-.012,.50),X,Z) if False else None
    return [('Madeira',join(o),md),('Frente',join(fr),me),('Toldo',join(L[0]),k_('toldo_verde','#1c6a3d',.8)),('Toldo2',join(L[1]),k_('toldo_creme','#fff1d0',.8)),('Caixas',join(cx),k_('caixote','#c98f4e',.8)),('Umbu',join(fu['umbu']),k_('umbu','#b9c93a',.35)),('Manga',join(fu['manga']),k_('manga','#f4a21d',.35)),('Coco',join(fu['coco']),k_('coco','#4c9b3a',.45)),('Agua',join(fu['agua']),k_('agua_garrafa','#58bdf0',.1))]
studio(); bpy.data.objects['Alvo_Luz'].location=(0,0,.3); c=cam('C',(0,-3,1),(0,0,0),60); fs=[]
for n,f in (('Umbu',umbu),('Manga',manga),('Agua',agua),('Coco',coco),('Perneira',perneira),('Bota',None),('Banca',banca)):
    f=f or bota
    e=asset(n,f(),'Itens'); bpy.context.view_layer.update()
    P=np.concatenate([A([tuple(v.co) for v in o.data.vertices]) for o in e.children]); lo,hi=P.min(0),P.max(0); print(n,np.round(hi-lo,2),tris(e.children))
    if n=='Banca':
        for o in bpy.context.view_layer.objects: o.select_set(False)
        for o in [e]+list(e.children): o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=D+'/../Jogo_Godot/assets/vila/Banca.glb',export_format='GLB',use_selection=True,export_animations=False,export_yup=True)
    k=1.6/np.linalg.norm(hi-lo); e.scale=(k,)*3; ce=(lo+hi)/2*k; e.location=(-ce[0],-ce[1],-lo[2]*k); z=ce[2]-lo[2]*k; d=unit(A([-.45,-1,.42]))*4.3; c.location=d+A([0,0,z]); c.rotation_euler=(Vector((0,0,z))-c.location).to_track_quat('-Z','Y').to_euler()
    shot(c,f'{D}/p/{n}.png',(560,560),16); fs.append(f'{D}/p/{n}.png')
    for o in list(e.children): bpy.data.objects.remove(o)
sheet(fs,D+'/v/loja.png',3)
