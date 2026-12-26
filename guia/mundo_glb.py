"""Passa o jogo para o mapa real do Blender (GLB). Rodar depois do missoes_itaitu.py e do mundo_glb_blender.py.
O mundo do jogo passa a usar as coordenadas do Blender: x = x do Blender, z = -y do Blender, y = altura do Blender.
Toda posição dos dados (moradores, lugares, placas, carros, bichos, chefes, plantas, caminho) sai do mapa antigo,
que era encurtado a oeste e ao norte (dobra), e vai para o lugar real. A altura vem do chão do Blender.
Lê os dados de guia/v/antes_glb/ (cópia feita na primeira vez), então pode rodar quantas vezes quiser."""
import sys, os, json, math, shutil, numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/geo']; _cwd = os.getcwd(); os.chdir(D + '/geo')
import geo
VILA = 'C:/Users/Lucivaldo/Desktop/itaitu/Vila_Itaitu_3D'
os.chdir(_cwd)
J = os.path.join(D, '..', 'Jogo_Godot'); DD = os.path.join(J, 'data'); ORI = os.path.join(D, 'v', 'antes_glb')
ARQ = ['mapa.json', 'historia.json', 'npcs.json', 'carros.json', 'espalhados.json', 'chefes.json', 'missoes.json', 'terreno.bin', 'altura.bin']
if not os.path.isdir(ORI):
    os.makedirs(ORI)
    for a in ARQ:
        if os.path.exists(os.path.join(DD, a)): shutil.copy2(os.path.join(DD, a), ORI)
LAT0, LON0 = -11.3402767, -40.4866768; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574.
def novo_xz(gx, gz):   # mapa antigo (dobrado) -> Blender -> jogo novo
    x, z = geo.desdobra(np.asarray(gx, float), np.asarray(gz, float)); lon = geo.LO + x / geo.MX; lat = geo.LA - z / geo.MZ
    return (lon - LON0) * KX, -((lat - LAT0) * KY)
ler = lambda a: json.load(open(os.path.join(ORI, a), encoding='utf-8'))
M0 = ler('mapa.json'); ox0, oz0 = M0['origem']; nx0, nz0 = M0['celulas']; p0 = M0['passo']
h0 = np.fromfile(os.path.join(ORI, 'terreno.bin'), np.float32).reshape(nz0, nx0, 4)[..., 0].copy()
if os.path.exists(os.path.join(ORI, 'altura.bin')): h0 = np.fromfile(os.path.join(ORI, 'altura.bin'), np.float32).reshape(nz0, nx0)
def bil(G, ox, oz, p, x, z):
    fx = np.clip((np.asarray(x, float) - ox) / p, 0, G.shape[1] - 1.001); fz = np.clip((np.asarray(z, float) - oz) / p, 0, G.shape[0] - 1.001)
    i, j = fx.astype(int), fz.astype(int); fx -= i; fz -= j
    return (G[j, i] * (1 - fx) + G[j, i + 1] * fx) * (1 - fz) + (G[j + 1, i] * (1 - fx) + G[j + 1, i + 1] * fx) * fz
G = np.load(os.path.join(D, 'v', 'mundo_glb.npz')); H, W, P = G['H'], G['W'], G['P']; OX, OZ, PS = float(G['OX']), float(G['OZ']), float(G['PASSO'])
NZ, NX = H.shape
hn = lambda x, z: bil(H, OX, OZ, PS, x, z)
def ponto(x, z, y=None):
    a, b = novo_xz(x, z); a, b = round(float(a), 2), round(float(b), 2)
    if y is None: return a, b, None
    acima = float(np.clip(y - bil(h0, ox0, oz0, p0, x, z), 0.0, 40.0))
    return a, b, round(float(hn(a, b)) + acima, 2)
n_ = [0]
def anda(o):   # todo dicionário com x e z numéricos é uma posição
    if isinstance(o, dict):
        if isinstance(o.get('x'), (int, float)) and isinstance(o.get('z'), (int, float)):
            o['x'], o['z'], y = ponto(o['x'], o['z'], o.get('y') if isinstance(o.get('y'), (int, float)) else None)
            if y is not None: o['y'] = y
            n_[0] += 1
        for k, v in o.items():
            if k != 'malhas': anda(v)
    elif isinstance(o, list):
        for v in o: anda(v)
