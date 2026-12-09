"""Monta tudo, renderiza as imagens e salva o .blend."""
import sys,os,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from estudio import *; new(); from cenarios import *; from anima import *
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; fast='rapido' in arg; noimg='semimg' in arg
OUT=os.path.join(D,'..','Caca_as_Cachoeiras'); P_=D+'/p'; os.makedirs(OUT,exist_ok=True); os.makedirs(P_,exist_ok=True); sc=bpy.context.scene; t0=time.time()
def log(*a): print(*a,round(time.time()-t0),'s',flush=True)
fundo,alvo=studio(); L={o:(o.location.copy(),o.data.size,o.data.energy) for o in bpy.data.objects if o.type=='LIGHT'}
def luz(k=1.,z=1.):
    for o,(l,s,e) in L.items(): o.location=l*k; o.data.size=s*k; o.data.energy=e*k*k
    alvo.location.z=z
gl={}   # nome -> (colecao, raiz, objetos)
for n,f in ELENCO.items():
    s=f(); s.rig(); gente(s); posar(s); chao(s)
    if n=='Guia':
        prumo(s.arm); pb=s.arm.pose.bones['item.L']; cj=[o for o in s.obs if 'Cajado' in o.name]; dg=bpy.context.evaluated_depsgraph_get(); zs=[]
        for o in cj: e=o.evaluated_get(dg); zs.append(min((e.matrix_world@v.co).z for v in e.data.vertices))
        M=pb.matrix.copy(); M.translation.z-=min(zs); pb.matrix=M; bpy.context.view_layer.update(); print('cajado: ponta corrigida em',round(min(zs),3))
    gl[n]=(bpy.data.collections[n],s.arm,s.obs,s)
log('pessoas')
def col(o): return o.users_collection[0]
for w,LS in (('Itens',ITENS),('Elementos Interativos',INTER)):
    for n,f in LS: e=asset('Item_'+n if w=='Itens' else n,f(),w); gl[n]=(col(e),e,list(e.children),None)
for f in BICHOS: s=f(); bicho(s); gl[s.n]=(col(s.arm),s.arm,s.obs,s)
for n,f in CENARIOS: e,o=cena(n,f()); gl['C_'+n]=(col(e),e,o,None)
log('tudo montado')
for c,*_ in gl.values(): c.hide_render=True; c.hide_viewport=True
def so(*ns):
    for n,(c,*_) in gl.items(): v=n not in ns; c.hide_render=v; c.hide_viewport=v
    bpy.context.view_layer.update()
def lim(n):
    r=gl[n][1]; return A([tuple(v.co) for o in gl[n][2] for v in o.data.vertices])
smp=12 if fast else 48; q=.4 if fast else 1; rs=lambda a,b:(int(a*q),int(b*q))
if not noimg:
    c=cam('Render',(0,-6.2,1.05),(0,0,.95),100)
    for n in ELENCO:
        _,arm,obs,s=gl[n]; so(n); cj=[o for o in obs if '_Cajado' in o.name]; sv={b.name:(b.rotation_euler.copy(),b.location.copy()) for b in arm.pose.bones}; luz()
        hand=[o for o in obs if '_Cajado' in o.name or '_Tablet' in o.name or '_Radio' in o.name]
        pose(arm,{**RELAX,'braco':(0,0,3)}); chao(s)
        for o in hand: o.hide_render=True
        for k,a in (('frente',0),('34',-35),('lado',-90),('costas',180),('lado2',90),('34costas',145)): arm.rotation_euler.z=math.radians(a); shot(c,f'{P_}/{n}_{k}.png',rs(620,920),smp)
        for o in hand: o.hide_render=False
        for b in arm.pose.bones: b.rotation_euler,b.location=sv[b.name]
        arm.rotation_euler.z=math.radians(-16); shot(c,f'{P_}/{n}_pose.png',rs(1200,1600),smp)
        if n=='Guia':
            cr=cam('R2',(0,-2.4,1.58),(0,0,1.55),118); arm.rotation_euler.z=math.radians(-14)
            for e in FACES:
                for kb in s.rosto.data.shape_keys.key_blocks[1:]: kb.value=float(kb.name==e)
                shot(cr,f'{P_}/rosto_{e}.png',rs(560,560),smp)
            for kb in s.rosto.data.shape_keys.key_blocks[1:]: kb.value=0
            bpy.data.objects.remove(cr)
        arm.rotation_euler.z=0; log(n)
    xs=dict(Turista=-1.12,Aventureira=-2.15,Guia=0,Brigadista=1.22,Ambientalista=2.35); so(*ELENCO)
    for n,x in xs.items(): gl[n][1].location=(x,.35*abs(x)**.8 if x else 0,0); gl[n][1].rotation_euler.z=math.radians(-x*6-4)
    luz(1.45,.9); c.location=(0,-9.5,1.35); c.data.lens=66; c.rotation_euler=(Vector((.1,0,.95))-c.location).to_track_quat('-Z','Y').to_euler(); shot(c,f'{P_}/grupo.png',rs(2600,1300),smp); log('grupo')
    for n in xs: gl[n][1].location=(0,0,0); gl[n][1].rotation_euler.z=0
    c.data.lens=62; luz(1.,.5)
    for n in gl:
        if n in ELENCO: continue
        so(n); r=gl[n][1]; V=lim(n); d=unit((.55,-1,.30) if gl[n][3] or n.startswith('C_') else (.35,-1,.35))
        if n in('Fogo_Florestal','Enxurrada','Deslizamento','Borboleta'): d=unit((.18,-1,.12))
        rt_=unit(np.cross(Z,d)); up=np.cross(d,rt_); a,b=V@rt_,V@up; k=min(1.78/(a.max()-a.min()),1.50/(b.max()-b.min())); lo,hi=V.min(0)*k,V.max(0)*k; r.scale=(k,)*3; o=A([-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,0]); r.location=o; W=V*k+o; t=rt_*(W@rt_).min()*.5+rt_*(W@rt_).max()*.5+up*((W@up).min()+(W@up).max())*.5-up*.10
        c.location=t+d*4.3; c.rotation_euler=Vector(-d).to_track_quat('-Z','Y').to_euler(); shot(c,f'{P_}/{n}.png',rs(700,700),smp); r.scale=(1,)*3; r.location=(0,0,0)
    bpy.data.objects.remove(c); log('objetos')
