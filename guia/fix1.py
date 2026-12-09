import re
p='bichos.py'; s=open(p,encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:70]; s=s.replace(a,b)
r("np.concatenate([K, K*0, np.zeros(len(P) - 2*nn)]), '#6a5a3a')","np.concatenate([K, K, np.zeros(len(P) - 2*nn)]), '#6a5a3a')")
r("np.concatenate([K, K*0, np.zeros(len(P) - 2*nn)])*.45","np.concatenate([K, K, np.zeros(len(P) - 2*nn)])*.45")
r("kf = lambda P: np.concatenate([K, K*0 + .4, np.full(len(P) - 2*len(K), .75)])","kf = lambda P: np.concatenate([K, K, np.full(len(P) - 2*len(K), .75)])")
# joaninha: pintas como pecas
r("V, F, t = ball((1, 1, 1), 48, 32); V = A(V); V = V*A([.125","V, F, t = ball((1, 1, 1), 72, 44); V = A(V); V = V*A([.125")
r("(1 - sm(.0215, .0245, d), '#141112'), (np.exp","(np.exp")
r("H = A([0, -.135, .062]); s.add('Cabeca'","s.add('Pintas', (both(join([xf(E((0, 0, 0), (.0235, .0235, .0042), N=24, M=8), frame(A(h) - A(n)*.0012, A(n))) for a, b in sp for h, n, *_ in [BVHTree.FromPolygons([tuple(p) for p in V], F).ray_cast(Vector((a, b, 1)), Vector((0, 0, -1)))] if h])), mat('pinta', '#141112', .2, coat=.7)), 'corpo', 80); H = A([0, -.135, .062]); s.add('Cabeca'")
r("V, F, t = ball((1, 1, 1), 44, 28); V = A(V)*A([.135","V, F, t = ball((1, 1, 1), 96, 56); V = A(V)*A([.135")
r("E((.012, -.562, .548), (.013, .010, .018), rx=15)","E((.0, -.540, .562), (.014, .016, .012), rx=25)")
r("'#45a52c', (.4","'#4b9a35', (.4"); r("'#5cbd3a'","'#68b04a'")
open(p,'w',encoding='utf8').write(s)

p='elenco.py'; s=open(p,encoding='utf8').read()
r(".585 if False","") if ".585 if False" in s else 0
i=s.index("    bv = s.bvh(); P, N_ = [], []\n"); j=s.index("    return s\n",i); s=s[:i]+s[j:]
r("largura=.84, altura=.95, olho=1.2","largura=.84, altura=.95, olho=1.2, fino=.82, cintura=.90")
r("(.175, .120, .150), 95","(.235, .125, .165), 125"); r("(.155, .105, .165), 80","(.225, .110, .175), 115"); r("(.105, .080, .115), 40","(.150, .085, .125), 58")
r("rrect(0, 0, .090, .068, .020, k=5)[:-1]], .0052","rrect(0, 0, .090, .068, .020, k=5)[:-1]], .0075")
r(".0048, 8) for sd","0.0065, 8) for sd"); r("(sd*.172, -.185, 1.568), (sd*.190, -.130, 1.568), (sd*.192, -.02, 1.566)","(sd*.165, -.186, 1.568), (sd*.184, -.130, 1.568), (sd*.184, -.02, 1.566)")
r("'#dff0ff', .03, alpha=.10, coat=1.)","'#eef6ff', .35, alpha=.04)")
r("'AMBIENTAL')","'AMBIENTAL', .012)")
r("'braco.R': (42, 0, 16), 'antebraco.R': (84, 0, 0)","'braco.R': (35, -10, 20), 'antebraco.R': (95, 0, 0)")
r("'braco.R': (30, 0, 2), 'antebraco.R': (72, -35, 0)","'braco.R': (22, 38, 4), 'antebraco.R': (80, 0, 0)")
r("'braco.L': (44, 0, 24), 'antebraco.L': (82, 0, 0)","'braco.L': (30, -25, 30), 'antebraco.L': (90, 0, 0)")
r("'braco.R': (18, 0, 6), 'antebraco.R': (78, -20, 0)","'braco.R': (16, 25, 6), 'antebraco.R': (78, 0, 0)")
r("'braco.L': (34, 0, 4), 'antebraco.L': (82, 55, 0)","'braco.L': (28, 45, 6), 'antebraco.L': (85, 0, 0)")
s+='''

def prumo(arm, sd='.L'):
    """deixa o item da mao (cajado) na vertical"""
    bpy.context.view_layer.update(); pb = arm.pose.bones['item' + sd]; M = pb.matrix.copy(); z = M.to_3x3().col[1].normalized(); r = z.rotation_difference(Vector((0, 0, 1)) if z.z > 0 else Vector((0, 0, -1))).to_matrix().to_4x4(); t = Matrix.Translation(M.translation); pb.matrix = t @ r @ t.inverted() @ M; bpy.context.view_layer.update()


def posar(s):
    pose(s.arm, POSES[s.n])
    if s.n == 'Guia': prumo(s.arm)
'''
open(p,'w',encoding='utf8').write(s)

p='personagem.py'; s=open(p,encoding='utf8').read()
r("V = np.array(V, float).reshape(-1, 3)\n","""V = np.array(V, float).reshape(-1, 3); f = s.c.get('fino', 1.); c = s.c.get('cintura', 1.)
        if not full and f != 1:
            a = np.abs(V[:, 0]); k = sm(.26, .33, a)*sm(.60, .66, V[:, 2]); z = np.clip((SHO[2] - V[:, 2])/(SHO[2] - WRI[2]), 0, 1); ax = SHO[0] + (WRI[0] - SHO[0])*z; ay = SHO[1] + (WRI[1] - SHO[1])*z; q = 1 + (f - 1)*k; V[:, 0] = np.sign(V[:, 0])*(ax + (a - ax)*q - .012*k); V[:, 1] = ay + (V[:, 1] - ay)*q
        if not full and c != 1: w = 1 + (c - 1)*np.exp(-((V[:, 2] - .90)/.13)**2)*(1 - sm(.24, .32, np.abs(V[:, 0]))); V[:, 0] *= w
""")
r("[.094, .098, .100], [.1, .104, .106]","[.106, .110, .112], [.112, .116, .118]")
r("(.585 if not short else .5, .345)","(.520 if not short else .5, .345)")
r("def tag(s, cord='#8fae2e', txt='GUIA'):","def tag(s, cord='#8fae2e', txt='GUIA', ht=.017):"); r("txt, 0, -.050, .017,","txt, 0, -.050, ht,")
open(p,'w',encoding='utf8').write(s)
