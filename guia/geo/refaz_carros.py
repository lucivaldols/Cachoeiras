"""Depois de mexer nas ruas: refaz voltas dos carros, vagas dos parados e calcadas dos moradores em data/carros.json"""
import os,sys; R=os.path.dirname(os.path.abspath(__file__))+'/..'; os.chdir(R)
src=open('itaitu.py',encoding='utf-8').read().split("ruas=[LineString")[0]; __file__=os.path.abspath('itaitu.py'); exec(src)
from shapely.ops import unary_union,polygonize
C=json.load(open('../Jogo_Godot/data/carros.json'))
casas=shapely.union_all([Polygon(jogo(np.array(b['c']))) for b in CASAS])
LEITO,CORR=RP.corredor(RUAS)
# voltas: o mesmo quarteirao de antes, 1,6 m para dentro do meio da rua (mao direita)
Q=list(polygonize(unary_union([LineString(q) for q,*_ in RUAS])))
for v in C['voltas']:
    c=Polygon(v['pontos']).buffer(-2).representative_point(); P=max((p for p in Q if p.contains(c)),key=lambda p:p.area)
    s=P.buffer(-1.6,join_style=2).buffer(-3).buffer(3); L=s.exterior; n=int(L.length//2.5); q=np.array([L.interpolate(t*L.length/n).coords[0] for t in range(n)])
    d=q[1]-q[0]; m=(q[0]+q[1])/2+np.array([-d[1],d[0]])/np.hypot(*d)*.8
    if not P.contains(Point(m)): q=q[::-1]
    print('volta',v['modelo'],len(v['pontos']),'->',len(q)); v['pontos']=[[round(float(x),2),round(float(z),2)] for x,z in q]
# parados: mesma rua e mesmo lado, encostado na guia
for p in C['parados']:
    o=np.array([p['x'],p['z']]); q,m,t,_=min(RUAS,key=lambda r:LineString(r[0]).distance(Point(o))); L=LineString(q); d=L.project(Point(o))
    a=np.array(L.interpolate(d-2).coords[0]); b=np.array(L.interpolate(d+2).coords[0]); u=(b-a)/np.hypot(*(b-a)); n=np.array([-u[1],u[0]]); c=np.array(L.interpolate(d).coords[0])
    lado=1 if (o-c)@n>0 else -1; x,z=c+n*lado*(m-1.15); print('parado',p['modelo'],(p['x'],p['z']),'->',(round(x,1),round(z,1)),'g',p['g'],'eixo',round(float(np.degrees(np.arctan2(u[0],u[1]))),1))
    g=float(np.degrees(np.arctan2(u[0],u[1]))); g=g if abs(((p['g']-g+180)%360)-180)<90 else g+180   # mantem o sentido em que estava
    p.update(x=round(float(x),2),z=round(float(z),2),g=round((g+180)%360-180,1))
# calcadas: no meio da calcada, sem entrar em casa
V=[]
for q,m,t,nome in RUAS:
    l=LineString(q)
    if t or l.length<40: continue
    for lado in (1,-1):
        c=l.offset_curve(lado*(m+RP.medida(8.4 if m>3 else 6,t)[1]/2))
        if c.is_empty: continue
        livre=c.difference(casas.buffer(.6)).difference(LEITO.buffer(.2))
        for g in getattr(livre,'geoms',[livre]):
            if g.geom_type!='LineString' or g.length<30: continue
            k=int(g.length//2.0); V.append([[round(x,2),round(z,2)] for x,z in (g.interpolate(s*g.length/k).coords[0] for s in range(k+1))])
C['passeios']=V; print('calcadas',len(V))
json.dump(C,open('../Jogo_Godot/data/carros.json','w'))
