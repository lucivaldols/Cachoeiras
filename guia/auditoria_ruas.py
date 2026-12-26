"""Auditoria de todas as ruas da vila 3D, a pé e de carro, sem pular: confere cada ponto do calçamento a cada 50 cm.

Lê guia/v/auditoria_dados.npz (gravado pelo vila3d.py: as malhas que vão para o jogo, com o nome de cada objeto do Blender)
e os dados do jogo (mapa.json, carros.json, npcs.json). Grava guia/v/auditoria/relatorio.md, problemas.json e mapa.png.

Confere, em toda a área de cada rua:
  rua no ar  a rua fica mais de 50 cm acima do chão do lado
  rua enterrada  o chão do lado fica mais de 50 cm acima da rua (vala)
  rua torta de lado  a rua tomba mais de 6 % de um lado para o outro
  casa no ar  o piso da casa fica mais de 10 cm acima do chão sem base
  terra dentro da casa  o chão atravessa o piso
  buraco na pista  pedaço sem calçamento dentro da rua (ponta de triângulo)
  chão do jogo por cima  a grade antiga de 2 m aparece no meio da rua
  calçamento dobrado  camada de rua por cima de outra (calombo)
  sobreposta  duas ruas no mesmo chão (o calçamento briga e pisca)
  sem ligação  rua calçada que acaba a menos de 15 m de outra sem encostar
  mato    chão do Blender (Terreno) acima do calçamento
  objeto  muro, cerca, poste ou outra peça que bate (colisão) em cima da pista, entre 5 cm e 2 m acima dela
  altura  altura que o jogo usa para carro e pessoa (altura.bin) diferente do calçamento em mais de 15 cm, longe da beira
  degrau  salto de mais de 20 cm entre dois pontos vizinhos da pista (50 cm), longe da beira
  estreita  pista livre com menos de 2,4 m de largura (carro não passa)
  plantas/props/NPC no meio da pista; rota de carro fora da rua
  meio-fio  beira de rua calçada sem meio-fio a menos de 80 cm (ruas de terra não precisam)
Uso: py -I -X utf8 auditoria_ruas.py
"""
import os, re, json, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, binary_erosion, distance_transform_edt, label, map_coordinates
from skimage.morphology import skeletonize

D = os.path.dirname(os.path.abspath(__file__)); V = D + '/v'; G = os.path.abspath(D + '/../Jogo_Godot'); OUT = V + '/auditoria'
os.makedirs(OUT, exist_ok=True)
z = np.load(V + '/auditoria_dados.npz')
pos, flg, oid, ONOMES, A, M_RUA = z['pos'], z['flg'], z['oid'], [str(x) for x in z['onomes']], z['A'], z['M_RUA']
X0, Z0, X1, Z1, PS, S = z['grade']; S = int(S)
W_, H_ = int((X1 - X0) * S), int((Z1 - Z0) * S)
nome = np.array(ONOMES + [''])[np.where((oid >= 0) & (oid < len(ONOMES)), oid, len(ONOMES))]
base = np.array([re.sub(r'(\.\d+)+$', '', n) for n in nome])
e_curb = np.array([bool(re.search(r'meio-fio|meios-fios', n, re.I)) for n in base])
e_calc = np.array([('calcada' in n.lower()) and not c for n, c in zip(base, e_curb)])
import sys; sys.path.insert(0, D); import ruas_comum as RC
TIPO = z['tipo']
fn = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
hz = np.abs(fn[:, 1]) > 0.6
e_rua = RC.e_rua(base, TIPO, hz)       # todo calçamento e toda via: o fiscal passa em todas
ter = (flg & 4) > 0; bate = (flg & 2) > 0

