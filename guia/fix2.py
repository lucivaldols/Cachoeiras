p='bichos.py'; s=open(p,encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b)
r("a, b = P[0] - unit(P[1] - P[0])*q[0]*.6, P[-1] + unit(P[-1] - P[-2])*q[-1]*.6; P = np.concatenate([[a], P, [b]]); q = np.concatenate([[q[0]*.55], q, [q[-1]*.55]])",
"da, db = unit(P[0] - P[1]), unit(P[-1] - P[-2]); w = np.radians([80, 58, 30]); a = [P[0] + da*q[0]*.9*math.sin(i) for i in w]; b = [P[-1] + db*q[-1]*.9*math.sin(i) for i in w[::-1]]; ca, cb = q[0]*np.cos(w), q[-1]*np.cos(w[::-1]); P = np.concatenate([a, P, b]); q = np.concatenate([ca, q, cb])")
# sobrancelha apoiada na superficie
i=s.index("            if brow or angry:"); j=s.index("\n",i)
s=s[:i]+"""            if brow or angry:
                a = (-24 if angry else 8)*sd; B = M @ T(0, r*(1.02 if angry else 1.42), 0); q = B[:3, 3]; h2, n2, *_ = s.bvh.ray_cast(Vector(q + dd*.5), Vector(-dd)); nn = unit(A(n2)*.6 + dd*.4) if h2 else dd; q = (A(h2) if h2 else q) + dd*(r*.30 if angry else 0); br.append(xf(xf(box((r*2.0, r*(.55 if angry else .36), r*.42), r*.16, 2), R(-a, 'Z')), frame(q, nn)))"""+s[j:]
r("E(HC + A([q*.016, -.192, .010]), (.005, .004, .005))","E(A(s.bvh.ray_cast(Vector(HC + A([q*.018, -1, .012])), Vector((0, 1, 0)))[0]), (.0055, .004, .0055))")
r("n, k = 73, 26; G, K = [], []","n, k = 121, 40; G, K = [], []")
r("B.append(xf(box((w*2, .060, .062 - .012*t), .016, 3), T(0,","B.append(xf(E((0, 0, 0), (w, .036, .040 - .006*t)), T(0,")
r("o + d*.085 + Z*.062], [.021, .019], 4), C([o + d*.085 + Z*.062, o + d*.150 + Z*.005], [.0185, .015], 4), C([o + d*.150 + Z*.005, o + d*.195 - Z*.143], [.0150, .006], 4)","o + d*.070 + Z*.040], [.022, .020], 4), C([o + d*.070 + Z*.040, o + d*.120 - Z*.015], [.0195, .016], 4), C([o + d*.120 - Z*.015, o + d*.145 - Z*.144], [.0160, .006], 4)")
r("A(V)*A([.135, .165, .095])","A(V)*A([.150, .175, .112])")
open(p,'w',encoding='utf8').write(s)
p='elenco.py'; s=open(p,encoding='utf8').read()
i=s.index("; ln = [solid("); j=s.index("    c = '#3f6330'"); s=s[:i]+"\n"+s[j:]
r("c = '#3f6330'","c = '#47603a'"); r("s.pants('#66753a'","s.pants('#6b7045'")
r("s.boots('#b86a35', '#efece4', '#efece4', '#f4f1ea', sock='#f3f1ec')","s.boots('#ebe5d8', '#f2efe8', '#c08a58', '#b86a35', sock='#f3f1ec')")
r("'braco.L': (30, -25, 30), 'antebraco.L': (90, 0, 0)","'braco.L': (22, -28, 36), 'antebraco.L': (84, 0, 0)")
open(p,'w',encoding='utf8').write(s)
p='personagem.py'; s=open(p,encoding='utf8').read(); r("s.shirt('#4e6b2a')","s.shirt('#546733')"); open(p,'w',encoding='utf8').write(s)
