"""Mede quantas casas entram na rua (leito + calcada)."""
import os,sys; R=os.path.dirname(os.path.abspath(__file__))+'/..'; os.chdir(R)
src=open('itaitu.py',encoding='utf-8').read().split("def plano(P,m,y):")[0]; __file__=os.path.abspath('itaitu.py'); exec(src)
from collections import Counter
print('tipos', Counter((w,t) for _,w,t,_ in RUAS))
for nome,(lp,ls) in dict(atual=(4.2,3.3), padrao=(3.5+1.5,2.75+1.2)).items():
    via=shapely.union_all([LineString(q).buffer((lp if w==4.2 else ls) if not t else 2.75) for q,w,t,_ in RUAS])
    inv=[(i,p.intersection(via).area,p.area) for i,p in polis.items() if p.intersects(via)]
    print(nome,'casas',len(polis),'invadem',len(inv),'muito(>30%)',sum(a/b>.3 for _,a,b in inv),'area invadida',round(sum(a for _,a,_ in inv)))