def tri_pixels(t):
    """pixels (i, j) dentro do triângulo t (3x3, x y z) e a altura do plano em cada um"""
    px = (t[:, 0] - X0) * S; pz = (t[:, 2] - Z0) * S
    j0, j1 = int(max(np.floor(px.min()), 0)), int(min(np.ceil(px.max()), W_ - 1)); i0, i1 = int(max(np.floor(pz.min()), 0)), int(min(np.ceil(pz.max()), H_ - 1))
    if j1 < j0 or i1 < i0: return None
    jj, ii = np.meshgrid(np.arange(j0, j1 + 1) + .5, np.arange(i0, i1 + 1) + .5)
    d = (pz[1] - pz[2]) * (px[0] - px[2]) + (px[2] - px[1]) * (pz[0] - pz[2])
    if abs(d) < 1e-9: return None
    a = ((pz[1] - pz[2]) * (jj - px[2]) + (px[2] - px[1]) * (ii - pz[2])) / d
    b = ((pz[2] - pz[0]) * (jj - px[2]) + (px[0] - px[2]) * (ii - pz[2])) / d
    c = 1 - a - b; m = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
    if not m.any(): return None
    y = a * t[0, 1] + b * t[1, 1] + c * t[2, 1]
    return (ii[m] - .5).astype(int), (jj[m] - .5).astype(int), y[m]

# ---------- rasters: id da rua, altura do calçamento, calçada, meio-fio
ruas = sorted(set(base[e_rua]))
RID = np.zeros((H_, W_), np.int16); ZR = np.full((H_, W_), np.nan, np.float32)
for k, r in enumerate(ruas, 1):
    for t in pos[e_rua & hz & (base == r)]:
        q = tri_pixels(t)
        if q is None: continue
        i, j, y = q; RID[i, j] = k; ZR[i, j] = np.fmax(ZR[i, j], y)
# a capa fina (calçamento de 25 cm por cima de toda rua) é a superfície de verdade: conta como a rua que está embaixo dela
from scipy.ndimage import distance_transform_edt
_cm, _cz = RC.cobertura(pos[base == 'Calcamento fino (capa)'], X0, Z0, S, W_, H_)
if (RID > 0).any():
    _, _ri = distance_transform_edt(RID == 0, return_indices=True); RID = np.where(_cm & (RID == 0), RID[_ri[0], _ri[1]], RID)
ZR = np.where(_cm, _cz, ZR)
CALC = np.zeros((H_, W_), bool); CURB = np.zeros((H_, W_), bool)
for sel, M in ((e_calc & hz, CALC), (e_curb, CURB)):
    im = Image.new('L', (W_, H_)); dr = ImageDraw.Draw(im)
    for t in pos[sel]: dr.polygon([((p[0] - X0) * S, (p[2] - Z0) * S) for p in t], fill=255, outline=255)
    M |= np.array(im) > 0
# a praça (lajes de pedra) é lugar de gente, banco, canteiro e árvore: fica fora da pista
PRACA = binary_dilation(z['M_LAJE'], iterations=3)
RID[PRACA] = 0; ZR[PRACA] = np.nan
PISTA = RID > 0
print('ruas:', len(ruas), 'área de pista %.0f m2' % (PISTA.sum() / S / S))