def xz(L):   # lista de [x, z]
    for q in L: q[0], q[1], _ = ponto(q[0], q[1]); n_[0] += 1
def xyz(L):  # lista de [x, y, z, ...]
    for q in L: q[0], q[2], q[1] = ponto(q[0], q[2], q[1]); n_[0] += 1
# mapa
M = ler('mapa.json'); anda({k: v for k, v in M.items() if k != 'malhas'})
xyz([M['serra'], M['inicio']] + list(M['pontos'].values()) + M['riacho']); xz(M['caminho'])
for L in M['plantas'].values(): xyz(L)
nas = M0['pontos']['nascente']; M['nascente_agua'] = round(float(hn(*novo_xz(nas[0], nas[2])) + (M0['nascente_agua'] - bil(h0, ox0, oz0, p0, nas[0], nas[2]))), 2)
M['origem'], M['celulas'], M['passo'] = [OX, OZ], [NX, NZ], int(PS); M['mundo_glb'] = True
# mata ao longo das trilhas das cachoeiras (23/12/2026, pedido do usuário). As plantas antigas eram do mapa inventado: saem.
from scipy.ndimage import distance_transform_edt, binary_dilation
Tm, Cm = G['T'].astype(bool), G['C'].astype(bool)
dt = distance_transform_edt(~Tm) * PS                                  # metros até a trilha
proib = binary_dilation(G['P'].astype(bool) | Cm, iterations=2) | (W > -900) | Tm
rng = np.random.default_rng(23)
gzs, gxs = np.mgrid[0:NZ, 0:NX]
plantas = {k: [] for k in ('natureza/Arvore_A', 'natureza/Arvore_B', 'natureza/Arvore_C', 'natureza/Arbusto', 'natureza/Samambaia', 'natureza/Flor_Amarela', 'natureza/Flor_Roxa', 'natureza/Pedra_A', 'natureza/Pedra_B')}
for rep in range(2):                                                    # até 2 sorteios por célula de 4 m
    dens = np.where(dt < 7.0, 0, np.where(dt < 12, 0.2, np.where(dt < 30, 0.2 * (30 - dt) / 18, 0)))
    ok = (rng.random(H.shape) < dens) & ~proib
    js, is_ = np.nonzero(ok)
    for j, i in zip(js, is_):
        x = OX + (i + rng.random()) * PS; z = OZ + (j + rng.random()) * PS; d = dt[j, i]; r = rng.random()
        if r < .55: t = 'natureza/Arvore_' + 'ABC'[rng.integers(3)]; e = rng.uniform(1.3, 2.3)
        elif r < .85: t = 'natureza/Arbusto'; e = rng.uniform(0.8, 1.6)
        elif r < .92 and d < 10: t = 'natureza/Samambaia'; e = rng.uniform(0.8, 1.3)
        elif r < .97 and d < 8: t = ('natureza/Flor_Amarela', 'natureza/Flor_Roxa')[rng.integers(2)]; e = rng.uniform(0.8, 1.2)
        elif rng.random() < .4: t = 'natureza/Pedra_' + 'AB'[rng.integers(2)]; e = rng.uniform(0.6, 1.4)
        else: continue
        plantas[t].append([round(x, 2), round(float(hn(x, z)) - 0.05, 2), round(z, 2), round(rng.uniform(0, 6.283), 2), round(e, 2)])
M['plantas'] = plantas
M['props'] = [p for p in M['props'] if p['m'] == 'cenarios/Placa']   # bancos da praça antiga e o cenário inventado (paredão, barraca, mirante, ponte) caíam no meio das ruas reais
print('mata nas trilhas:', {k.split('/')[1]: len(v) for k, v in plantas.items()})
out = {'mapa.json': M}
for a in ('historia.json', 'npcs.json', 'missoes.json'):
    o = ler(a); anda(o); out[a] = o
C = ler('carros.json')
for v in C.get('voltas', []): xz(v['pontos'])
for v in C.get('passeios', []): xz(v)
anda({k: v for k, v in C.items() if k not in ('voltas', 'passeios')}); out['carros.json'] = C
E = ler('espalhados.json')
for L in E.get('animais', {}).values(): xz(L)
anda(E.get('lixo', [])); out['espalhados.json'] = E
CH = ler('chefes.json')
for c in CH.values():
    if isinstance(c, dict) and 'lugares' in c: xz(c['lugares'])
