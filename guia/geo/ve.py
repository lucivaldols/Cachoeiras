from geo import *
xs=np.arange(-250,401,50.)
for z in range(-300,321,60): print(z,np.round(dem(xs,np.full(len(xs),float(z)))).astype(int))
for e in EL:
    t=e.get('tags',{})
    if e['type']=='node' and t: q=dobra(*m2(e['lon'],e['lat'])); print('NO',t,np.round(q),dem(*q).round())
    if 'highway' in t or 'waterway' in t:
        P=jogo(linha(e))
        if (np.abs(P)<800).all(1).any(): print(e['id'],t.get('highway',t.get('waterway')),t.get('name',''),t.get('surface',''),len(P),P[0].round(),P[-1].round(),'alt',dem(P[:1,0],P[:1,1]).round(),dem(P[-1:,0],P[-1:,1]).round())
x=np.linspace(-780,400,13); print('serra',x.round())
for z in (-500,-400,-300,-200,-100,0,150,300): print(z,dem(x,np.full(13,float(z))).round().astype(int))