# ---------- o que fica por cima da pista
alvo = ~(e_rua | e_curb | e_calc)
bb = pos[alvo]; bx0 = ((bb[..., 0].min(1) - X0) * S).astype(int); bx1 = ((bb[..., 0].max(1) - X0) * S).astype(int)
bz0 = ((bb[..., 2].min(1) - Z0) * S).astype(int); bz1 = ((bb[..., 2].max(1) - Z0) * S).astype(int)
cum = np.pad(PISTA.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
c0x, c1x, c0z, c1z = np.clip(bx0, 0, W_ - 1), np.clip(bx1, 0, W_ - 1), np.clip(bz0, 0, H_ - 1), np.clip(bz1, 0, H_ - 1)
tem = (cum[c1z + 1, c1x + 1] - cum[c0z, c1x + 1] - cum[c1z + 1, c0x] + cum[c0z, c0x]) > 0
cand = np.nonzero(alvo)[0][tem]
MATO = np.zeros((H_, W_), bool); OBJ = np.zeros((H_, W_), bool); OBJ_N = {}
for ti in cand:
    q = tri_pixels(pos[ti])
    if q is None: continue
    i, j, y = q; zr = ZR[i, j]; ok = np.isfinite(zr)
    acima = ok & (y > zr + 0.05) & (y < zr + 2.0)
    if not acima.any(): continue
    if ter[ti]: MATO[i[acima], j[acima]] = True
    elif bate[ti]:
        OBJ[i[acima], j[acima]] = True
        for a_, b_ in zip(i[acima][:1], j[acima][:1]): OBJ_N[(a_ // 8, b_ // 8)] = base[ti]
interior = binary_erosion(PISTA, iterations=2)          # longe da beira (o meio-fio sobe na beira de propósito)
MATO &= PISTA

# ---------- altura que o jogo usa x calçamento
gi, gj = np.nonzero(PISTA)
ag = map_coordinates(A, [(gi + .5) / S / PS, (gj + .5) / S / PS], order=1, mode='nearest')
ALT = np.zeros((H_, W_), bool); ALT[gi, gj] = np.abs(ag - ZR[gi, gj]) > 0.15
ALT &= interior      # na beira o meio-fio sobe de propósito
# degrau: vizinhos da pista (50 cm) no interior
DEG = np.zeros((H_, W_), bool)
for di, dj in ((0, 1), (1, 0)):
    a_ = ZR[:H_ - di, :W_ - dj]; b_ = ZR[di:, dj:]; m = interior[:H_ - di, :W_ - dj] & interior[di:, dj:] & (np.abs(a_ - b_) > 0.20)
    DEG[:H_ - di, :W_ - dj] |= m
# largura livre para carro
livre = PISTA & ~OBJ & ~MATO
dist = distance_transform_edt(livre) / S
esq = skeletonize(PISTA)
EST = esq & (dist * 2 < 2.4)

# ---------- objetos do jogo no meio da pista
def na_pista(x, z_):
    i = int((z_ - Z0) * S); j = int((x - X0) * S)
    return 0 <= i < H_ and 0 <= j < W_ and interior[i, j]
mapa = json.load(open(G + '/data/mapa.json', encoding='utf-8'))
coisas = []
for m, lst in mapa.get('plantas', {}).items():
    for p in lst:
        if na_pista(p[0], p[2]): coisas.append(('planta', m, p[0], p[2]))
for p in mapa.get('props', []):
    if na_pista(p['x'], p['z']) and p.get('c') != 'ponte': coisas.append(('prop', p['m'], p['x'], p['z']))
for p in mapa.get('lixo', []):
    pass   # lixo na rua é de propósito (missão de catar)
for k, n in json.load(open(G + '/data/npcs.json', encoding='utf-8')).items():
    if na_pista(n['x'], n['z']): coisas.append(('npc', k, n['x'], n['z']))
car = json.load(open(G + '/data/carros.json', encoding='utf-8'))
PISTA_L = binary_dilation(PISTA, iterations=2)
rota_fora = []
for v in car.get('voltas', []):
    pts = np.array(v['pontos'], float); i = ((pts[:, 1] - Z0) * S).astype(int); j = ((pts[:, 0] - X0) * S).astype(int)
    ok = (i >= 0) & (i < H_) & (j >= 0) & (j < W_); fora = np.ones(len(pts), bool); fora[ok] = ~PISTA_L[i[ok], j[ok]]
    rota_fora.append((v.get('modelo'), len(pts), int(fora.sum()), pts[fora][:3].round(1).tolist()))

# ---------- meio-fio: beira de rua calçada (não de terra) sem meio-fio perto
calcada_rua = np.isin(RID, [k for k, r in enumerate(ruas, 1) if RC.e_calcada_pedra(np.array([r]), np.array([15]))[0]])   # estrada de fora e rua de terra não têm meio-fio
beira = calcada_rua & ~binary_erosion(PISTA, iterations=1)
viz = binary_dilation(PISTA, iterations=2) & ~PISTA        # o que está do lado de fora da beira
outra_pista = binary_dilation(PISTA & ~calcada_rua, iterations=3)
perto_curb = binary_dilation(CURB, iterations=int(0.8 * S))
SEMCURB = beira & ~perto_curb & ~outra_pista & binary_dilation(viz & ~CALC & ~PISTA, iterations=1)

# ---------- ruas que ocupam o mesmo chão (calçamento brigando) e pontas soltas (rua calçada que acaba perto de outra sem ligar)
masks = {k: np.zeros((H_, W_), bool) for k in range(1, len(ruas) + 1)}
for k, r in enumerate(ruas, 1):
    im = Image.new('L', (W_, H_)); dr = ImageDraw.Draw(im)
    for t in pos[e_rua & (base == r)]: dr.polygon([((p[0] - X0) * S, (p[2] - Z0) * S) for p in t], fill=255)
    masks[k] = binary_erosion(np.array(im) > 0, iterations=1) & ~PRACA     # sem a borda: encostar não é sobrepor
SOBRE = np.zeros((H_, W_), bool); pares_sobre = []
for (a_, b_), npx in RC.sobrepostas(masks).items():
    m = masks[a_] & masks[b_]; SOBRE |= m; ii, jj = np.nonzero(m)
    pares_sobre.append(dict(tipo='sobreposta', rua=ruas[a_ - 1] + ' x ' + ruas[b_ - 1], x=round(float(X0 + jj.mean() / S), 1), z=round(float(Z0 + ii.mean() / S), 1), m2=round(npx / S / S, 1)))
# calçamento dobrado: camada de rua por cima de outra camada de rua no mesmo lugar
_idx = np.nonzero(e_rua)[0]; _ac, _ = RC.camada_de_cima(pos[_idx], X0, Z0, S, W_, H_)
_cd = pos[_idx[_ac > 0.04]].mean(1); DUPLA = np.zeros((H_, W_), bool)
if len(_cd): DUPLA[np.clip(((_cd[:, 2] - Z0) * S).astype(int), 0, H_ - 1), np.clip(((_cd[:, 0] - X0) * S).astype(int), 0, W_ - 1)] = True
# chão antigo do jogo (grade de 2 m) furando a rua 3D: os "calombos" de pedra graúda
_ma = json.load(open(G + '/data/mapa.json', encoding='utf-8')); _nx, _nz = int(_ma['celulas'][0]), int(_ma['celulas'][1])
HJ = np.fromfile(G + '/data/terreno.bin', '<f4').reshape(_nz, _nx, 4)[..., 0]
_, _zmin = RC.camada_de_cima(pos[e_rua], X0, Z0, S, W_, H_)
_ii, _jj = np.nonzero(np.isfinite(_zmin))
_hj = map_coordinates(HJ, [(_ii + .5) / S / PS, (_jj + .5) / S / PS], order=1, mode='nearest')
FURA = np.zeros((H_, W_), bool); FURA[_ii, _jj] = _hj > _zmin[_ii, _jj] - 0.02
# buraco na pista: pedaço de dentro da rua que nenhum triângulo de calçamento (nem a capa fina) cobre
from scipy.ndimage import binary_fill_holes
_cov, _ = RC.cobertura(pos[e_rua | (base == 'Calcamento fino (capa)')], X0, Z0, S, W_, H_)
BURACO = binary_fill_holes(_cov) & ~_cov & ~PRACA
_lb, _n = label(BURACO); _ar = np.bincount(_lb.ravel())
BURACO &= (_ar[_lb] <= 3.0 * S * S) & (_lb > 0)                      # só buraco pequeno; área grande cercada de rua é quarteirão
# ---------- rua contra o chão do jogo (23/12/2026: o fiscal não via rua no ar, rua enterrada, rua torta nem casa desnivelada)
_capa = base == 'Calcamento fino (capa)'
_cc, _zc = RC.cobertura(pos[_capa], X0, Z0, S, W_, H_)
ZSUP = np.where(_cc, _zc, _zmin); PIS = np.isfinite(ZSUP)
_ter = (z['flg'] & 4) > 0; _ct, _zt = RC.cobertura(pos[_ter], X0, Z0, S, W_, H_)
_gi, _gj = np.mgrid[0:H_, 0:W_]
HJg = map_coordinates(HJ, [(_gi + .5) / S / PS, (_gj + .5) / S / PS], order=1, mode='nearest').astype(np.float32); del _gi, _gj
CHAO = np.where(_ct, np.maximum(HJg, _zt), HJg)                      # chão visível: o mais alto entre o do jogo e o Terreno do 3D
_dF, _iF = distance_transform_edt(~PIS, return_indices=True); _dF /= S
ZBEIRA = ZSUP[_iF[0], _iF[1]]
ANEL = (_dF > 0.5) & (_dF <= 1.0) & ~binary_dilation(z['M_CASA'], iterations=2) & ~PRACA
NOAR = ANEL & (CHAO - ZBEIRA < -0.5)                                 # rua mais de 50 cm acima do chão do lado
ENTERRADA = ANEL & (CHAO - ZBEIRA > 0.5)                             # chão mais de 50 cm acima da rua do lado (vala)
_Din = distance_transform_edt(PIS) / S; _gzD, _gxD = np.gradient(_Din); _gzZ, _gxZ = np.gradient(np.where(PIS, ZSUP, ZBEIRA))
_nr = np.hypot(_gxD, _gzD); _cross = np.abs(_gxZ * _gxD + _gzZ * _gzD) / np.maximum(_nr, 1e-6) * S
TORTA = PIS & (_Din > 0.4) & (_Din < 2.0) & (_nr > 0.3) & (_cross > 0.06) & ~PRACA      # rua inclinada de lado a lado > 6 %
# casas: piso contra o chão em volta, base nivelada, terra dentro
_ec = np.array([bool(re.match(r'(casa|sobrado|casinha|loja|pousada|predio|restaurante|memorial|casarao|igreja|capela|escola|mercado|bar|venda|posto|garagem|galpao)\b', n, re.I)) for n in base]) & ~_ter
_hc, _zh = RC.cobertura(pos[_ec], X0, Z0, S, W_, H_)
_bcp = pos[base == 'Base nivelada (construcao)'].reshape(-1, 3); _bc = np.zeros((H_, W_), bool)
if len(_bcp): _bc[np.clip(((_bcp[:, 2] - Z0) * S).astype(int), 0, H_ - 1), np.clip(((_bcp[:, 0] - X0) * S).astype(int), 0, W_ - 1)] = True
_bcd = binary_dilation(_bc, iterations=3)
_lh, _nh = label(binary_fill_holes(_hc)); casas_prob = []
for k in range(1, _nh + 1):
    m = _lh == k
    if m.sum() < 4 * S * S or not np.isfinite(_zh[m]).any(): continue
    piso = float(np.percentile(_zh[m & np.isfinite(_zh)], 10)); anel = binary_dilation(m, iterations=2) & ~m
    g = np.where(PIS, ZSUP, CHAO)[anel]; ii, jj = np.nonzero(m); x = round(float(X0 + jj.mean() / S), 1); z_ = round(float(Z0 + ii.mean() / S), 1)
    if piso - g.min() > 0.10 and not _bcd[anel].any(): casas_prob.append(dict(tipo='casa no ar', rua='?', x=x, z=z_, m2=round(piso - float(g.min()), 2)))
    dentro = m & (CHAO > piso + 0.05)
    if dentro.sum() > 2 * S * S: casas_prob.append(dict(tipo='terra dentro da casa', rua='?', x=x, z=z_, m2=round(dentro.sum() / S / S, 1)))
PAVE = np.zeros((H_, W_), bool)
im = Image.new('L', (W_, H_)); dr = ImageDraw.Draw(im)
for t in pos[e_rua & (TIPO == 15)]: dr.polygon([((p[0] - X0) * S, (p[2] - Z0) * S) for p in t], fill=255)
PAVE = np.array(im) > 0
soltas = [dict(tipo='sem ligação', rua=ruas[de - 1] + ' -> ' + ruas[para - 1], x=round(xa, 1), z=round(za, 1), m2=round(float(np.hypot(xb - xa, zb - za)), 1))
          for xa, za, xb, zb, w, de, para in RC.pontas_soltas(RID, PAVE, z['M_CASA'], S, X0, Z0)]

# ---------- relatório por rua e lista de lugares
def grupos(M, nomeprob, minimo=1):
    lab, n = label(binary_dilation(M, iterations=2) & binary_dilation(PISTA, iterations=3))
    out = []
    for k in range(1, n + 1):
        ii, jj = np.nonzero((lab == k) & M)
        if len(ii) < minimo: continue
        x = float(X0 + (jj.mean() + .5) / S); z_ = float(Z0 + (ii.mean() + .5) / S)
        r = RID[ii, jj]; r = r[r > 0]; rua = ruas[np.bincount(r).argmax() - 1] if len(r) else '?'
        out.append(dict(tipo=nomeprob, rua=rua, x=round(x, 1), z=round(z_, 1), m2=round(len(ii) / S / S, 1)))
    return out
probs = (grupos(MATO, 'mato', 4) + grupos(OBJ, 'objeto', 2) + grupos(ALT, 'altura', 8) + grupos(DEG, 'degrau', 2) + grupos(EST, 'estreita', 3)
         + grupos(SEMCURB, 'sem meio-fio', 6) + grupos(DUPLA, 'calçamento dobrado', 1) + grupos(FURA, 'chão do jogo por cima', 2) + grupos(BURACO, 'buraco na pista', 1) + grupos(NOAR, 'rua no ar', 4) + grupos(ENTERRADA, 'rua enterrada', 4) + grupos(TORTA, 'rua torta de lado', 8) + casas_prob + pares_sobre + soltas)
for c in coisas: probs.append(dict(tipo='na pista: ' + c[0], rua=ruas[RID[int((c[3] - Z0) * S), int((c[2] - X0) * S)] - 1], x=round(c[2], 1), z=round(c[3], 1), m2=0, o=c[1]))
for p in probs:
    if p['tipo'] == 'objeto':
        k = min(OBJ_N, key=lambda q: (q[0] * 8 / S + Z0 - p['z']) ** 2 + (q[1] * 8 / S + X0 - p['x']) ** 2, default=None)
        if k is not None: p['o'] = OBJ_N[k]
json.dump(dict(problemas=probs, rotas=rota_fora), open(OUT + '/problemas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

linhas = ['# Auditoria das ruas (vila 3D no jogo)', '', 'Cada ponto da pista conferido a cada 50 cm, a pé e de carro. Área de pista: %.0f m² em %d ruas.' % (PISTA.sum() / S / S, len(ruas)), '',
          '| Rua | Pista (m) | Mato por cima (m²) | Objeto na pista (m²) | Altura errada (m²) | Degraus | Trechos estreitos (m) | Beira sem meio-fio (m) |', '|---|---|---|---|---|---|---|---|']
for k, r in enumerate(ruas, 1):
    m = RID == k
    linhas.append('| %s | %.0f | %.1f | %.1f | %.1f | %d | %.1f | %s |' % (r, (esq & m).sum() / S, (MATO & m).sum() / S / S, (OBJ & m).sum() / S / S, (ALT & m).sum() / S / S,
                  label(DEG & m)[1], (EST & m).sum() / S, '-' if not RC.e_calcada_pedra(np.array([r]), np.array([15]))[0] else '%.0f' % ((SEMCURB & m).sum() / S)))
linhas += ['', '## Rotas dos carros', ''] + ['- %s: %d de %d pontos fora da rua %s' % (a, f, n, ex if f else '') for a, n, f, ex in rota_fora]
linhas += ['', '## Lugares com problema (%d)' % len(probs), '', '| Tipo | Rua | x | z | Tamanho | O quê |', '|---|---|---|---|---|---|']
linhas += ['| %s | %s | %.1f | %.1f | %s | %s |' % (p['tipo'], p['rua'], p['x'], p['z'], p['m2'] or '', p.get('o', '')) for p in sorted(probs, key=lambda p: (p['tipo'], p['rua']))]
open(OUT + '/relatorio.md', 'w', encoding='utf-8').write('\n'.join(linhas) + '\n')

# ---------- mapa: pista cinza, problemas em cores
img = np.full((H_, W_, 3), 235, np.uint8); img[CALC] = (200, 200, 190); img[PISTA] = (150, 150, 150); img[CURB] = (255, 255, 255)
for M, cor in ((SEMCURB, (255, 140, 0)), (ALT, (0, 120, 255)), (EST, (160, 0, 200)), (DEG, (255, 0, 255)), (OBJ, (200, 0, 0)), (MATO, (0, 150, 0))):
    img[binary_dilation(M, iterations=2)] = cor
img[binary_dilation(SOBRE, iterations=2)] = (90, 40, 0)
for q in soltas:
    i_, j_ = int((q['z'] - Z0) * S), int((q['x'] - X0) * S); img[max(i_ - 8, 0):i_ + 8, max(j_ - 8, 0):j_ + 8] = (0, 0, 0)   # ponta solta: quadrado preto
ys, xs = np.nonzero(PISTA); r0, r1, c0, c1 = max(ys.min() - 40, 0), ys.max() + 40, max(xs.min() - 40, 0), xs.max() + 40
Image.fromarray(img[r0:r1, c0:c1]).save(OUT + '/mapa.png')
from collections import Counter
print('problemas:', dict(Counter(p['tipo'] for p in probs)))
print('rotas de carro com pontos fora da rua:', [(a, f) for a, n, f, ex in rota_fora if f])
print('relatório em', OUT + '/relatorio.md')
