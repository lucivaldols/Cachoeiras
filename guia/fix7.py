def ed(p,*R):
    s=open(p,encoding='utf8').read()
    for a,b in R: assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
    open(p,'w',encoding='utf8').write(s)
ed('elenco.py',("puff((0, .215, 1.685), (.235, .125, .165), 125","puff((0, .200, 1.700), (.270, .135, .195), 150"),("(.225, .110, .175), 115","(.265, .115, .185), 130"),("(.150, .085, .125), 58","(.185, .090, .130), 70"))
ed('bichos.py',("((0, .03, .56), (.185","((0, .03, .515), (.195"),("((-.25, .04, .36), (.165","((-.215, .05, .36), (.17"),("((.235, .06, .34), (.135","((.205, .06, .34), (.145"))
s=open('monta.py',encoding='utf8').read(); i=s.index("        so(n); r=gl[n][1]; V=lim(n)"); j=s.index("    bpy.data.objects.remove(c); log('objetos')")
s=s[:i]+"""        so(n); r=gl[n][1]; V=lim(n); d=unit((.55,-1,.30) if gl[n][3] or n.startswith('C_') else (.35,-1,.35))
        if n in('Fogo_Florestal','Enxurrada','Deslizamento','Borboleta'): d=unit((.18,-1,.12))
        rt_=unit(np.cross(Z,d)); up=np.cross(d,rt_); a,b=V@rt_,V@up; k=min(1.78/(a.max()-a.min()),1.50/(b.max()-b.min())); lo,hi=V.min(0)*k,V.max(0)*k; r.scale=(k,)*3; o=A([-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,0]); r.location=o; W=V*k+o; t=rt_*(W@rt_).min()*.5+rt_*(W@rt_).max()*.5+up*((W@up).min()+(W@up).max())*.5-up*.10
        c.location=t+d*4.3; c.rotation_euler=Vector(-d).to_track_quat('-Z','Y').to_euler(); shot(c,f'{P_}/{n}.png',rs(700,700),smp); r.scale=(1,)*3; r.location=(0,0,0)
"""+s[j:]
open('monta.py','w',encoding='utf8').write(s)
