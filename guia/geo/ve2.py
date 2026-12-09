from geo import *
from shapely.geometry import Polygon
P=[]
for i,b in enumerate(CASAS):
    x,z=dobra(*m2(*np.array(b['c']).T)); p=Polygon(list(zip(x,z)))
    if p.area>250 and abs(p.centroid.x)<420: print(i,round(p.area),[round(v) for v in p.bounds],len(x),np.round(list(zip(x,z)),1).tolist())
for e in EL:
    if e.get('tags',{}).get('leisure') or e.get('tags',{}).get('building') or e.get('tags',{}).get('landuse')=='cemetery': print(e['tags'],jogo(linha(e)).round(1).tolist())
for e in EL:
    if e['id'] in (922994535,922994536,1368754386,630,1167232555): print(e['id'],jogo(linha(e)).round().astype(int).tolist()[:70])
