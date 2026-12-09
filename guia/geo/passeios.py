"""Caminhos de quem anda a pe: a calcada de cada rua (meia largura + 0,9 m), sem passar dentro de casa. Grava 'passeios' em data/carros.json"""
import os,sys; R=os.path.dirname(os.path.abspath(__file__))+'/..'; os.chdir(R)
src=open('itaitu.py',encoding='utf-8').read().split("ruas=[LineString")[0]; __file__=os.path.abspath('itaitu.py'); exec(src)
casas=shapely.union_all([Polygon(jogo(np.array(b['c']))).buffer(.7) for b in CASAS])
C=json.load(open('../Jogo_Godot/data/carros.json')); V=[]
for q,w_,tr,nome in RUAS:
    l=LineString(q)
    if tr or l.length<40: continue
    for lado in (1,-1):
        c=l.offset_curve(lado*(w_/2+0.9))
        if c.is_empty: continue
        livre=c.difference(casas)
        for p in getattr(livre,'geoms',[livre]):
            if p.geom_type!='LineString' or p.length<30: continue
            n=int(p.length//2.0); V.append([[round(x,2),round(z,2)] for x,z in (p.interpolate(t*p.length/n).coords[0] for t in range(n+1))])
print(len(V),'calcadas', round(sum(len(v)*2 for v in V)),'m; larguras',sorted({w for _,w,_,_ in RUAS}))
C['passeios']=V; json.dump(C,open('../Jogo_Godot/data/carros.json','w'))
