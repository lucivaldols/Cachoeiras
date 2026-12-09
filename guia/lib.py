"""Ferramentas de modelagem por codigo: superficies em aneis, paineis, decalques, tubos, materiais PBR."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix, geometry

A = np.array
X, Y, Z = A([1., 0, 0]), A([0, 1., 0]), A([0, 0, 1.])


def sm(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(n < 1e-12, 1, n)


def pchip(x, y, q):
    """interpolacao cubica monotona, coluna a coluna"""
    x = np.asarray(x, float); y = np.asarray(y, float); q = np.asarray(q, float)
    if y.ndim == 1: return pchip(x, y[:, None], q)[:, 0]
    h = np.diff(x)[:, None]; d = np.diff(y, axis=0) / h
    m = np.zeros_like(y)
    if len(x) > 2:
        s = d[:-1] * d[1:] > 0
        w1 = 2 * h[1:] + h[:-1]; w2 = h[1:] + 2 * h[:-1]
        with np.errstate(all='ignore'):
            m[1:-1] = np.where(s, (w1 + w2) / (w1 / d[:-1] + w2 / d[1:]), 0)
    m[0] = d[0]; m[-1] = d[-1]
    i = np.clip(np.searchsorted(x, q) - 1, 0, len(x) - 2)
    t = ((q - x[i]) / (x[i + 1] - x[i]))[:, None]; H = (x[i + 1] - x[i])[:, None]
    return ((2*t**3 - 3*t**2 + 1) * y[i] + (t**3 - 2*t**2 + t) * H * m[i]
            + (-2*t**3 + 3*t**2) * y[i + 1] + (t**3 - t**2) * H * m[i + 1])


def catmull(P, sub=8, closed=False):
    P = np.asarray(P, float); n = len(P); out = []
    for i in range(n if closed else n - 1):
        g = (lambda k: P[k % n]) if closed else (lambda k: P[min(max(k, 0), n - 1)])
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        for k in range(sub):
            t = k / sub
            out.append(.5 * (2*p1 + (p2 - p0)*t + (2*p0 - 5*p1 + 4*p2 - p3)*t*t + (3*p1 - p0 - 3*p2 + p3)*t**3))
    if not closed: out.append(P[-1])
    return A(out)


# ------------------------------------------------------------------ superficies em aneis
class Surf:
    """Pilha de aneis superelipticos. (u, v): u = arco a partir da frente, v = comprimento na linha da frente."""
    def __init__(s, C, AX, AY, RX, RY, N, ref=-90, vref=None):
        s.C = np.asarray(C, float); m = len(s.C); s.m = m
        b = lambda a: np.broadcast_to(np.asarray(a, float), (m, 3))
        c = lambda a: np.broadcast_to(np.asarray(a, float), (m,))
        s.AX, s.AY, s.RX, s.RY, s.N = b(AX), b(AY), c(RX), c(RY), c(N)
        th = np.radians(ref + np.linspace(-180, 180, 361))
        co, si = np.cos(th), np.sin(th)
        e = (2 / s.N)[:, None]
        px = np.sign(co) * np.abs(co) ** e * s.RX[:, None]; py = np.sign(si) * np.abs(si) ** e * s.RY[:, None]
        s.P = s.C[:, None] + px[..., None] * s.AX[:, None] + py[..., None] * s.AY[:, None]
        d = np.linalg.norm(np.diff(s.P, axis=1), axis=2)
        s.U = np.concatenate([np.zeros((m, 1)), np.cumsum(d, 1)], 1); s.L = s.U[:, -1]
        s.U = s.U - s.U[:, 180:181]
        f = s.P[:, 180]
        s.V = np.concatenate([[0], np.cumsum(np.maximum(np.linalg.norm(np.diff(f, axis=0), axis=1), 1e-6))])
        if vref is not None: s.V += vref - np.interp(vref, f[:, 2], s.V)

    def pos(s, u, v):
        i = int(np.clip(np.searchsorted(s.V, v) - 1, 0, s.m - 2)); t = (v - s.V[i]) / (s.V[i + 1] - s.V[i])
        r = [A([np.interp(u, s.U[k], s.P[k, :, c]) for c in range(3)]) for k in (i, i + 1)]
        return r[0] * (1 - t) + r[1] * t

    def at(s, u, v, e=.003):
        p = s.pos(u, v)
        n = np.cross(s.pos(u + e, v) - s.pos(u - e, v), s.pos(u, v + e) - s.pos(u, v - e))
        return p, unit(n)

    def map(s, uv, off=0.):
        off = np.broadcast_to(off, (len(uv),)); out = np.empty((len(uv), 3))
        for k, (u, v) in enumerate(uv):
            p, n = s.at(u, v); out[k] = p + n * off[k]
        return out

    def grid(s, N):
        G = np.empty((s.m, N + 1, 3)); UV = np.empty((s.m, N + 1, 2))
        for i in range(s.m):
            u = np.linspace(-s.L[i] / 2, s.L[i] / 2, N + 1)
            u0 = np.interp(u, [s.U[i, 0], 0, s.U[i, -1]], [s.U[i, 0], 0, s.U[i, -1]])
            for c in range(3): G[i, :, c] = np.interp(u0, s.U[i], s.P[i, :, c])
            UV[i, :, 0] = np.linspace(-.5, .5, N + 1) * s.L.max(); UV[i, :, 1] = s.V[i]
        return G, UV

    def mesh(s, N=32, caps=(True, True), disp=None):
        G, UV = s.grid(N)
        if disp: G = disp(G, s)
        return tube_grid(G[:, :-1], UV, caps)


def tube_grid(G, UV, caps=(True, True)):
    m, N = G.shape[:2]; V = [tuple(p) for p in G.reshape(-1, 3)]; F = []; T = []
    for i in range(m - 1):
        for j in range(N):
            k = (j + 1) % N
            F.append((i*N + j, i*N + k, (i+1)*N + k, (i+1)*N + j))
            T.append([UV[i, j], UV[i, j+1], UV[i+1, j+1], UV[i+1, j]])
    for e, i in ((0, 0), (1, m - 1)):
        if caps[e]:
            V.append(tuple(G[i].mean(0))); c = len(V) - 1
            for j in range(N):
                k = (j + 1) % N
                F.append((i*N + k, i*N + j, c) if e == 0 else (i*N + j, i*N + k, c))
                a, b = (UV[i, j+1], UV[i, j]) if e == 0 else (UV[i, j], UV[i, j+1])
                T.append([a, b, (a + b) / 2])
    return V, F, T


def column(K, m=30, ref=-90, vref=None, n=None):
    """K: linhas (z, cx, cy, rx, ry, n) -> superficie vertical suave"""
    K = np.asarray(K, float); d = np.concatenate([[0], np.cumsum(np.abs(np.diff(K[:, 0])) + np.abs(np.diff(K[:, 3])) * .7 + 1e-5)])
    D = pchip(d, K, np.linspace(0, d[-1], m))
    return Surf(D[:, [1, 2, 0]], X, Y, np.maximum(D[:, 3], 1e-4), np.maximum(D[:, 4], 1e-4), D[:, 5], ref, vref)


def sweep(path, R, hint=Y, n=2., m=None, ref=-90):
    """path: pontos; R: (t, rx, ry) com t 0..1 ou numero; 'hint' vira o eixo AY do anel"""
    P = np.asarray(path, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); d /= d[-1]
    if m: q = np.linspace(0, 1, m); P = pchip(d, P, q); d = q
    T = unit(np.gradient(P, d, axis=0))
    H = np.broadcast_to(np.asarray(hint, float), P.shape)
    AYs = unit(H - (H * T).sum(1)[:, None] * T); AXs = np.cross(AYs, T)
    if np.isscalar(R): rx = ry = np.full(len(P), R)
    else:
        R = np.asarray(R, float); q = pchip(R[:, 0], R[:, 1:], d); rx, ry = q[:, 0], q[:, -1]
    return Surf(P, AXs, AYs, np.maximum(rx, 1e-4), np.maximum(ry, 1e-4), n, ref)


def tube(path, r, N=8, closed=False, caps=True):
    P = np.asarray(path, float); n = len(P); r = np.broadcast_to(r, (n,))
    T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else unit(np.gradient(P, axis=0))
    a = np.cross(T[0], Z if abs(T[0][2]) < .9 else X); a = unit(a); G = []; fr = []
    for i in range(n):
        a = unit(a - T[i] * (a @ T[i])); fr.append(a)
    if closed:
        b = unit(fr[-1] - T[0] * (fr[-1] @ T[0])); ang = math.atan2(np.cross(b, fr[0]) @ T[0], b @ fr[0])
    for i in range(n):
        a = fr[i]; b = np.cross(T[i], a); o = ang * i / n if closed else 0
        t = np.linspace(0, 2*np.pi, N, endpoint=False) + o
        G.append(P[i] + r[i] * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b))
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    if closed: G.append(G[0]); L = np.append(L, L[-1] + np.linalg.norm(P[0] - P[-1])); caps = False
    G = A(G); UV = np.stack(np.broadcast_arrays(np.linspace(0, 1, N+1)[None] * 2*np.pi*r.max(), L[:, None]), -1)
    return tube_grid(G, UV, (caps, caps))


def lathe(prof, N=32, caps=(True, True), sx=1., sy=1.):
    """prof: (r, z) -> revolucao em Z"""
    p = np.asarray(prof, float); t = np.linspace(0, 2*np.pi, N + 1)
    G = np.stack([p[:, :1] * np.cos(t) * sx, p[:, :1] * np.sin(t) * sy, np.repeat(p[:, 1:], N+1, 1)], -1)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    UV = np.stack(np.broadcast_arrays(t[None] * p[:, 0].max(), L[:, None]), -1)
    return tube_grid(G[:, :-1], UV, caps)


def box(size, bev=.004, seg=2, taper=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        k = taper if taper and v.co.z > 0 else 1
        v.co = Vector((v.co.x * size[0] * k, v.co.y * size[1] * k, v.co.z * size[2]))
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, profile=.5, affect='EDGES')
    bm.verts.index_update()
    V = [tuple(v.co) for v in bm.verts]; F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    return V, F, boxuv(V, F)


def ball(size, N=14, M=9):
    t = np.linspace(-np.pi/2, np.pi/2, M + 2)[1:-1]
    g = lathe(np.stack([np.cos(t), np.sin(t)], 1), N)
    V = A(g[0]); V[-2] = (0, 0, -1); V[-1] = (0, 0, 1)
    return [tuple(p) for p in V * A(size)], g[1], [[A(q) * max(size) for q in f] for f in g[2]]


def boxuv(V, F):
    V = np.asarray(V); out = []
    for f in F:
        p = V[list(f)]; n = np.abs(np.cross(p[1] - p[0], p[2] - p[0])); a = int(n.argmax())
        out.append([q[[k for k in range(3) if k != a]] for q in p])
    return out


# ------------------------------------------------------------------ coisas coladas numa superficie
def _lin(L, r, b, mid):
    L /= 2; e = [0, b, b + (r - b) * .5, r] if r > b else [0, b]
    inner = np.linspace(-L + e[-1], L - e[-1], mid + 1)[1:-1]
    return np.concatenate([[-L + k for k in e], inner, [L - k for k in e[::-1]]])


def panel(S, u, v, w, h, t, r=.012, b=.004, mid=(5, 5), bulge=0., rot=0., shape=None):
    """placa arredondada acompanhando a superficie S; t = altura; bulge = barriga"""
    xs, ys = _lin(w, r, b, mid[0]), _lin(h, r, b, mid[1]); nx, ny = len(xs), len(ys)
    g = np.stack(np.meshgrid(xs, ys), -1).reshape(-1, 2)
    c = np.maximum(np.abs(g) - (A([w, h]) / 2 - r), 0) / r
    k = (c[:, 0] > 0) & (c[:, 1] > 0)
    q = c.copy(); q[:, 0] = c[:, 0] * np.sqrt(1 - c[:, 1]**2 / 2); q[:, 1] = c[:, 1] * np.sqrt(1 - c[:, 0]**2 / 2)
    sg = np.sign(g); g2 = g.copy(); g2[k] = (sg * ((A([w, h]) / 2 - r) + q * r))[k]
    I, J = np.meshgrid(range(nx), range(ny)); I, J = I.ravel(), J.ravel()
    edge = (I == 0) | (I == nx-1) | (J == 0) | (J == ny-1)
    H = np.where(edge, t * .62, t) + bulge * (1 - (g[:, 0]*2/w)**2) * (1 - (g[:, 1]*2/h)**2)
    if shape: g2 = shape(g2)
    ca, sa = math.cos(rot), math.sin(rot)
    uv = np.stack([u + g2[:, 0]*ca - g2[:, 1]*sa, v + g2[:, 0]*sa + g2[:, 1]*ca], 1)
    P = S.map(uv, H); V = [tuple(p) for p in P]
    F = [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
    loop = [i for i in range(nx)] + [j*nx + nx-1 for j in range(1, ny)] + [(ny-1)*nx + i for i in range(nx-2, -1, -1)] + [j*nx for j in range(ny-2, 0, -1)]
    base = len(V); V += [tuple(p) for p in S.map(uv[loop], -.003)]; n = len(loop)
    F += [(base+a, base+(a+1) % n, loop[(a+1) % n], loop[a]) for a in range(n)]
    uu = np.concatenate([g2, g2[loop] * 1.02])
    return V, F, [[uu[i] for i in f] for f in F]


def _inside(P, polys):
    c = np.zeros(len(P), bool)
    for Q in polys:
        a = Q; b = np.roll(Q, -1, 0)
        for (x1, y1), (x2, y2) in zip(a, b):
            if y1 == y2: continue
            k = ((y1 > P[:, 1]) != (y2 > P[:, 1])) & (P[:, 0] < (x2-x1) * (P[:, 1]-y1) / (y2-y1) + x1)
            c ^= k
    return c


def _dist(P, polys):
    d = np.full(len(P), 1e9)
    for Q in polys:
        a = Q; e = np.roll(Q, -1, 0) - a
        for p, q in zip(a, e):
            t = np.clip(((P - p) @ q) / max(q @ q, 1e-18), 0, 1); d = np.minimum(d, np.linalg.norm(P - p - t[:, None]*q, axis=1))
    return d


def fill2d(polys, step, extra=0):
    """triangula contornos (com furos) com pontos internos -> pontos 2D, faces, distancia a borda"""
    polys = [np.asarray(p, float) for p in polys]
    lo = np.concatenate(polys).min(0); hi = np.concatenate(polys).max(0)
    pts = [p for p in polys]; edges = []; o = 0
    for p in polys:
        n = len(p); edges += [(o + i, o + (i+1) % n) for i in range(n)]; o += n
    g = []
    for j, y in enumerate(np.arange(lo[1], hi[1], step * .87)):
        for x in np.arange(lo[0] + (j % 2) * step / 2, hi[0], step): g.append((x, y))
    if g:
        g = A(g); g = g[_inside(g, polys)]
        if len(g): g = g[_dist(g, polys) > step * .45]; pts.append(g)
    P = np.concatenate(pts)
    v, _, f, *_ = geometry.delaunay_2d_cdt([Vector(p) for p in P], edges, [], 0, 1e-7)
    v = A([tuple(p) for p in v]); f = [t for t in f]
    ce = A([v[list(t)].mean(0) for t in f]); k = _inside(ce, polys)
    F = [tuple(t) if np.cross(np.append(v[t[1]]-v[t[0]], 0), np.append(v[t[2]]-v[t[0]], 0))[2] > 0 else tuple(t[::-1]) for t, q in zip(f, k) if q]
    return v, F, _dist(v, polys)


def decal(S, polys, u, v, scale=1., off=.0015, step=.012):
    o = []
    for grp in polys:
        P, F, _ = fill2d([np.asarray(q, float) * scale for q in grp], step)
        o.append(([tuple(p) for p in S.map(P + A([u, v]), off)], F, [[P[i] for i in f] for f in F]))
    return join(o)


_txt = {}
def text2d(s, font='C:/Windows/Fonts/seguibl.ttf', res=3):
    if (s, font) in _txt: return _txt[s, font]
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.align_x = 'CENTER'; c.resolution_u = res
    try: c.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception: pass
    o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V = A([v.co[:2] for v in me.vertices]); F = [tuple(p.vertices) for p in me.polygons if p.area > 1e-9]
    F = [f if np.cross(np.append(V[f[1]]-V[f[0]], 0), np.append(V[f[2]]-V[f[0]], 0))[2] >= 0 else f[::-1] for f in F]
    bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    V[:, 0] -= (V[:, 0].min() + V[:, 0].max()) / 2; V /= V[:, 1].max()
    _txt[s, font] = V, F; return V, F


def text(S, s, u, v, h, off=.0016, wide=1.):
    V, F = text2d(s); P = V * A([h * wide, h])
    return [tuple(p) for p in S.map(P + A([u, v]), off)], F, [[P[i] for i in f] for f in F]


class Plane(Surf):
    """superficie plana: origem, eixo u, eixo v"""
    def __init__(s, o, u=X, v=Z): s.o, s.u, s.v = A(o, float), A(u, float), A(v, float); s.n = np.cross(s.u, s.v)
    def pos(s, u, v): return s.o + s.u * u + s.v * v
    def at(s, u, v, e=0): return s.pos(u, v), s.n


def logo():
    stroke = [(-.50, 0), (-.28, .33), (-.20, .24), (0, .60), (.17, .30), (.25, .38), (.50, 0), (.41, 0), (.25, .24), (.165, .155), (0, .445), (-.19, .10), (-.28, .19), (-.41, 0)]
    fill = [(-.29, 0), (-.13, .13), (-.08, .09), (0, .32), (.07, .12), (.13, .10), (.29, 0)]
    return [[stroke]], [[fill]]


def stitches(S, uv, off=.001, L=.006, gap=.0045, w=.0009):
    """pontos de costura ao longo de uma linha (u, v)"""
    uv = np.asarray(uv, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(uv, axis=0), axis=1))]); o = []
    for a in np.arange(0, d[-1] - L, L + gap):
        q = [A([np.interp(a + k, d, uv[:, 0]), np.interp(a + k, d, uv[:, 1])]) for k in (0, L)]
        t = unit(q[1] - q[0]); n = A([-t[1], t[0]]) * w
        c = [q[0] - n, q[1] - n, q[1] + n, q[0] + n]
        V = [tuple(p) for p in np.concatenate([S.map(c, off - .001), S.map([p * .9 + (q[0] + q[1]) * .05 for p in c], off + .0009)])]
        F = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        o.append((V, F, boxuv(V, F)))
    return join(o)


def rrect(u, v, w, h, r=.01, inset=0., k=4):
    w, h = w/2 - inset, h/2 - inset; r = max(r - inset, .001); o = []
    for cx, cy, a in ((w-r, h-r, 0), (-w+r, h-r, 90), (-w+r, -h+r, 180), (w-r, -h+r, 270)):
        for t in np.linspace(a, a + 90, k): o.append((u + cx + r*math.cos(math.radians(t)), v + cy + r*math.sin(math.radians(t))))
    return o + o[:1]


# ------------------------------------------------------------------ juntar, transformar
def join(L):
    V, F, T = [], [], []
    for v, f, t in L:
        o = len(V); V += list(v); F += [tuple(i + o for i in q) for q in f]; T += list(t)
    return V, F, T


def xf(g, M):
    M = np.asarray(M, float); V = A(g[0]) @ M[:3, :3].T + M[:3, 3]
    flip = np.linalg.det(M[:3, :3]) < 0
    return [tuple(p) for p in V], [f[::-1] for f in g[1]] if flip else g[1], [t[::-1] for t in g[2]] if flip else g[2]


def T(x=0, y=0, z=0): return np.asarray(Matrix.Translation((x, y, z)))
def R(deg, ax): return np.asarray(Matrix.Rotation(math.radians(deg), 4, ax))
def mir(g): return xf(g, np.diag([-1., 1, 1, 1]))


def frame(p, n, up=Z):
    """matriz: Z local = normal n, Y local ~ up"""
    n = unit(n); x = unit(np.cross(up, n)); M = np.eye(4); M[:3, 0] = x; M[:3, 1] = np.cross(n, x); M[:3, 2] = n; M[:3, 3] = p
    return M


def solid(G, t, UVs=1., rim=.5):
    """grade aberta (m, n, 3) -> casca fechada com espessura t e borda arredondada"""
    G = np.asarray(G, float); m, n = G.shape[:2]
    Nn = unit(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)))
    d1 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G.mean(1), axis=0), axis=1))])
    d2 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[m//2], axis=0), axis=1))])
    uv = np.stack(np.meshgrid(d2, d1), -1).reshape(-1, 2)
    V = np.concatenate([(G + Nn*t/2).reshape(-1, 3), (G - Nn*t/2).reshape(-1, 3)]); o = m*n
    F = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(m-1) for j in range(n-1)]
    F += [tuple(k + o for k in f[::-1]) for f in F]
    loop = list(range(n)) + [i*n+n-1 for i in range(1, m)] + [(m-1)*n+j for j in range(n-2, -1, -1)] + [i*n for i in range(m-2, 0, -1)]
    c = G.reshape(-1, 3)[loop]; nx = np.roll(c, -1, 0) - np.roll(c, 1, 0); out = unit(np.cross(nx, Nn.reshape(-1, 3)[loop]))
    b = len(V); V = np.concatenate([V, c + out * t * rim]); k = len(loop); uv = np.concatenate([uv, uv, uv[loop]])
    for a in range(k):
        e = (a+1) % k; F += [(b+a, b+e, loop[e], loop[a]), (loop[a]+o, loop[e]+o, b+e, b+a)]
    return [tuple(p) for p in V], F, [[uv[i] for i in f] for f in F]


# ------------------------------------------------------------------ objetos
def coll(path):
    c = bpy.context.scene.collection
    for n in path.split('/'):
        k = c.children.get(n)
        if not k: k = bpy.data.collections.new(n); c.children.link(k)
        c = k
    return c


def make(name, parts, where, sharp=40, parent=None, uvscale=1.):
    """parts: lista de (geometria, material)"""
    if isinstance(parts, tuple): parts = [parts]
    V, F, T_ = join([g for g, _ in parts]); me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], F)
    ms = []
    for _, m in parts:
        if m not in ms: ms.append(m); me.materials.append(m)
    idx = [ms.index(m) for g, m in parts for _ in g[1]]
    me.polygons.foreach_set('material_index', idx)
    uv = me.uv_layers.new(name='UV')
    uv.data.foreach_set('uv', np.concatenate([np.asarray(t, float).reshape(-1, 2) for t in T_]).ravel() * uvscale)
    me.polygons.foreach_set('use_smooth', [True] * len(F))
    me.update(); me.set_sharp_from_angle(angle=math.radians(sharp))
    if me.validate(): print('AVISO malha corrigida:', name)
    ob = bpy.data.objects.new(name, me); coll(where).objects.link(ob)
    if parent: ob.parent = parent
    return ob


# ------------------------------------------------------------------ materiais PBR (texturas geradas, exportam para jogo)
SZ = 512; rng = np.random.default_rng(7); _tex = {}


def fft(a=1.6, lo=1, hi=256, sx=1., sy=1., seed=0):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(SZ) * SZ; kx, ky = np.meshgrid(f, f); k = np.hypot(kx * sx, ky * sy)
    w = np.where((k >= lo) & (k <= hi), np.maximum(k, 1e-9) ** -a, 0)
    n = np.fft.ifft2(np.fft.fft2(r.normal(size=(SZ, SZ))) * w).real
    return n / n.std()


def cells(n, seed):
    r = np.random.default_rng(seed); p = r.random((n, 2)); g = np.stack(np.meshgrid(np.arange(SZ), np.arange(SZ)), -1) / SZ
    d1 = np.full((SZ, SZ), 9.); d2 = d1.copy()
    for q in p:
        d = np.abs(g - q); d = np.minimum(d, 1 - d); d = np.hypot(d[..., 0], d[..., 1])
        d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    return np.clip((d2 - d1) * math.sqrt(n), 0, .35) / .35


def height(kind):
    if kind in _tex: return _tex[kind]
    i = np.arange(SZ) / SZ; x, y = np.meshgrid(i, i); tau = 2 * np.pi
    if kind == 'tecido':
        a = np.sin(tau * 40 * x); b = np.sin(tau * 40 * y); ck = np.sign(np.sin(tau*20*x) * np.sin(tau*20*y))
        h = np.where(ck > 0, np.abs(a), np.abs(b)) * .5 + fft(1.2, 1, 60, seed=1) * .25; c = fft(1.0, 5, 40, seed=2)
    elif kind == 'couro':
        h = cells(900, 3) ** .6 + fft(1.4, 2, 40, seed=4) * .25; c = fft(1.1, 4, 60, seed=5)
    elif kind == 'madeira':
        g = fft(1.3, 1, 200, sx=1, sy=9, seed=6); h = g * .6 + np.sin(tau * (6 * x + .12 * fft(2, 1, 8, seed=7))) * .35; c = h
    elif kind == 'cabelo':
        h = fft(1.0, 4, 120, sx=1, sy=3.5, seed=8) * .6; c = fft(1.5, 1, 40, seed=9)
    elif kind == 'plastico':
        h = fft(.4, 30, 200, seed=10) * .3; c = fft(1.6, 1, 10, seed=11)
    _tex[kind] = h, c; return h, c


def image(name, arr, color):
    im = bpy.data.images.get(name)
    if im: return im
    im = bpy.data.images.new(name, arr.shape[1], arr.shape[0], alpha=False)
    im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    px = np.ones(arr.shape[:2] + (4,), np.float32); px[..., :3] = np.clip(arr, 0, 1); im.pixels.foreach_set(px.ravel())
    im.update(); im.pack(); return im


def hexrgb(h): return A([int(h[i:i+2], 16) / 255 for i in (1, 3, 5)])
def lin(c): c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def mat(name, color, rough=.6, metal=0., kind=None, tile=.12, bump=.5, vary=.05, emit=0., alpha=1., coat=0., sss=0., img=None):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); c = hexrgb(color)
    b.inputs['Base Color'].default_value = (*lin(c), 1); m.diffuse_color = (*lin(c), 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .15
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Scale'].default_value = .02; b.inputs['Subsurface Radius'].default_value = (1, .35, .2)
    if emit: b.inputs['Emission Color'].default_value = (*lin(c), 1); b.inputs['Emission Strength'].default_value = emit
    if alpha < 1: b.inputs['Alpha'].default_value = alpha; m.surface_render_method = 'BLENDED'
    def tex(im, sc):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = im
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sc, sc, sc); uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UV'
        nt.links.new(uv.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs[0]); return n
    if kind:
        h, v = height(kind); s = 1 / tile
        alb = c[None, None] * (1 + vary * np.clip(v, -2.5, 2.5))[..., None]
        if kind != 'plastico': alb = alb * (1 - .10 * (1 - np.clip(h, 0, 1)))[..., None]
        nt.links.new(tex(image(name + '_cor', alb, True), s).outputs[0], b.inputs['Base Color'])
        gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 1.5; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 1.5
        nn = unit(np.stack([-gx, -gy, np.ones_like(h)], -1)) * .5 + .5
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'UV'; nm.inputs['Strength'].default_value = bump
        nt.links.new(tex(image(kind + '_normal', nn, False), s).outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
        ro = np.repeat(np.clip(rough + .05 * v - .08 * (np.clip(h, 0, 1) - .5), .05, 1)[..., None], 3, 2); ro[..., 2] = metal
        sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex(image(name + '_rugosidade', ro, False), s).outputs[0], sep.inputs[0])
        nt.links.new(sep.outputs[1], b.inputs['Roughness'])
    if img is not None:
        nt.links.new(tex(image(name + '_cor', img, True), 1).outputs[0], b.inputs['Base Color'])
    return m