anda(CH); out['chefes.json'] = CH
# 23/12: árvore e pedra da mata não nascem em rua ou calçada da vila (grade fina de 1 m, com 2 m de folga)
_via_fina = binary_dilation(G['R'] > 0, iterations=2); _FO = float(G['FO']); _antes = sum(len(v) for v in plantas.values())
def _na_via(x, z):
    i = int(round(x - _FO)); j = int(round(z - _FO))
    return 0 <= i < _via_fina.shape[1] and 0 <= j < _via_fina.shape[0] and _via_fina[j, i]
for k in plantas: plantas[k] = [p for p in plantas[k] if not _na_via(p[0], p[2])]
print('plantas tiradas de rua/calçada da vila:', _antes - sum(len(v) for v in plantas.values()))
# 23/12: pontos de missão do mapa antigo -> lugar que dá para chegar no mapa do Blender
QUEDAS = {'Coxinho': (-403, -1105), 'Véu de Noiva': (-1792, -826), 'Piancó': (-104, -2647), 'Arapongas': (-2141, 3476)}
FIXO = {'m_pianco': 'Piancó', 'cachoeira': 'Coxinho'}
Pm, Tm_, Cg = G['P'].astype(bool), G['T'].astype(bool), G['C'].astype(bool)
anda_ok = (Pm | Tm_) & ~Cg
dist_anda, idx_anda = distance_transform_edt(~anda_ok, return_indices=True)
def chega(x, z):
    j = int(np.clip((z - OZ) / PS, 0, NZ - 1)); i = int(np.clip((x - OX) / PS, 0, NX - 1))
    if dist_anda[j, i] * PS <= 30 and not Cg[j, i]: return None
    jj, ii = idx_anda[0][j, i], idx_anda[1][j, i]; nx_, nz_ = OX + (ii + .5) * PS, OZ + (jj + .5) * PS
    d = np.hypot(x - nx_, z - nz_) or 1.0
    qx, qz = nx_ + (x - nx_) / d * 3.0, nz_ + (z - nz_) / d * 3.0      # 3 m ao lado da trilha, do lado onde era
    if Cg[int(np.clip((qz - OZ) / PS, 0, NZ - 1)), int(np.clip((qx - OX) / PS, 0, NX - 1))]: return nx_, nz_   # o lado cai em casa: fica na rua
    return qx, qz
usados = {a for m in out['missoes.json'] if m['tipo'] == 'local' for a in str(m['alvo']).split(',') if a}
movidos = []
def move_lugar(nome, x, z):
    if nome in FIXO:
        qx, qz = QUEDAS[FIXO[nome]]; d = chega(qx + 6, qz + 6); nx_, nz_ = d if d else (qx + 6, qz + 6)
    else:
        d = chega(x, z)
        if d is None: return None
        nx_, nz_ = d
    movidos.append((nome, round(x), round(z), round(nx_), round(nz_))); return nx_, nz_
for nome, l in out['historia.json']['lugares'].items():
    if nome not in usados and nome not in FIXO: continue
    r = move_lugar(nome, l['x'], l['z'])
    if not r: continue
    dx_, dz_ = r[0] - l['x'], r[1] - l['z']; l['x'], l['z'] = round(r[0], 2), round(r[1], 2); l['y'] = round(float(hn(*r)), 2)
    for c in l.get('coisas', []): c['x'] = round(c['x'] + dx_, 2); c['z'] = round(c['z'] + dz_, 2); c['y'] = round(float(hn(c['x'], c['z'])), 2)
for nome, pt in M.get('pontos', {}).items():
    if nome in out['historia.json']['lugares'] or (nome not in usados and nome not in FIXO): continue
    r = move_lugar(nome, pt[0], pt[2])
    if r: M['pontos'][nome] = [round(r[0], 2), round(float(hn(*r)), 2), round(r[1], 2)]
for m in out['missoes.json']:
    if m['id'] == 'mirante': m['andamento'] = 'O mirante fica no alto da serra, na beira da trilha. Siga a linha amarela do mapa.'
print('pontos de missão levados para perto de rua ou trilha:', len(movidos), movidos[:6])
# 23/12: placa no meio da rua vai para a calçada mais perto (ou para a beira da rua); grade R do Blender: 1 rua, 2 calçada
Rg = G['R']; Fh = G['F']; FO_ = float(G['FO']); FP_ = float(G['FP']); RN = Rg.shape[0]
def chao_fino(x, z):
    i = int(round((x - FO_) / FP_)); j = int(round((z - FO_) / FP_))
    return float(Fh[j, i]) if 0 <= i < Fh.shape[1] and 0 <= j < Fh.shape[0] else float(hn(x, z))