# ---------------- arrumacao final do arquivo
luz()
for n,(cc,*_) in gl.items(): cc.hide_render=False; cc.hide_viewport=False
pos={'Aventureira':-2.6,'Turista':-1.3,'Guia':0,'Brigadista':1.35,'Ambientalista':2.7}
for n,x in pos.items(): gl[n][1].location=(x,0,0)
def fila(ns,x0,y,gap):
    x=x0
    for n in ns: V=lim(n); w=V[:,0].max()-V[:,0].min(); x+=w/2; gl[n][1].location=(x-(V[:,0].max()+V[:,0].min())/2,y,0); x+=w/2+gap
    return x
X0=20; names=[f.__name__ for f in BICHOS]; B=[n for n in gl if gl[n][3] and n not in ELENCO]
fila([n for n,_ in ITENS]+[n for n,_ in INTER],X0,-5,.45); fila(B[:9],X0,-2.6,.7); fila(B[9:],X0,-.2,.6); xe=fila(['C_'+n for n,_ in CENARIOS],X0-2,6.5,1.0)
V=[(X0-6,-8,-.001),(xe+3,-8,-.001),(xe+3,11,-.001),(X0-6,11,-.001)]; make('Chao_Catalogo',((V,[(0,1,2,3)],boxuv(V,[(0,1,2,3)])),mat('fundo','#77738a',.9)),'Estudio'); sl=bpy.data.lights.new('Sol_Catalogo','SUN'); sl.energy=1.6; sl.angle=.1; so_=bpy.data.objects.new('Sol_Catalogo',sl); coll('Estudio').objects.link(so_); so_.rotation_euler=(math.radians(48),math.radians(-18),math.radians(-25)); so_.location=(X0+8,-5,9)
so_.hide_render=True
for k,(a,nm) in {0:(0,'Cam_Frente'),1:(90,'Cam_Lado_Esquerdo'),2:(180,'Cam_Costas'),3:(-90,'Cam_Lado_Direito'),4:(35,'Cam_3_4_Frente'),5:(145,'Cam_3_4_Costas')}.items(): t=math.radians(a); cam(nm,(6.2*math.sin(t),-6.2*math.cos(t),1.05),(0,0,.95),100)
cam('Cam_Rosto',(0,-2.4,1.58),(0,0,1.55),118); cam('Cam_Elenco',(0,-10,1.35),(0,0,.92),55); cam('Cam_Catalogo',((X0+xe)/2-1,-24,11),((X0+xe)/2-2,1,.8),38); sc.camera=bpy.data.objects['Cam_Elenco']; sc.render.resolution_x,sc.render.resolution_y=1920,1080; sc.frame_start,sc.frame_end=1,60; sc.eevee.taa_render_samples=48; sc.frame_set(1)
bpy.ops.outliner.orphans_purge(do_recursive=True); 
for o in bpy.data.objects: 
    try: o.select_set(False)
    except RuntimeError: pass
txt=bpy.data.texts.new('LEIA-ME'); txt.write("""CACA AS CACHOEIRAS - Itaitu, Jacobina-BA
Frente = -Y, 1 unidade = 1 metro, chao em Z = 0.
Colecoes: Personagens, Itens, Elementos Interativos, Animais, Mobs, Riscos, Cenarios, Estudio.
Os 5 personagens usam ossos com os mesmos nomes: uma animacao serve para todos.
Animacoes: selecione o esqueleto (_Rig), abra o Editor NLA e ligue (caixinha) a faixa desejada. Uma por vez.
Expressoes: objeto <Nome>_Rosto, Propriedades > Dados > Chaves de forma (Feliz, Piscada, Surpresa, Bravo, Piscar, BocaFechada).
IK das pernas: propriedade IK_pernas do esqueleto, 0 = FK, 1 = IK.
Itens na mao: ossos item.L e item.R.
""")
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT+'/Caca_as_Cachoeiras.blend'),compress=True); log('salvo',len(bpy.data.objects),'objetos')
