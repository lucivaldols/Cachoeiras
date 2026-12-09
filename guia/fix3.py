p='cenarios.py'; s=open(p,encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b)
r("R_.append(rock((-.42, .22, .62), (.30, .26, .36), 501, 20)); R_.append(rock((.45, .18, .45), (.28, .26, .30), 502, 20)); ","")
r(", ((sd*1.15, -.05, 3.95), dict(n=10, L=.35, h=.10, seed=11 + sd))]","]")
r("rock((0, 0, .60), (1.0, .82, .76), 901","rock((0, 0, .46), (1.0, .82, .80), 901")
i=s.index("q = r*np.sqrt(np.clip(1 - np.clip((t*L"); j=s.index("D = unit(np.gradient(P, axis=0)); x =",i)
s=s[:i]+"w = np.linspace(0, 1.5, 10)[1:]; d = unit(P[-1] - P[-2]); q = r*np.interp(t*L, [0, .12, .3], [.82, .95, 1]); P = np.concatenate([P, P[-1] + np.sin(w)[:, None]*d*r*1.05]); q = np.concatenate([q, q[-1]*np.cos(w)]); "+s[j:]
r("range(1, m_ - 3)","range(1, m_ - 2)")
open(p,'w',encoding='utf8').write(s)