def tipo(x, z):
    i = int(round(x - FO_)); j = int(round(z - FO_))
    return int(Rg[j, i]) if 0 <= i < RN and 0 <= j < RN else 0
livre = (Rg != 1)
for dz_ in (-1, 0, 1):
    for dx_ in (-1, 0, 1): livre &= np.roll(np.roll(Rg != 1, dz_, 0), dx_, 1)      # 1 m longe da rua
cal = (Rg == 2) & livre
def tira_da_rua(o):
    x, z = o['x'], o['z']
    if tipo(x, z) != 1: return False
    i0 = int(round(x - FO_)); j0 = int(round(z - FO_)); melhor = None
    for alvo in (cal, livre):
        jj, ii = np.nonzero(alvo[max(0, j0 - 12):j0 + 13, max(0, i0 - 12):i0 + 13])
        if len(jj):
            k = np.argmin((jj + max(0, j0 - 12) - j0) ** 2 + (ii + max(0, i0 - 12) - i0) ** 2)
            melhor = (FO_ + ii[k] + max(0, i0 - 12), FO_ + jj[k] + max(0, j0 - 12)); break
    if melhor is None: return False
    o['x'], o['z'] = round(melhor[0], 2), round(melhor[1], 2); o['y'] = round(chao_fino(*melhor), 2); return True
mov = 0
for l in out['historia.json']['lugares'].values():
    for c in l.get('coisas', []):
        mov += tira_da_rua(c)      # placa, pedra, barraca e planta: nada de cenário no meio da rua
for c in M['props']: mov += tira_da_rua(c)
print('cenário tirado do meio da rua:', mov)
# 23/12: carro parado do mapa antigo caía no meio da rua: vai para a beira da rua mais perto, no sentido da rua
ruaB = Rg == 1; dr = distance_transform_edt(ruaB)
beira = ruaB & (dr >= 1.3) & (dr <= 2.2)
dfz, dfx = np.gradient(dr)
for c in C.get('parados', []):
    i0 = int(round(c['x'] - FO_)); j0 = int(round(c['z'] - FO_))
    if not (0 <= i0 < RN and 0 <= j0 < RN): continue
    jj, ii = np.nonzero(beira[max(0, j0 - 25):j0 + 26, max(0, i0 - 25):i0 + 26])
    if not len(jj): continue
    jj = jj + max(0, j0 - 25); ii = ii + max(0, i0 - 25); k = np.argmin((jj - j0) ** 2 + (ii - i0) ** 2)
    j, i = jj[k], ii[k]; nx2, nz2 = dfx[j, i], dfz[j, i]      # aponta para o meio da rua; a rua corre na perpendicular
    c['x'], c['z'] = round(FO_ + i, 2), round(FO_ + j, 2); c['g'] = round(math.degrees(math.atan2(-nz2, nx2)), 1)
    if 'y' in c: c['y'] = round(chao_fino(c['x'], c['z']), 2)
print('carros parados levados para a beira da rua:', len(C.get('parados', [])))
# estacionamentos no começo das trilhas (Blender: dados/estacionamentos.json) e garagem perto do início: carro e moto parados
EST = json.load(open(os.path.join(VILA, 'dados', 'estacionamentos.json'), encoding='utf-8')) if os.path.exists(os.path.join(VILA, 'dados', 'estacionamentos.json')) else []
for e in EST:
    cx_, cz_ = e['x'], -e['y']; dx_, dz2 = e['dx'], -e['dy']; g = round(math.degrees(math.atan2(dx_, dz2)), 1)
    for mod, u in (('Moto', -4.0), ('Popular', 3.0)):
        x, z = cx_ + dx_ * u, cz_ + dz2 * u
        C.setdefault('parados', []).append({'modelo': mod, 'x': round(x, 2), 'z': round(z, 2), 'g': g})
