import os,sys,json; R=os.path.dirname(os.path.abspath(__file__))+'/..'; os.chdir(R)
src=open('itaitu.py',encoding='utf-8').read().split("ruas=[LineString")[0]; __file__=os.path.abspath('itaitu.py'); exec(src)
from shapely.ops import unary_union,polygonize
FIXOS=[(140.6,40),(140.4,58),(206,131),(60,96),(84,-62),(-12,-168),(238,127)]
N=json.load(open('../Jogo_Godot/data/npcs.json',encoding='utf-8')); NP=[(v['x'],v['z']) for v in N.values()]
C=json.load(open('../Jogo_Godot/data/carros.json'))
for i,v in enumerate(C['voltas']):
    L=LineString(v['pontos']+v['pontos'][:1]); print('volta',i,round(L.length),'fixo mais perto',round(min(L.distance(Point(p)) for p in FIXOS),1),'npc',round(min(L.distance(Point(p)) for p in NP),1))

# vagas: beira das ruas de terra/calcamento, trechos retos
V=[]
for q,w,t,n in RUAS:
    l=LineString(q)
    for d in np.arange(10,l.length-10,9):
        a=np.array(l.interpolate(d-3).coords[0]); b=np.array(l.interpolate(d+3).coords[0]); u=(b-a)/np.hypot(*(b-a))
        if abs(np.cross(u,np.array(l.interpolate(d+8).coords[0])-np.array(l.interpolate(d-8).coords[0])))>1.0: continue
        for s in (1,-1):
            p=np.array(l.interpolate(d).coords[0])+s*np.array([-u[1],u[0]])*(w-.9)
            if min(np.hypot(*(p-np.array(f))) for f in FIXOS+NP)<14: continue
            V.append((round(float(p[0]),1),round(float(p[1]),1),round(float(np.degrees(np.arctan2(u[0],u[1]))),1),n,round(float(np.hypot(*(p-np.array((150.,48.))))))))
V.sort(key=lambda v:v[4]); print(len(V)); [print(v) for v in V[:30]]
