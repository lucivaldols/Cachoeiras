"""Voltas de quarteirao nas ruas reais, para os carros: grava data/carros.json"""
import os,sys; R=os.path.dirname(os.path.abspath(__file__))+'/..'; os.chdir(R)
src=open('itaitu.py',encoding='utf-8').read().split("ruas=[LineString")[0]; __file__=os.path.abspath('itaitu.py'); exec(src)
from shapely.ops import unary_union,polygonize
L=[LineString(q) for q,*_ in RUAS]; print(len(L),[(n,round(LineString(q).length),w_,t) for q,w_,t,n in RUAS][:40])
U=unary_union([shapely.affinity.scale(l,1.0,1.0) for l in L]); P=sorted(polygonize(U),key=lambda p:-p.area)
for i,p in enumerate(P): print(i,round(p.length),round(p.area),[round(v) for v in p.bounds],round(p.buffer(-1.5).area/max(p.area,1),2))
from shapely.geometry import mapping
V=[]
for i in (4,0,3,5):
    p=P[i].buffer(-1.5,join_style=2).buffer(-3).buffer(3); q=np.array(p.exterior.coords)[:-1]
    L=LineString(np.r_[q,q[:1]]); n=int(L.length//2.5); q=np.array([L.interpolate(t*L.length/n).coords[0] for t in range(n)])
    d=q[1]-q[0]; r=np.array([-d[1],d[0]]); m=(q[0]+q[1])/2+r/np.hypot(*r)*0.8
    if not P[i].contains(Point(m)): q=q[::-1]
    V.append(dict(pontos=[[round(float(x),2),round(float(z),2)] for x,z in q]))
    print(i,len(q),round(L.length))
json.dump(dict(voltas=V),open('../Jogo_Godot/data/carros.json','w'))