print('estacionamentos:', len(EST))
ix, iz = M['inicio'][0], M['inicio'][2]; borda = (Rg == 1) & binary_dilation(Rg == 2, iterations=1)
jj, ii = np.nonzero(borda); dd = np.hypot(FO_ + ii - ix, FO_ + jj - iz); ok_ = np.nonzero((dd > 6) & (dd < 25))[0]
if len(ok_):
    k = ok_[np.argmin(dd[ok_])]; gx0, gz0 = FO_ + ii[k], FO_ + jj[k]
    d2 = np.hypot(FO_ + ii - gx0, FO_ + jj - gz0); k2 = np.nonzero(borda[jj, ii] & (d2 > 3.5) & (d2 < 5.5))[0]
    g2 = (FO_ + ii[k2[0]], FO_ + jj[k2[0]]) if len(k2) else (gx0 + 4, gz0)
    M['garagem'] = [[round(gx0, 2), round(gz0, 2)], [round(g2[0], 2), round(g2[1], 2)]]
    print('garagem perto do início:', M['garagem'])
for a, o in out.items(): json.dump(o, open(os.path.join(DD, a), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# chão: altura, normal x, normal z, nível da água
gz_, gx_ = np.gradient(H.astype(np.float64), PS)
nv = np.stack([-gx_, np.ones_like(gx_), -gz_], -1); nv /= np.linalg.norm(nv, axis=-1, keepdims=True)
T = np.stack([H, nv[..., 0], nv[..., 2], W], -1).astype(np.float32); T.tofile(os.path.join(DD, 'terreno.bin'))
if os.path.exists(os.path.join(DD, 'altura.bin')): os.remove(os.path.join(DD, 'altura.bin'))   # cópia em guia/v/antes_glb
# piso (calçamento) e pintura na mesma grade (meio pixel por metro), minimapa da foto de cima
piso = np.zeros((NZ * 2 - 2, NX * 2 - 2, 3), np.uint8); piso[..., 0] = np.kron(P[:-1, :-1], np.ones((2, 2), np.uint8)) * 255
Image.fromarray(piso).resize((int((NX - 1) * PS / 2), int((NZ - 1) * PS / 2)), Image.NEAREST).save(os.path.join(J, 'textures', 'piso.png'))
Image.new('RGB', (int((NX - 1) * PS / 2), int((NZ - 1) * PS / 2))).save(os.path.join(J, 'textures', 'pintura.png'))
Image.open(os.path.join(D, 'v', 'minimapa_glb.png')).convert('RGB').save(os.path.join(J, 'textures', 'minimapa.png'))
print('posições convertidas: %d; grade %d x %d de %.0f m; início %s' % (n_[0], NX, NZ, PS, M['inicio']))
# painel ambiental (MapBiomas): a grade antiga (6 m, mapa dobrado) é reamostrada para o mapa real, célula a célula
import gzip
def velho_xz(x, z):   # jogo novo -> mapa antigo (dobrado)
    lon = LON0 + np.asarray(x, float) / KX; lat = LAT0 - np.asarray(z, float) / KY; a, b = geo.m2(lon, lat); return geo.dobra(a, b)
TJ = ler('territorio.json'); g0 = TJ['grade']; (tx0, tz0), tp, (tnx, tnz) = g0['origem'], g0['passo_m'], g0['tamanho']
raw = np.frombuffer(gzip.decompress(open(os.path.join(ORI, 'territorio.bin'), 'rb').read()), np.uint8).reshape(-1, tnz, tnx)
cx = [tx0, tx0 + tnx * tp, tx0, tx0 + tnx * tp]; cz = [tz0, tz0, tz0 + tnz * tp, tz0 + tnz * tp]
bx = np.linspace(tx0, tx0 + tnx * tp, 60); bz = np.linspace(tz0, tz0 + tnz * tp, 60)
borda = np.concatenate([np.stack([bx, np.full(60, tz0)]), np.stack([bx, np.full(60, tz0 + tnz * tp)]), np.stack([np.full(60, tx0), bz]), np.stack([np.full(60, tx0 + tnx * tp), bz])], 1)
ex, ez = novo_xz(borda[0], borda[1]); PN = 8.0
nx0, nz0 = float(np.floor(ex.min())), float(np.floor(ez.min())); nnx, nnz = int((ex.max() - nx0) / PN) + 1, int((ez.max() - nz0) / PN) + 1
gx, gz = np.meshgrid(nx0 + (np.arange(nnx) + .5) * PN, nz0 + (np.arange(nnz) + .5) * PN); vx, vz = velho_xz(gx, gz)
ii = np.clip(((vx - tx0) / tp).astype(int), 0, tnx - 1); jj = np.clip(((vz - tz0) / tp).astype(int), 0, tnz - 1)
dentro = (vx >= tx0) & (vx < tx0 + tnx * tp) & (vz >= tz0) & (vz < tz0 + tnz * tp)
novo = raw[:, jj, ii]; novo[:, ~dentro] = 0
open(os.path.join(DD, 'territorio.bin'), 'wb').write(gzip.compress(np.ascontiguousarray(novo).tobytes(), 9))
TJ['grade'] = {'origem': [nx0, nz0], 'passo_m': PN, 'tamanho': [nnx, nnz]}; TJ['bin']['tamanho'] = int(novo.size)
for c in TJ['curvas']:
    p = np.asarray(c['p'], float).reshape(-1, 2); a, b = novo_xz(p[:, 0], p[:, 1]); c['p'] = [round(float(v), 1) for v in np.stack([a, b], 1).ravel()]
TJ['aviso'] = 'Cada quadrado é uma célula de 30 m do MapBiomas, no lugar real do mapa.'
json.dump(TJ, open(os.path.join(DD, 'territorio.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('painel ambiental: grade %d x %d de %.0f m, origem %s' % (nnx, nnz, PN, TJ['grade']['origem']))

# colisão: relevo grosso (dividido pelo passo; dentro da grade fina desce 1 m) e fino da vila (0,5 m)
Fh = G['F']; FO_, FP_ = float(G['FO']), float(G['FP']); FN_ = Fh.shape[0]; fim = (FN_ - 1) * FP_
gx = OX + np.arange(NX) * PS; gz = OZ + np.arange(NZ) * PS
dentro = ((gz[:, None] > FO_ + 2) & (gz[:, None] < FO_ + fim - 2)) & ((gx[None, :] > FO_ + 2) & (gx[None, :] < FO_ + fim - 2))
(np.where(dentro, H - 1.0, H) / PS).astype(np.float32).tofile(os.path.join(DD, 'colisao.bin'))
# 23/12: degrau maior que 0,4 m no chão fino vira rampa (o carro parava na emenda da trilha com a rua)
from scipy.ndimage import gaussian_filter, binary_dilation as _bd
Fc = Fh.astype(np.float64)
for _ in range(3):
    dg = np.zeros_like(Fc, bool); dz_ = np.abs(np.diff(Fc, axis=0)) > .4; dx3 = np.abs(np.diff(Fc, axis=1)) > .4
    dg[:-1] |= dz_; dg[1:] |= dz_; dg[:, :-1] |= dx3; dg[:, 1:] |= dx3
    if not dg.any(): break
    zona = _bd(dg, iterations=4); Fc = np.where(zona, gaussian_filter(Fc, 2.0), Fc)
# rampa forte (> 30°) na beira de rua/trilha também vira rampa suave (aterro da estrada de terra a 45° parava o carro)
via = np.repeat(np.repeat(Rg == 1, 2, 0), 2, 1)[:Fc.shape[0], :Fc.shape[1]]
if via.shape != Fc.shape: via = np.pad(via, ((0, Fc.shape[0] - via.shape[0]), (0, Fc.shape[1] - via.shape[1])))
perto_via = _bd(via, iterations=6)
for _ in range(4):
    gz2, gx2 = np.gradient(Fc, FP_); forte = (np.hypot(gx2, gz2) > .58) & perto_via
    if not forte.any(): break
    Fc = np.where(_bd(forte, iterations=3), gaussian_filter(Fc, 2.5), Fc)
print('rampas fortes na beira das vias:', int(((np.hypot(*np.gradient(Fc, FP_)) > .58) & perto_via).sum()))
print('degraus no chão fino depois da rampa:', int((np.abs(np.diff(Fc, axis=0)) > .45).sum() + (np.abs(np.diff(Fc, axis=1)) > .45).sum()))
(Fc / FP_).astype(np.float32).tofile(os.path.join(DD, 'chao_vila.bin'))
M2 = json.load(open(os.path.join(DD, 'mapa.json'), encoding='utf-8')); M2['fina'] = {'origem': [FO_, FO_], 'passo': FP_, 'celulas': [FN_, FN_]}
json.dump(M2, open(os.path.join(DD, 'mapa.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('colisão: grossa %d x %d, fina %d x %d de %.1f m' % (NX, NZ, FN_, FN_, FP_))
