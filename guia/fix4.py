p='anima.py'; s=open(p,encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)==1,a[:80]; s=s.replace(a,b)
r("'braco.R': (25, -25, 62), 'antebraco.R': (98 + 2*S(TAU*3*t), 0, 22*S(TAU*3*t))","'braco.R': (0, -82 + 14*S(TAU*3*t), 58), 'antebraco.R': (104, 0, 0), 'mao.R': (0, 0, 10*S(TAU*3*t - .6))")
r("for ax, v in zip('XYZ', r):","for ax, v in (r if isinstance(r, list) else zip('XYZ', r)):")
r("{'corpo': (-18, 0, 0), 'cabeca': (14, 0, 0), 'asa.L': (0, -62 - 48*w(t), 34), 'asa.R': (0, 62 + 48*w(t), -34), 'perna.L': (48, 0, 0), 'perna.R': (48, 0, 0)}","{'corpo': (28, 0, 0), 'cabeca': (-24, 0, 0), 'cauda': (-10 + 4*w(t), 0, 0), 'asa.L': [('Y', -82), ('X', 22 + 38*w(t)), ('Z', -72)], 'asa.R': [('Y', 82), ('X', 22 + 38*w(t)), ('Z', 72)], 'perna.L': (62, 0, 0), 'perna.R': (62, 0, 0)}")
r("'cabeca': (-38*b(t), 0, 0)","'cabeca': (-20*b(t), 0, 0)"); r("{c: (17*b(t), 0, 0) for c in tail}","{c: (k*b(t), 0, 0) for c, k in zip(tail, (24, 20, 12, -8, -14))}")
open(p,'w',encoding='utf8').write(s)
p='t_anim.py'; s=open(p,encoding='utf8').read()
r("(('Andar',(1,6,11,16,21,26),70),('Correr',(1,4,7,11,14,17),70),('Joinha',(1,8,15,30,50,58),-15),('Acenar'","(('Acenar'"); r("(fox,'Andar',(1,6,11,16,21,26)),",""); r(",(lizard,'Andar',(1,6,11,16,21,26)),(butterfly,'Voar',(1,4,7,10,13,15))",""); r("_folha_" if 0 else "'/v/anim.png',12","'/v/anim.png',6")
open(p,'w',encoding='utf8').write(s)
