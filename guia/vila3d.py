"""Troca a vila do jogo pela Vila de Itaitu 3D (Blender). Rodar DEPOIS do itaitu.py e do dados.py.
Entrada: guia/v/vila3d_blender.npz (gerado pelo vila3d_blender.py dentro do Blender).
Lê os dados do jogo guardados em guia/v/original/ (cópia feita na primeira vez), então pode rodar quantas vezes quiser.
Muda: malhas.bin (casas e colisão), terreno.bin, colisao.bin, pintura.png, piso.png, mapa.json (plantas, alturas,
pontos), historia.json (só as alturas e posições dos lugares), npcs.json, carros.json, espalhados.json, chefes.json.
Missões, falas e história não mudam."""
import sys, os, json, math, shutil, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/geo']; _cwd = os.getcwd(); os.chdir(D + '/geo')
import geo
import re
import ruas_comum as RC
os.chdir(_cwd)
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, distance_transform_edt, binary_dilation, binary_fill_holes, label, gaussian_filter

G = os.path.abspath(D + '/../Jogo_Godot'); V = D + '/v'; ORIG = V + '/original'
ARQ = ['data/malhas.bin', 'data/terreno.bin', 'data/colisao.bin', 'data/mapa.json', 'data/historia.json', 'data/npcs.json',
       'data/carros.json', 'data/espalhados.json', 'data/chefes.json', 'textures/pintura.png', 'textures/piso.png']
if not os.path.exists(ORIG + '/data/mapa.json'):
    for a in ARQ:
        os.makedirs(os.path.dirname(ORIG + '/' + a), exist_ok=True); shutil.copy2(G + '/' + a, ORIG + '/' + a)
    print('cópia dos dados originais em', ORIG)
lj = lambda a: json.load(open(ORIG + '/' + a, encoding='utf-8'))
def gj(a, o): json.dump(o, open(G + '/' + a, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

mapa = lj('data/mapa.json'); X0, Z0 = mapa['origem']; NX, NZ = mapa['celulas']; PS = mapa['passo']; X1, Z1 = X0 + (NX - 1) * PS, Z0 + (NZ - 1) * PS
T0 = np.fromfile(ORIG + '/data/terreno.bin', '<f4').reshape(NZ, NX, 4); H0 = T0[..., 0].copy()
d = np.load(V + '/vila3d_blender.npz')
P, N, UVb, CA, MI, F, O = d['P'], d['N'], d['UV'], d['CA'], d['M'], d['F'], d['O']; NOMES = [str(x) for x in d['nomes']]
# FIEL (23/12/2026, Lucivaldo: "no Blender está certinho e no jogo dá diferença"): a vila entra igual ao .blend.
# Sem capa, sem meio-fio novo, sem base de casa, sem rampa e sem tirar rua. O chão do Blender também colide,
# e o chão do jogo fica escondido 30 cm abaixo dele. Para voltar às correções antigas: VILA3D_FIEL=0.
FIEL = os.environ.get('VILA3D_FIEL', '1') != '0'
ATM = json.load(open(V + '/vila3d_atlas.json', encoding='utf-8'))['materiais']       # cor de cada material, assada no Blender (vila3d_texturas.py)
TER = (F & 4) > 0                                                                      # chão do Blender (Terreno), entra só perto da vila
LAT0, LON0 = -11.3402767, -40.4866768; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574.

# ---------- Blender -> jogo (x leste, z sul). Fora da vila o jogo encurta o caminho: cada objeto anda inteiro, sem amassar.
def b2m(bx, by): return geo.m2(LON0 + np.asarray(bx) / KX, LAT0 + np.asarray(by) / KY)
def j2b(gx, gz):
    x, z = geo.desdobra(gx, gz); lon = geo.LO + x / geo.MX; lat = geo.LA - z / geo.MZ
    return (lon - LON0) * KX, (lat - LAT0) * KY
mx, mz = b2m(P[:, 0], P[:, 1])
nobj = O.max() + 1; cx = np.bincount(O, mx[::3], nobj) / np.maximum(np.bincount(O, None, nobj), 1); cz = np.bincount(O, mz[::3], nobj) / np.maximum(np.bincount(O, None, nobj), 1)
dx, dz = geo.dobra(cx, cz); sx, sz = (dx - cx)[O], (dz - cz)[O]
gx = mx + np.repeat(sx, 3); gz = mz + np.repeat(sz, 3)
_via_o = np.array([bool(RC.VIA.match(re.sub(r'(\.\d+)+$', '', n).lower())) or 'meio-fio' in n.lower() or 'calcada' in n.lower() for n in [str(x) for x in d['onomes']]])
tv = np.repeat(TER | (((F & 1) > 0) & _via_o[O]), 3); gx[tv], gz[tv] = geo.dobra(mx[tv], mz[tv])   # chão e ruas seguem a dobra ponto a ponto (rua comprida não sai do chão)
cgx, cgz = gx.reshape(-1, 3).mean(1), gz.reshape(-1, 3).mean(1)
dentro = (cgx > X0 + 4) & (cgx < X1 - 4) & (cgz > Z0 + 4) & (cgz < Z1 - 4)
print('triângulos fora do mapa do jogo (tirados):', int((~dentro).sum()))

# ---------- relevo do Blender na grade do jogo
XS = np.linspace(X0, X1, NX); ZS = np.linspace(Z0, Z1, NZ); GX, GZ = np.meshgrid(XS, ZS)
BX, BY = j2b(GX, GZ); hx, hy, HB = d['hx'], d['hy'], d['H']
HBg = map_coordinates(HB, [(BY - hy[0]) / (hy[1] - hy[0]), (BX - hx[0]) / (hx[1] - hx[0])], order=1, mode='nearest')
cobre = (BX > hx[0]) & (BX < hx[-1]) & (BY > hy[0]) & (BY < hy[-1])

# máscaras em 0,5 m (mesma grade da pintura)
S = 2; W_, H_ = int((X1 - X0) * S), int((Z1 - Z0) * S)
def px(x, z): return (np.asarray(x) - X0) * S, (np.asarray(z) - Z0) * S
def raster(tris):
    im = Image.new('L', (W_, H_)); dr = ImageDraw.Draw(im)
    for t in tris: dr.polygon([tuple(p) for p in t], fill=255, outline=255)
    return np.array(im) > 0
TX, TZ = px(gx, gz); TT = np.stack([TX, TZ], -1).reshape(-1, 3, 2)
chao = ((F & 1) > 0) & dentro
# chão do Blender de cada triângulo (para saber o que é parede baixa e o que é fio ou telhado)
by_ = P[:, 2].reshape(-1, 3)
hb_t = map_coordinates(HB, [(P[:, 1].reshape(-1, 3).mean(1) - hy[0]), (P[:, 0].reshape(-1, 3).mean(1) - hx[0])], order=1, mode='nearest')
baixo = (by_.min(1) - hb_t < 3.0) & ~chao & ~TER & dentro
M_RUA = raster(TT[chao]); M_PAREDE = raster(TT[baixo])
cheio = binary_fill_holes(M_PAREDE); buraco, nb = label(cheio & ~M_PAREDE)
area = np.bincount(buraco.ravel()); dentro_casa = np.isin(buraco, np.nonzero(area < 300 * S * S)[0]) & (buraco > 0)
M_CASA = M_PAREDE | dentro_casa                                  # parede + cômodos fechados
M_VILA = M_CASA | M_RUA
print('área de casas %.0f m2, ruas %.0f m2' % (M_CASA.sum() / S / S, M_RUA.sum() / S / S))

# zona trocada: até 45 m da vila é o relevo do Blender; de 45 a 130 m mistura com o relevo antigo. Rio e serra ficam.
dist_vila = distance_transform_edt(~M_VILA) / S
dvt = map_coordinates(dist_vila, [TZ.reshape(-1, 3).mean(1), TX.reshape(-1, 3).mean(1)], order=1, mode='nearest')
dentro &= ~TER | (dvt < 47)                                                            # chão do Blender até 47 m da vila
dv = map_coordinates(dist_vila, [(GZ - Z0) * S, (GX - X0) * S], order=1, mode='nearest')
agua = T0[..., 3] > -900
longe_agua = distance_transform_edt(~agua) * PS
# 23/12/2026 (Lucivaldo: "ajuste todo o mapa pelo 3D e não o 3D pelo do jogo"): o chão do jogo segue o relevo do 3D em TODA a
# área que o 3D cobre; só a beira dessa área (40 m) e o rio misturam com o relevo antigo. Antes a mistura começava a 45 m da vila
# e as ruas de fora ficavam no ar ou enterradas.
dentro_3d = distance_transform_edt(cobre) * PS
w = np.clip((dentro_3d - 5) / 40, 0, 1) * np.clip((longe_agua - 8) / 25, 0, 1)
w = w * w * (3 - 2 * w)
anel = (dv > 60) & (dv < 140) & cobre & ~agua
DY = float(np.median((H0 - HBg)[anel])); print('desnível Blender -> jogo DY = %.2f m (desvio no anel %.2f m)' % (DY, float(np.std((H0 - HBg - DY)[anel]))))
H = H0 * (1 - w) + (HBg + DY) * w
# rua e casa: o chão fica 8 cm abaixo do piso de verdade (que vem pronto do Blender), sem piscar
mr = map_coordinates((M_RUA | M_CASA).astype(float), [(GZ - Z0) * S, (GX - X0) * S], order=1)
Hcheio = H.copy()
H = H - 0.08 * np.clip(mr * 2, 0, 1) - 0.25 * (1 - np.clip((dv - 44) / 8, 0, 1))   # o chão do Blender cobre; o do jogo fica um pouco abaixo
DH = H - H0
gzr, gxr = np.gradient(H, PS); nl = np.sqrt(1 + gxr ** 2 + gzr ** 2)
T = T0.copy(); T[..., 0] = H; T[..., 1] = -gxr / nl; T[..., 2] = -gzr / nl
T.astype('<f4').tofile(G + '/data/terreno.bin'); (H / PS).astype('<f4').tofile(G + '/data/colisao.bin')
alt = lambda x, z: float(map_coordinates(H, [[(z - Z0) / PS], [(x - X0) / PS]], order=1, mode='nearest')[0])
dalt = lambda x, z: float(map_coordinates(DH, [[(z - Z0) / PS], [(x - X0) / PS]], order=1, mode='nearest')[0])

# ---------- malhas das casas: vértice no jeito do jogo (Godot gira ao contrário do Blender)
gy = P[:, 2] + DY
pos = np.stack([gx, gy, gz], -1).reshape(-1, 3, 3)[dentro][:, ::-1]
nor = np.stack([N[:, 0], N[:, 2], -N[:, 1]], -1).reshape(-1, 3, 3)[dentro][:, ::-1]
mid = MI[dentro]; flg = F[dentro]
q_ = np.array([ATM.get(n, {}).get('q', 0) for n in NOMES])[mid]
uso = np.array(['Uso do solo' in n for n in NOMES])[mid]
img = np.array([ATM.get(n, {}).get('imagem', False) for n in NOMES])[mid]
ca = CA.reshape(-1, 3, 3)[dentro][:, ::-1]; ub = UVb.reshape(-1, 3, 2)[dentro][:, ::-1]
e1, e2 = pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]; fn = np.cross(e2, e1); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-9
hz = np.abs(fn[:, 1]) > 0.7
tg = np.stack([-fn[:, 2], np.zeros(len(fn)), fn[:, 0]], -1); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
chao_v = map_coordinates(H, [(pos[..., 2] - Z0) / PS, (pos[..., 0] - X0) / PS], order=1, mode='nearest')
u = np.where(hz[:, None], pos[..., 0], np.einsum('tvk,tk->tv', pos, tg))
v = np.where(hz[:, None], pos[..., 2], pos[..., 1] - chao_v)
uv = np.stack([u, v], -1)
uv = np.where(img[:, None, None], ub * 2, uv)                 # mural e azulejo com imagem: o UV do Blender
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - .055)
# tipo 12: quadro do atlas (R + 256 G); tipo 13: chão do MapBiomas com a cor do vértice
rgb = np.where(uso[:, None, None], srgb(ca) * 255, np.stack([q_ & 255, q_ >> 8, np.zeros_like(q_)], -1)[:, None, :].astype(float))
alfa = np.where(uso, 13 * 16 + 8, 12 * 16 + 8).astype(float)
# praça e rua com o desenho das fotos de 18 e 19/12/2026: praça em lajes de pedra cinza-azulada (tipo 14), alinhadas ao comprimento
# da praça; rua em paralelepípedo (tipo 15) com as fiadas atravessando cada rua. Cor no vértice.
oid = O[dentro]
def alinha(sel, por_objeto, cor_rgb, tipo, atravessa):
    global uv
    obs = np.unique(oid[sel]) if por_objeto else [None]
    for ob in obs:
        m = sel & (oid == ob) & hz if ob is not None else sel & hz
        if m.sum() < 2: continue
        pl = pos[m].reshape(-1, 3); xz = pl[:, [0, 2]] - pl[:, [0, 2]].mean(0)
        ev = np.linalg.eigh(xz.T @ xz)[1][:, -1]; ang = math.atan2(ev[1], ev[0]) + (math.pi / 2 if atravessa else 0)
        ca_, sa_ = math.cos(ang), math.sin(ang); xx, zz = pos[m][..., 0], pos[m][..., 2]
        ul = uv[m].copy(); ul[..., 0] = xx * ca_ + zz * sa_; ul[..., 1] = -xx * sa_ + zz * ca_; uv[m] = ul
    rgb[sel] = cor_rgb; alfa[sel] = tipo * 16 + 8
    return obs
laje = np.array([n == 'Lajes da praca' for n in NOMES])[mid]
rua_p = np.array([n in ('Rua de paralelepipedo', 'Paralelepipedo') for n in NOMES])[mid]
if True:
    alinha(laje, False, (150, 152, 156), 14, False)
    nr = len(alinha(rua_p, True, (152, 150, 146), 15, True))
    print('ruas em paralelepípedo: %d triângulos em %d ruas' % (int(rua_p.sum()), nr))
    print('praça: lajes de pedra em %d triângulos' % int(laje.sum()))
rgba = np.concatenate([np.clip(rgb, 0, 255), np.broadcast_to(alfa[:, None, None], (len(alfa), 3, 1))], -1).astype(np.uint8)
Image.fromarray(np.load(V + '/vila3d_atlas.npy')).save(G + '/textures/vila3d_atlas.png')
# a rua (Rua da Matriz) passa por baixo da praça no .blend e os dois pisos brigam: onde há laje da praça, a rua sai
_im = Image.new('L', (W_, H_)); _dr = ImageDraw.Draw(_im)
for t in pos[laje & hz]: _dr.polygon([((q[0] - X0) * S, (q[2] - Z0) * S) for q in t], fill=255)
M_LAJE = binary_dilation(np.array(_im) > 0, iterations=1)
_c = pos.mean(1); _ci = np.clip(((_c[:, 2] - Z0) * S).astype(int), 0, H_ - 1); _cj = np.clip(((_c[:, 0] - X0) * S).astype(int), 0, W_ - 1)
na_praca = M_LAJE[_ci, _cj]
# a rua do .blend cobre a praça inteira: dentro do contorno da praça ela vira laje de pedra, no mesmo alinhamento da praça
rp = rua_p & na_praca & hz
if rp.any():
    pl = pos[laje & hz].reshape(-1, 3); xz = pl[:, [0, 2]] - pl[:, [0, 2]].mean(0)
    ev = np.linalg.eigh(xz.T @ xz)[1][:, -1]; ang = math.atan2(ev[1], ev[0]); ca_, sa_ = math.cos(ang), math.sin(ang)
    xx, zz = pos[rp][..., 0], pos[rp][..., 2]; ul = uv[rp].copy(); ul[..., 0] = xx * ca_ + zz * sa_; ul[..., 1] = -xx * sa_ + zz * ca_; uv[rp] = ul
    rgba[rp, :, :3] = (150, 152, 156); rgba[rp, :, 3] = 14 * 16 + 8
fica = ~(((flg & 4) > 0) & na_praca)     # o chão do Blender que fura a praça sai
pos, nor, uv, rgba, flg, oid = pos[fica], nor[fica], uv[fica], rgba[fica], flg[fica], oid[fica]
print('praça: %d triângulos da rua viraram laje, %d do chão saíram (praça %.0f m2)' % (int(rp.sum()), int((~fica).sum()), M_LAJE.sum() / S / S))
# ---------- chão do Blender (Terreno) por cima da rua (fotos do Lucivaldo, 22/12/2026: "mato no lugar da rua").
# O triângulo do chão que cruza a rua é dividido em 16 e a parte que fica sobre o calçamento desce 8 cm abaixo dele.
from scipy.interpolate import LinearNDInterpolator
_qr = np.unique(np.round(pos[(flg & 1) > 0].reshape(-1, 3), 2), axis=0); FR = LinearNDInterpolator(_qr[:, [0, 2]], _qr[:, 1])
M_R2 = binary_dilation(M_RUA, iterations=1)
def em_rua(x, z): return M_R2[np.clip(((z - Z0) * S).astype(int), 0, H_ - 1), np.clip(((x - X0) * S).astype(int), 0, W_ - 1)]
_bar = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3] * 3, [2 / 3, 1 / 6, 1 / 6], [1 / 6, 2 / 3, 1 / 6], [1 / 6, 1 / 6, 2 / 3]])
def sobre_rua(sel):
    smp = np.einsum('kb,nbc->nkc', _bar, pos[sel]); on = em_rua(smp[..., 0], smp[..., 2]); ys = np.full(on.shape, np.nan)
    ys[on] = FR(smp[..., 0][on], smp[..., 2][on]); r = np.zeros(len(pos), bool); r[np.nonzero(sel)[0]] = np.any(smp[..., 1] > ys - 0.05, 1); return r
def divide(m):
    global pos, nor, uv, rgba, flg, oid
    out = []
    for arr in (pos, nor, uv, rgba.astype(np.float32)):
        a_, b_, c_ = arr[m][:, 0], arr[m][:, 1], arr[m][:, 2]; ab, bc, ca = (a_ + b_) / 2, (b_ + c_) / 2, (c_ + a_) / 2
        out.append(np.concatenate([np.stack(t, 1) for t in ((a_, ab, ca), (ab, b_, bc), (ca, bc, c_), (ab, bc, ca))]))
    k = ~m; pos = np.concatenate([pos[k], out[0]]); nor = np.concatenate([nor[k], out[1]]); uv = np.concatenate([uv[k], out[2]])
    rgba = np.concatenate([rgba[k], np.round(out[3]).astype(np.uint8)]); flg = np.concatenate([flg[k], np.repeat(flg[m][None], 4, 0).reshape(-1)]); oid = np.concatenate([oid[k], np.repeat(oid[m][None], 4, 0).reshape(-1)])
alto = sobre_rua((flg & 4) > 0); n_alto = int(alto.sum())
divide(alto); alto = sobre_rua((flg & 4) > 0); divide(alto)
ter_ = (flg & 4) > 0; vv = pos[ter_]; on = em_rua(vv[..., 0], vv[..., 2]); yr = np.full(on.shape, np.nan); yr[on] = FR(vv[..., 0][on], vv[..., 2][on]) - 0.08
baixa = np.isfinite(yr) & (vv[..., 1] > yr); vv[..., 1] = np.where(baixa, yr, vv[..., 1]); pos[ter_] = vv
mud = np.zeros(len(pos), bool); mud[np.nonzero(ter_)[0]] = baixa.any(1)
fn_ = np.cross(pos[mud, 1] - pos[mud, 0], pos[mud, 2] - pos[mud, 0]); fn_ /= np.maximum(np.linalg.norm(fn_, axis=1, keepdims=True), 1e-9)
fn_ *= np.sign(np.sum(fn_ * nor[mud].mean(1), 1, keepdims=True) + 1e-9); nor[mud] = fn_[:, None, :]
print('chão por cima da rua: %d triângulos divididos, %d vértices descidos, sobrou por cima: %d' % (n_alto, int(baixa.sum()), int(sobre_rua((flg & 4) > 0).sum())))
# ---------- ruas sobrepostas e pontas soltas (fotos do Lucivaldo, 22/12/2026: "erro de calçamento na rua que liga a BR" e
# "falta de ligação"). Onde duas ruas ocupam o mesmo chão, a de baixo sai (as duas brigavam e o calçamento piscava escuro);
# onde uma rua calçada acaba a menos de 15 m de outra, sem encostar, entra um trecho de calçamento ligando as duas.
import re
import ruas_comum as RC
from scipy.ndimage import binary_erosion
ONOMES = [str(x) for x in d['onomes']]
def nomes_de(o): return np.array([re.sub(r'(\.\d+)+$', '', n) for n in ONOMES] + [''])[np.where((o >= 0) & (o < len(ONOMES)), o, len(ONOMES))]
def horiz(p): f = np.cross(p[:, 2] - p[:, 0], p[:, 1] - p[:, 0]); return np.abs(f[:, 1]) > 0.7 * np.maximum(np.linalg.norm(f, axis=1), 1e-9)
def ruas_agora(): return RC.e_rua(nomes_de(oid), rgba[:, 0, 3] // 16, horiz(pos))
def rast_t(tris, justo=False):
    im = Image.new('L', (W_, H_)); dr = ImageDraw.Draw(im)
    for t in tris: dr.polygon([((q[0] - X0) * S, (q[2] - Z0) * S) for q in t], fill=255, outline=None if justo else 255)
    m = np.array(im) > 0
    return binary_erosion(m, iterations=1) if justo else m       # justo: só onde a rua cobre de verdade
def em(M, x, z): return M[np.clip(((np.asarray(z) - Z0) * S).astype(int), 0, H_ - 1), np.clip(((np.asarray(x) - X0) * S).astype(int), 0, W_ - 1)]
SC = 4                                                              # capa fina: 25 cm
WC, HC = int((X1 - X0) * SC), int((Z1 - Z0) * SC)
ORIG_COV, _ = RC.cobertura(pos[ruas_agora() & (rgba[:, 0, 3] // 16 == 15)], X0, Z0, SC, WC, HC)   # toda a pista calçada antes de mexer
er = ruas_agora(); obs = [o for o in np.unique(oid[er])]; masks = {o: rast_t(pos[er & (oid == o)], True) for o in obs}
pares = [] if FIEL else RC.sobrepostas(masks)
zona = np.zeros((H_, W_), bool)
for a_, b_ in pares: zona |= masks[a_] & masks[b_]
zona = binary_dilation(zona, iterations=2)
for _ in range(2):
    er = ruas_agora(); _c = pos.mean(1); divide(er & em(zona, _c[:, 0], _c[:, 2]))
er = ruas_agora(); _c = pos.mean(1)
FO = {}
for o in obs:
    q = np.unique(np.round(pos[er & (oid == o)].reshape(-1, 3), 2), axis=0); FO[o] = LinearNDInterpolator(q[:, [0, 2]], q[:, 1])
tira = np.zeros(len(pos), bool)
# cada par decide por inteiro quem fica: a "Rua da Matriz" do .blend é uma laje grande e sempre cede para a rua de verdade;
# nos outros pares fica a de cima. A que cede sai só onde a outra cobre de verdade (sem abrir buraco).
LAJE_GRANDE = [o for o in obs if ONOMES[o].startswith('Rua da Matriz')]
for a_, b_ in pares:
    m_ab = masks[a_] & masks[b_]
    na, nb = er & (oid == a_) & em(m_ab, _c[:, 0], _c[:, 2]), er & (oid == b_) & em(m_ab, _c[:, 0], _c[:, 2])
    if not na.any() or not nb.any(): continue
    if (a_ in LAJE_GRANDE) != (b_ in LAJE_GRANDE): perde = a_ if a_ in LAJE_GRANDE else b_
    else: perde = a_ if np.median(_c[na, 1]) < np.median(_c[nb, 1]) else b_
    fica = b_ if perde == a_ else a_
    tira |= er & (oid == perde) & em(masks[fica], _c[:, 0], _c[:, 2])
pos, nor, uv, rgba, flg, oid = pos[~tira], nor[~tira], uv[~tira], rgba[~tira], flg[~tira], oid[~tira]
print('ruas sobrepostas: %d pares, %d triângulos de baixo tirados' % (len(pares), int(tira.sum())))
# calçamento dobrado (a mesma rua com duas camadas, ou duas ruas que sobraram uma por cima da outra): a camada de cima sai,
# ela fazia o "calombo" escuro na rua que liga a BR (foto do Lucivaldo, 22/12/2026)
er = ruas_agora(); idx = np.nonzero(er)[0]
acima, _ = RC.camada_de_cima(pos[idx], X0, Z0, S, W_, H_)
dobra = np.zeros(len(pos), bool)
if not FIEL: dobra[idx[acima > 0.04]] = True
pos, nor, uv, rgba, flg, oid = pos[~dobra], nor[~dobra], uv[~dobra], rgba[~dobra], flg[~dobra], oid[~dobra]
print('calçamento dobrado: %d triângulos da camada de cima tirados' % int(dobra.sum()))
# pontas soltas
er = ruas_agora(); tipo_ = rgba[:, 0, 3] // 16; obs = [o for o in np.unique(oid[er])]
RIDv = np.zeros((H_, W_), np.int32)
for k, o in enumerate(obs, 1): RIDv[rast_t(pos[er & (oid == o)])] = k
PAVE = rast_t(pos[er & (tipo_ == 15)])
pontas = [] if FIEL else RC.pontas_soltas(RIDv, PAVE, M_CASA, S, X0, Z0)
ONOMES.append('Rua de ligacao (auditoria)'); OID_LIG = len(ONOMES) - 1
FO = {}
def altura_rua(o, x, z):
    if o not in FO:
        q = np.unique(np.round(pos[er & (oid == o)].reshape(-1, 3), 2), axis=0); FO[o] = LinearNDInterpolator(q[:, [0, 2]], q[:, 1])
    y = float(FO[o](x, z)); return y if np.isfinite(y) else float(FR(x, z))
lp, lu = [], []
for xa, za, xb, zb, wl, de, para in pontas:
    oa, ob_ = obs[de - 1], obs[para - 1]; a2 = np.array([xa, za]); b2 = np.array([xb, zb]); L = float(np.linalg.norm(b2 - a2)); u2 = (b2 - a2) / L; v2 = np.array([-u2[1], u2[0]])
    a2 = a2 - u2 * 0.75; b2 = b2 + u2 * 0.4; L = float(np.linalg.norm(b2 - a2))
    ya = altura_rua(oa, *(a2 - u2 * 0.3)); yb = altura_rua(ob_, *(b2 + u2 * 0.3))
    n_ = max(1, int(np.ceil(L)))
    for k in range(n_):
        t0, t1 = k / n_, (k + 1) / n_
        p0, p1 = a2 + (b2 - a2) * t0, a2 + (b2 - a2) * t1; y0, y1 = ya + (yb - ya) * t0 + 0.012, ya + (yb - ya) * t1 + 0.012
        Q = [np.array([*(p0 - v2 * wl / 2)]), np.array([*(p0 + v2 * wl / 2)]), np.array([*(p1 + v2 * wl / 2)]), np.array([*(p1 - v2 * wl / 2)])]
        Q = [np.array([q[0], yy, q[1]]) for q, yy in zip(Q, (y0, y0, y1, y1))]
        for tri in ((Q[0], Q[1], Q[2]), (Q[0], Q[2], Q[3])):
            t3 = np.array(tri)
            if np.cross(t3[2] - t3[0], t3[1] - t3[0])[1] < 0: t3 = t3[[0, 2, 1]]
            lp.append(t3); lu.append(np.stack([t3[:, 0] * v2[0] + t3[:, 2] * v2[1], t3[:, 0] * u2[0] + t3[:, 2] * u2[1]], -1))
if lp:
    k = len(lp); lp = np.array(lp); pos = np.concatenate([pos, lp.astype(pos.dtype)]); nor = np.concatenate([nor, np.broadcast_to(np.array([0, 1.0, 0], nor.dtype), (k, 3, 3))])
    uv = np.concatenate([uv, np.array(lu).astype(uv.dtype)]); rgba = np.concatenate([rgba, np.broadcast_to(np.array([152, 150, 146, 15 * 16 + 8], np.uint8), (k, 3, 4))])
    flg = np.concatenate([flg, np.full(k, int(np.bincount(flg[er & (tipo_ == 15)]).argmax()), flg.dtype)]); oid = np.concatenate([oid, np.full(k, OID_LIG, oid.dtype)])
    M_RUA = M_RUA | rast_t(lp)
print('pontas soltas ligadas: %d %s' % (len(pontas), [(round(p[0]), round(p[1]), round(float(np.hypot(p[2] - p[0], p[3] - p[1])), 1)) for p in pontas]))
# ---------- altura do piso de verdade (rua, praça e chão da vila 3D), para carro, NPC, bichos e pontos das missões.
# O chão desenhado do jogo fica abaixo da vila 3D; esta altura vai em data/altura.bin e o mundo.gd usa no lugar dela.
A = Hcheio.copy(); fl1 = (flg & 1) > 0; fl4 = (flg & 4) > 0
def interp(tris, onde):
    if not tris.any() or not onde.any(): return None
    q = pos[tris].reshape(-1, 3); q = np.unique(np.round(q, 2), axis=0)
    f = LinearNDInterpolator(q[:, [0, 2]], q[:, 1]); v = np.full(GX.shape, np.nan); v[onde] = f(GX[onde], GZ[onde]); return v
v4 = interp(fl4, dv < 47)
if v4 is not None: A = np.where(np.isfinite(v4), v4, A)
no_rua = map_coordinates(M_RUA.astype(float), [(GZ - Z0) * S, (GX - X0) * S], order=1) > 0.5
v1 = interp(fl1, no_rua)
if v1 is not None:
    ok_ = np.isfinite(v1); v1z = np.where(ok_, v1, 0)
    lis = gaussian_filter(v1z, 1.0) / np.maximum(gaussian_filter(ok_.astype(float), 1.0), 1e-6)       # rua nivelada, sem degrau
    A = np.where(ok_, v1z if FIEL else lis, A)
A.astype('<f4').tofile(G + '/data/altura.bin')
DH = A - H0
alt = lambda x, z: float(map_coordinates(A, [[(z - Z0) / PS], [(x - X0) / PS]], order=1, mode='nearest')[0])
dalt = lambda x, z: float(map_coordinates(DH, [[(z - Z0) / PS], [(x - X0) / PS]], order=1, mode='nearest')[0])
print('altura do piso: %d pontos de rua, %d de chão da vila' % (int(no_rua.sum()), int(np.isfinite(v4).sum()) if v4 is not None else 0))
# ---------- auditoria das ruas (guia/auditoria_ruas.py, 22/12/2026): o que estava por cima da pista sai, e o meio-fio que faltava entra
import re
from scipy.ndimage import binary_erosion
nome_o = np.array([re.sub(r'(\.\d+)+$', '', n) for n in ONOMES] + [''])[np.where((oid >= 0) & (oid < len(ONOMES)), oid, len(ONOMES))]
_fn = np.cross(pos[:, 2] - pos[:, 0], pos[:, 1] - pos[:, 0]); _hz = np.abs(_fn[:, 1]) > 0.7 * np.maximum(np.linalg.norm(_fn, axis=1), 1e-9)
e_curb = np.array([bool(re.search(r'meio-fio|meios-fios', n, re.I)) for n in nome_o])
e_rua = RC.e_rua(nome_o, rgba[:, 0, 3] // 16, _hz)
def rast(sel, ext=0.0):
    im = Image.new('L', (W_, H_)); dr = ImageDraw.Draw(im)
    for t in pos[sel]: dr.polygon([((q[0] - X0) * S, (q[2] - Z0) * S) for q in t], fill=255, outline=255)
    return np.array(im) > 0
def em(M, x, z): return M[np.clip(((np.asarray(z) - Z0) * S).astype(int), 0, H_ - 1), np.clip(((np.asarray(x) - X0) * S).astype(int), 0, W_ - 1)]
M_PISTA = rast(e_rua) & ~binary_dilation(M_LAJE, iterations=3)
M_PI = binary_erosion(M_PISTA, iterations=2)                    # meio da pista, longe da beira
_q = np.unique(np.round(pos[e_rua].reshape(-1, 3), 2), axis=0); FRc = LinearNDInterpolator(_q[:, [0, 2]], _q[:, 1])   # as ruas que ficaram
M_PJ = rast_t(pos[e_rua], True)                                 # onde a rua cobre de verdade
_c = pos.mean(1); _np = em(M_PI, _c[:, 0], _c[:, 2]); _nj = em(M_PJ, _c[:, 0], _c[:, 2])
_ter = (flg & 4) > 0
_vv = pos[_ter]; _on = em(M_PJ, _vv[..., 0], _vv[..., 2]); _yv = np.full(_on.shape, np.nan); _yv[_on] = FRc(_vv[..., 0][_on], _vv[..., 2][_on]) - 0.08
_vv[..., 1] = np.where(np.isfinite(_yv) & (_vv[..., 1] > _yv), _yv, _vv[..., 1]); pos[_ter] = _vv   # chão do Blender desce para baixo do calçamento
_c = pos.mean(1); _yr = np.full(len(pos), np.nan); _yr[_nj] = FRc(_c[_nj, 0], _c[_nj, 2])
_ymax = pos[..., 1].max(1)
cerca = np.array([bool(re.search(r'^cerca|canteiro de mato|arame', n, re.I)) for n in nome_o])
sai = _np & cerca                                               # cerca ou canteiro cruzando a rua (foto do Lucivaldo)
sai |= _nj & _ter & (_ymax > _yr - 0.02)                       # chão do Blender que sobrou por cima do calçamento
pos, nor, uv, rgba, flg, oid, nome_o, e_rua = pos[~sai], nor[~sai], uv[~sai], rgba[~sai], flg[~sai], oid[~sai], nome_o[~sai], e_rua[~sai]
print('auditoria: tirados da pista %d triângulos de cerca e canteiro, %d de chão por cima' % (int((sai & cerca).sum()), int((sai & ~cerca).sum())))
M_CURB = binary_dilation(rast(np.array([bool(re.search(r'meio-fio|meios-fios', n, re.I)) for n in nome_o])), iterations=int(0.8 * S))
# ---------- capa fina de calçamento (23/12/2026, pedido do Lucivaldo: "cheio de ponta de triângulo sem textura, faça uma
# modelagem mais fina"). Tirar as camadas repetidas deixava buraquinhos em triângulo. Toda rua calçada ganha uma malha nova de
# 25 cm, 1,5 cm acima do calçamento, com a altura das ruas que ficaram e o mesmo desenho do paralelepípedo de cada rua.
_t15 = ruas_agora() & (rgba[:, 0, 3] // 16 == 15)
COVc, ZCc = RC.cobertura(pos[_t15], X0, Z0, SC, WC, HC)
_praca = np.zeros((HC, WC), bool)
_pi, _pj = np.nonzero(M_LAJE); _praca[(_pi[:, None] * 2 + np.array([0, 0, 1, 1])).ravel(), (_pj[:, None] * 2 + np.array([0, 1, 0, 1])).ravel()] = True
AREA = (ORIG_COV | COVc) & ~binary_dilation(_praca, iterations=4)
_, _idx = distance_transform_edt(~COVc, return_indices=True)
ZF = np.where(COVc, ZCc, ZCc[_idx[0], _idx[1]])                           # buraco: altura do calçamento vizinho
# rua nivelada de lado a lado (Lucivaldo: "o espaço da rua não tem tombo, ela é toda nivelada"): cada pixel pega a altura do eixo
# da rua mais perto; o eixo é suavizado ao longo da rua (~3 m), então a rua só sobe e desce no sentido do comprimento
from skimage.morphology import skeletonize
SK = skeletonize(AREA) & AREA
if SK.sum() < 10: SK = AREA.copy()
_ws = SK.astype(np.float32); ZS_ = gaussian_filter(np.where(SK, ZF, 0), 6) / np.maximum(gaussian_filter(_ws, 6), 1e-6)
_, _si = distance_transform_edt(~SK, return_indices=True)
ZF = np.where(AREA, ZS_[_si[0], _si[1]], ZF)
_w = AREA.astype(np.float32); ZF = np.where(AREA, gaussian_filter(np.where(AREA, ZF, 0) * 1.0, 2.0) / np.maximum(gaussian_filter(_w, 2.0), 1e-6), ZF)
# dono de cada pixel (para o ângulo das fiadas de cada rua, igual ao alinha)
_own = np.full((HC, WC), -1, np.int64)
for o in np.unique(oid[_t15]):
    c_, _ = RC.cobertura(pos[_t15 & (oid == o)], X0, Z0, SC, WC, HC); _own[c_] = o
_own = _own[_idx[0], _idx[1]]
ANG = {}
for o in np.unique(_own[AREA]):
    pl = pos[_t15 & (oid == o)].reshape(-1, 3)
    if len(pl) < 3: pl = pos[_t15].reshape(-1, 3)
    xz = pl[:, [0, 2]] - pl[:, [0, 2]].mean(0); ev = np.linalg.eigh(xz.T @ xz)[1][:, -1]; ANG[o] = math.atan2(ev[1], ev[0]) + math.pi / 2
if ONOMES[-1] != 'Calcamento fino (capa)': ONOMES.append('Calcamento fino (capa)')
OID_CAPA = len(ONOMES) - 1
# altura nos cantos dos pixels: média dos pixels da pista em volta
_zp = np.pad(np.where(AREA, ZF, 0), 1); _ap = np.pad(_w, 1)
_num = _zp[:-1, :-1] + _zp[:-1, 1:] + _zp[1:, :-1] + _zp[1:, 1:]; _den = _ap[:-1, :-1] + _ap[:-1, 1:] + _ap[1:, :-1] + _ap[1:, 1:]
YC = _num / np.maximum(_den, 1e-6) + 0.015                                  # (HC+1, WC+1)
_gz, _gx = np.gradient(YC, 1.0 / SC); _nl = np.sqrt(1 + _gx ** 2 + _gz ** 2)
NC = np.stack([-_gx / _nl, 1 / _nl, -_gz / _nl], -1)
ci, cj = np.nonzero(AREA)
def canto(di, dj):
    i_, j_ = ci + di, cj + dj
    return np.stack([X0 + j_ / SC, YC[i_, j_], Z0 + i_ / SC], -1), NC[i_, j_]
(pA, nA), (pB, nB), (pC, nC), (pD, nD) = canto(0, 0), canto(0, 1), canto(1, 1), canto(1, 0)
cp = np.concatenate([np.stack([pA, pB, pC], 1), np.stack([pA, pC, pD], 1)]); cn = np.concatenate([np.stack([nA, nB, nC], 1), np.stack([nA, nC, nD], 1)])
ang = np.array([ANG[o] for o in _own[ci, cj]]); ang = np.concatenate([ang, ang]); ca_, sa_ = np.cos(ang)[:, None], np.sin(ang)[:, None]
cu = np.stack([cp[..., 0] * ca_ + cp[..., 2] * sa_, -cp[..., 0] * sa_ + cp[..., 2] * ca_], -1)
k = 0 if FIEL else len(cp)
if not FIEL: pos = np.concatenate([pos, cp.astype(pos.dtype)]); nor = np.concatenate([nor, cn.astype(nor.dtype)]); uv = np.concatenate([uv, cu.astype(uv.dtype)])
rgba = np.concatenate([rgba, np.broadcast_to(np.array([152, 150, 146, 15 * 16 + 8], np.uint8), (k, 3, 4))]); flg = np.concatenate([flg, np.full(k, 1, flg.dtype)]); oid = np.concatenate([oid, np.full(k, OID_CAPA, oid.dtype)])
print('capa fina de calçamento: %d m2, %d triângulos de 25 cm, %d buraquinhos tapados (m2)' % (int(AREA.sum() / SC / SC), k, int((AREA & ~COVc).sum() / SC / SC)))
# ---------- meio-fio pelo contorno (23/12/2026: "as guias da rua tudo fora, uma em cima da outra, fechando as pontas dos
# triângulos"). Antes era um bloco por aresta de triângulo. Agora é uma faixa contínua que segue o contorno suavizado da capa
# de calçamento, com cantos em meia-esquadria, só onde do lado de fora não há rua, casa, praça nem meio-fio do .blend.
from skimage.measure import find_contours
Q_CURB = ATM.get('Meio-fio caiado.001', {}).get('q', 21); ONOMES.append('Meio-fio (auditoria das ruas)'); OID_CURB = len(ONOMES) - 1
URB = np.isin(_own, [o for o in np.unique(_own[AREA]) if RC.e_calcada_pedra(np.array([re.sub(r'(\.\d+)+$', '', ONOMES[o])]), np.array([15]))[0]]) & AREA
_, _ni = distance_transform_edt(_den == 0, return_indices=True); YCv = YC[_ni[0], _ni[1]]          # cantos sem pista: altura do vizinho
def y_em(x, z): return map_coordinates(YCv, [(np.asarray(z) - Z0) * SC, (np.asarray(x) - X0) * SC], order=1, mode='nearest')
def em_c(M, x, z): return M[np.clip(((np.asarray(z) - Z0) * SC).astype(int), 0, M.shape[0] - 1), np.clip(((np.asarray(x) - X0) * SC).astype(int), 0, M.shape[1] - 1)]
def em_s(M, x, z): return M[np.clip(((np.asarray(z) - Z0) * S).astype(int), 0, M.shape[0] - 1), np.clip(((np.asarray(x) - X0) * S).astype(int), 0, M.shape[1] - 1)]
# calçamento antigo que ainda fica acima da capa (camada de cima, rampa solta) faz degrau: sai, a capa cobre
_old = np.zeros(len(pos), bool); _old[:len(_t15)] = _t15
_ce = pos[_old].mean(1); _acima = _ce[:, 1] - y_em(_ce[:, 0], _ce[:, 2]) > 0.03
_dentro = em_c(AREA, _ce[:, 0], _ce[:, 2]); _sai = np.zeros(len(pos), bool); _sai[np.nonzero(_old)[0][_acima & _dentro]] = True
if FIEL: _sai[:] = False
pos, nor, uv, rgba, flg, oid = pos[~_sai], nor[~_sai], uv[~_sai], rgba[~_sai], flg[~_sai], oid[~_sai]
print('calçamento antigo acima da capa tirado: %d triângulos' % int(_sai.sum()))
H_MF, L_MF, PASSO = 0.15, 0.14, 0.25
def _meio_fio():
    tp, tn, tu = [], [], []
    def quad(a, b, c, d, nrm, ua, ub, uc, ud):
        for q, uu in (((a, b, c), (ua, ub, uc)), ((a, c, d), (ua, uc, ud))):
            q = np.array(q); f = np.cross(q[2] - q[0], q[1] - q[0])
            if np.dot(f, nrm) < 0: q = q[[0, 2, 1]]; uu = (uu[0], uu[2], uu[1])
            tp.append(q); tn.append(np.repeat(np.asarray(nrm, float)[None], 3, 0)); tu.append(np.array(uu))
    total, trechos = 0.0, 0
    for c in find_contours(np.pad(AREA.astype(float), 1), 0.5):
        xz = np.stack([X0 + (c[:, 1] - 1 + .5) / SC, Z0 + (c[:, 0] - 1 + .5) / SC], 1)
        fechado = np.allclose(xz[0], xz[-1])
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(xz, axis=0).T))]
        if d[-1] < 1.0: continue
        t = np.arange(0, d[-1], PASSO); P = np.stack([np.interp(t, d, xz[:, 0]), np.interp(t, d, xz[:, 1])], 1)
        k = 4                                                            # suaviza ~1 m (tira a escadinha dos pixels)
        if fechado: Pp = np.concatenate([P[-k:], P, P[:k]]); P = np.stack([np.convolve(Pp[:, q], np.ones(2 * k + 1) / (2 * k + 1), 'valid') for q in (0, 1)], 1)
        else: P = np.stack([np.r_[P[:k, q], np.convolve(P[:, q], np.ones(2 * k + 1) / (2 * k + 1), 'valid'), P[-k:, q]] for q in (0, 1)], 1)
        if len(P) < 3: continue
        Tg = np.gradient(P, axis=0); Tg /= np.maximum(np.linalg.norm(Tg, axis=1, keepdims=True), 1e-9); N = np.stack([-Tg[:, 1], Tg[:, 0]], 1)
        lado = em_c(AREA, *(P + N * 0.3).T); N[lado] *= -1                # normal para fora da rua
        fora = P + N * 0.5
        ok = em_c(URB, *(P - N * 0.3).T) & ~em_s(M_PISTA, *fora.T) & ~em_s(M_CASA, *(P + N * 0.3).T) & ~em_s(M_LAJE, *P.T) & ~em_s(M_CURB, *P.T) & ~em_c(AREA, *fora.T)
        ok = binary_erosion(binary_dilation(ok, iterations=1), iterations=1, border_value=1)   # emenda falhas de até 50 cm
        lab = np.cumsum(np.r_[1, np.diff(ok.astype(int)) != 0])
        for r in np.unique(lab[ok]):
            ii = np.nonzero((lab == r) & ok)[0]
            if len(ii) < 3: continue                                     # trecho menor que 75 cm
            Q = P[ii]; Nn = N[ii]; y = np.convolve(np.pad(y_em(*Q.T), 2, mode='edge'), np.ones(5) / 5, 'valid')
            A3 = np.stack([Q[:, 0], y, Q[:, 1]], 1) + np.stack([Nn[:, 0], 0 * y, Nn[:, 1]], 1) * 0.01    # 1 cm para fora: não briga com a capa
            O3 = A3 + np.stack([Nn[:, 0], 0 * y, Nn[:, 1]], 1) * L_MF
            up = np.array([0, 1.0, 0]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A3, axis=0), axis=1))]
            for q in range(len(Q) - 1):
                a, b, oa, ob = A3[q], A3[q + 1], O3[q], O3[q + 1]; u0, u1 = L[q], L[q + 1]
                n3 = np.array([Nn[q, 0] + Nn[q + 1, 0], 0, Nn[q, 1] + Nn[q + 1, 1]]); n3 /= max(np.linalg.norm(n3), 1e-9)
                quad(a + up * H_MF, b + up * H_MF, ob + up * H_MF, oa + up * H_MF, up, (u0, 0), (u1, 0), (u1, L_MF), (u0, L_MF))
                quad(a - up * 0.05, b - up * 0.05, b + up * H_MF, a + up * H_MF, -n3, (u0, -0.05), (u1, -0.05), (u1, H_MF), (u0, H_MF))
                quad(oa + up * H_MF, ob + up * H_MF, ob - up * 0.35, oa - up * 0.35, n3, (u0, H_MF), (u1, H_MF), (u1, -0.35), (u0, -0.35))
            for tg, A_, O_ in ((A3[0] - A3[1], A3[0], O3[0]), (A3[-1] - A3[-2], A3[-1], O3[-1])):   # tampas nas pontas
                tg = tg.copy(); tg[1] = 0; tg /= max(np.linalg.norm(tg), 1e-9)
                quad(A_ - up * 0.05, O_ - up * 0.35, O_ + up * H_MF, A_ + up * H_MF, tg, (0, -0.05), (L_MF, -0.35), (L_MF, H_MF), (0, H_MF))
            total += L[-1]; trechos += 1
    return tp, tn, tu, total, trechos
tp, tn, tu, total, trechos = ([], [], [], 0.0, 0) if FIEL else _meio_fio()
if tp:
    k = len(tp); pos = np.concatenate([pos, np.array(tp, np.float64).astype(pos.dtype)]); nor = np.concatenate([nor, np.array(tn).astype(nor.dtype)]); uv = np.concatenate([uv, np.array(tu).astype(uv.dtype)])
    rgba = np.concatenate([rgba, np.broadcast_to(np.array([Q_CURB & 255, Q_CURB >> 8, 0, 12 * 16 + 8], np.uint8), (k, 3, 4))]); flg = np.concatenate([flg, np.full(k, 3, flg.dtype)]); oid = np.concatenate([oid, np.full(k, OID_CURB, oid.dtype)])
print('meio-fio pelo contorno: %d trechos contínuos, %.0f m' % (trechos, total))
# o chão do jogo (grade de 2 m, com textura de pedra maior) furava a rua 3D nas ruas inclinadas e fazia "calombos" de pedra
# graúda (fotos do Lucivaldo, 22/12/2026). Embaixo de toda rua e da praça ele desce 12 cm abaixo do ponto mais baixo do calçamento por perto.
from scipy.ndimage import minimum_filter
# beira da rua: o chão (do jogo e o Terreno do Blender) chega no nível da rua numa rampa de 4 m, sem vala nem barranco solto
_dA, _ai = distance_transform_edt(~AREA, return_indices=True); _dA = _dA / SC; ZE = ZF[_ai[0], _ai[1]]
def _rampa(x, z, y):
    ii = np.clip(((np.asarray(z) - Z0) * SC).astype(int), 0, HC - 1); jj = np.clip(((np.asarray(x) - X0) * SC).astype(int), 0, WC - 1)
    t = np.clip(1 - (_dA[ii, jj] - 0.3) / 4.0, 0, 1); t = t * t * (3 - 2 * t)
    return y * (1 - t) + (ZE[ii, jj] - 0.04) * t
if not FIEL:
    H = _rampa(GX, GZ, H)
    _tv = (flg & 4) > 0; _p = pos[_tv].copy(); _p[..., 1] = _rampa(_p[..., 0], _p[..., 2], _p[..., 1]); pos[_tv] = _p
_pis = (rgba[:, 0, 3] // 16 == 14) | RC.e_rua(nomes_de(oid), rgba[:, 0, 3] // 16, np.abs(np.cross(pos[:, 2] - pos[:, 0], pos[:, 1] - pos[:, 0])[:, 1]) > 0.7 * np.maximum(np.linalg.norm(np.cross(pos[:, 2] - pos[:, 0], pos[:, 1] - pos[:, 0]), axis=1), 1e-9))
_, ZMIN = RC.camada_de_cima(pos[_pis], X0, Z0, S, W_, H_)
ZM = minimum_filter(np.where(np.isfinite(ZMIN), ZMIN, 1e9), size=int(2 * 2.6 * S) + 1)
zg = map_coordinates(ZM, [(GZ - Z0) * S, (GX - X0) * S], order=0, mode='nearest')
baixa = zg < 1e8; H2 = np.where(baixa, np.minimum(H, zg - 0.12), H)
print('chão do jogo rebaixado embaixo das ruas: %d pontos da grade (até %.2f m)' % (int((H2 < H - 1e-4).sum()), float((H - H2).max())))
H = H2; gzr, gxr = np.gradient(H, PS); nl = np.sqrt(1 + gxr ** 2 + gzr ** 2)
T[..., 0] = H; T[..., 1] = -gxr / nl; T[..., 2] = -gzr / nl
T.astype('<f4').tofile(G + '/data/terreno.bin'); (H / PS).astype('<f4').tofile(G + '/data/colisao.bin')
# ---------- base das construções no nível (23/12/2026, Lucivaldo: "as construções têm que respeitar o nível da rua, não ficar
# desniveladas; cria uma base para ficar nivelado com a rua"). Cada construção (mancha de casas encostadas) ganha uma base de
# "Barrado de pedra" do piso mais baixo dela até 30 cm abaixo do chão mais baixo em volta; terra que entrava na casa desce.
def _bases():
    from skimage.measure import find_contours as _fc
    from shapely.geometry import Polygon as _Pg
    nm = nomes_de(oid)
    ec = np.array([bool(re.match(r'(casa|sobrado|casinha|loja|pousada|predio|restaurante|memorial|casarao|igreja|capela|escola|mercado|bar|venda|posto|garagem|galpao)\b', n, re.I)) for n in nm])
    ec &= (flg & 4) == 0
    cov, ZMINc = RC.cobertura(pos[ec], X0, Z0, SC, WC, HC)
    lab, n = label(binary_fill_holes(cov))
    q = ATM.get('Barrado de pedra', ATM.get('Reboco cinza', {})).get('q', Q_CURB)
    bp, bn, bu = [], [], []; nb = 0; Hn = H.copy()
    def gy(x, z): return map_coordinates(H, [(np.asarray(z) - Z0) / PS, (np.asarray(x) - X0) / PS], order=1, mode='nearest')
    for k in range(1, n + 1):
        m = lab == k
        if m.sum() < 4 * SC * SC: continue
        piso = float(np.percentile(ZMINc[m & np.isfinite(ZMINc)], 10)) if np.isfinite(ZMINc[m]).any() else None
        if piso is None: continue
        sl = np.nonzero(m); i0, i1, j0, j1 = sl[0].min(), sl[0].max() + 1, sl[1].min(), sl[1].max() + 1
        cs = _fc(np.pad(m[i0:i1, j0:j1].astype(float), 1), 0.5)
        if not cs: continue
        c = max(cs, key=len); xz = np.stack([X0 + (j0 + c[:, 1] - 1 + .5) / SC, Z0 + (i0 + c[:, 0] - 1 + .5) / SC], 1)
        pg = _Pg(xz).buffer(0.04, join_style=2).simplify(0.12)
        if pg.geom_type != 'Polygon' or pg.area < 3: continue
        ring = np.array(pg.exterior.coords)
        dd = np.r_[0, np.cumsum(np.hypot(*np.diff(ring, axis=0).T))]; tt = np.linspace(0, dd[-1], max(int(dd[-1] / 0.5), 8))
        amo = np.stack([np.interp(tt, dd, ring[:, 0]), np.interp(tt, dd, ring[:, 1])], 1)
        chao = gy(amo[:, 0], amo[:, 1]); na_rua = em_c(AREA, amo[:, 0] , amo[:, 1])
        chao = np.where(na_rua, np.minimum(chao, y_em(amo[:, 0], amo[:, 1])), chao)
        # terra que entra na casa: o chão do jogo desce até 5 cm abaixo do piso dentro da mancha
        gi = np.nonzero(m[np.clip(((GZ - Z0) * SC).astype(int), 0, HC - 1), np.clip(((GX - X0) * SC).astype(int), 0, WC - 1)])
        Hn[gi] = np.minimum(Hn[gi], piso - 0.05)
        tv_ = np.nonzero((flg & 4) > 0)[0]; pp = pos[tv_]
        dent = em_c(m, pp[..., 0], pp[..., 2]); pp[..., 1] = np.where(dent, np.minimum(pp[..., 1], piso - 0.05), pp[..., 1]); pos[tv_] = pp
        fundo = float(chao.min()) - 0.30
        if piso - float(chao.min()) < 0.06: continue
        cx, cz = pg.centroid.x, pg.centroid.y; L = 0.0
        for (x0_, z0_), (x1_, z1_) in zip(ring[:-1], ring[1:]):
            e = np.array([x1_ - x0_, z1_ - z0_]); le = float(np.hypot(*e))
            if le < 1e-3: continue
            nn = np.array([e[1], -e[0]]) / le
            if np.dot([(x0_ + x1_) / 2 - cx, (z0_ + z1_) / 2 - cz], nn) < 0: nn = -nn
            A_, B_ = np.array([x0_, piso, z0_]), np.array([x1_, piso, z1_]); A2, B2 = A_.copy(), B_.copy(); A2[1] = B2[1] = fundo
            n3 = np.array([nn[0], 0, nn[1]]); hh = piso - fundo
            for tri, uu in (((A2, B2, B_), ((L, 0), (L + le, 0), (L + le, hh))), ((A2, B_, A_), ((L, 0), (L + le, hh), (L, hh)))):
                tq = np.array(tri); f = np.cross(tq[2] - tq[0], tq[1] - tq[0])
                if np.dot(f, n3) < 0: tq = tq[[0, 2, 1]]; uu = (uu[0], uu[2], uu[1])
                bp.append(tq); bn.append(np.repeat(n3[None], 3, 0)); bu.append(np.array(uu))
            L += le
        nb += 1
    return bp, bn, bu, q, nb, Hn
_bp, _bn, _bu, _qb, _nbase, H = ([], [], [], 0, 0, H) if FIEL else _bases()
if FIEL:   # chão do jogo escondido 30 cm abaixo do piso do Blender (chão, rua, praça); a beira emenda em 6 m
    _fl = ((flg & 1) > 0) | ((flg & 4) > 0)
    _, _ZB = RC.camada_de_cima(pos[_fl], X0, Z0, S, W_, H_)
    _cob = np.isfinite(_ZB); _zb = minimum_filter(np.where(_cob, _ZB, 1e9), size=int(2 * 2.2 * S) + 1)
    _din = distance_transform_edt(_cob) / S
    zg = map_coordinates(_zb, [(GZ - Z0) * S, (GX - X0) * S], order=0, mode='nearest'); dg = map_coordinates(_din, [(GZ - Z0) * S, (GX - X0) * S], order=1, mode='nearest')
    t_ = np.clip((dg - 1) / 6, 0, 1); alvo = np.minimum(H, zg - 0.30)
    H = np.where(zg < 1e8, H * (1 - t_) + alvo * t_, H)
    print('FIEL: chão do jogo abaixo do Blender em %d pontos da grade' % int((t_ > 0).sum()))
if _bp:
    k = len(_bp); pos = np.concatenate([pos, np.array(_bp).astype(pos.dtype)]); nor = np.concatenate([nor, np.array(_bn).astype(nor.dtype)]); uv = np.concatenate([uv, np.array(_bu).astype(uv.dtype)])
    ONOMES.append('Base nivelada (construcao)')
    rgba = np.concatenate([rgba, np.broadcast_to(np.array([_qb & 255, _qb >> 8, 0, 12 * 16 + 8], np.uint8), (k, 3, 4))]); flg = np.concatenate([flg, np.full(k, 3, flg.dtype)]); oid = np.concatenate([oid, np.full(k, len(ONOMES) - 1, oid.dtype)])
gzr, gxr = np.gradient(H, PS); nl = np.sqrt(1 + gxr ** 2 + gzr ** 2); T[..., 0] = H; T[..., 1] = -gxr / nl; T[..., 2] = -gzr / nl
T.astype('<f4').tofile(G + '/data/terreno.bin'); (H / PS).astype('<f4').tofile(G + '/data/colisao.bin')
print('bases niveladas: %d construções ganharam base' % _nbase)
B = bytearray(); ind = dict(casas=[], colisao=[])
def bota(a): o = len(B); B.extend(np.ascontiguousarray(a).tobytes()); return [o, len(B)]
ob = open(ORIG + '/data/malhas.bin', 'rb').read(); mo = mapa['malhas']
for k in ('agua', 'serra'):
    ind[k] = {c: bota(np.frombuffer(ob[a:b], np.uint8)) for c, (a, b) in mo[k].items()}
cen = pos.mean(1); bk = (np.floor((cen[:, 0] - X0) / 40).astype(int), np.floor((cen[:, 2] - Z0) / 40).astype(int))
chaves = sorted(set(zip(*bk))); tot = 0; vt = 0
for kx, kz in chaves:
    s = (bk[0] == kx) & (bk[1] == kz)
    p_ = pos[s].reshape(-1, 3); n_ = nor[s].reshape(-1, 3); u_ = uv[s].reshape(-1, 2); c_ = rgba[s].reshape(-1, 4)
    q = np.concatenate([np.round(p_ * 1000), np.round(n_ * 127), np.round(u_ * 1000), c_], 1).astype(np.int64)
    _, primeiro, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    ind['casas'].append(dict(b=[int(kx), int(kz)], p=bota(p_[primeiro].astype('<f4')), n=bota(n_[primeiro].astype('<f4')), u=bota(u_[primeiro].astype('<f4')),
                             c=bota(c_[primeiro]), i=bota(inv.ravel().astype('<i4'))))
    tot += int(s.sum()); vt += len(primeiro)
    sc = s & (((flg & 2) > 0) | (FIEL & ((flg & 4) > 0)))   # FIEL: o chão do Blender também segura o jogador
    if sc.any(): ind['colisao'].append(dict(b=[int(kx), int(kz)], p=bota(pos[sc].reshape(-1, 3).astype('<f4'))))
open(G + '/data/malhas.bin', 'wb').write(B)
np.savez_compressed(V + '/auditoria_dados.npz', pos=pos.astype('<f4'), flg=flg, oid=oid, onomes=np.array(ONOMES), A=A.astype('<f4'), M_RUA=M_RUA, M_LAJE=M_LAJE, M_CASA=M_CASA, tipo=(rgba[:, 0, 3] // 16).astype(np.uint8),
                    grade=np.array([X0, Z0, X1, Z1, PS, S], float))     # para guia/auditoria_ruas.py
print('vila 3D: %d triângulos, %d vértices, %d blocos, malhas.bin %.1f MB' % (tot, vt, len(chaves), len(B) / 1e6))

# ---------- zoneamento MapBiomas 2025, o mesmo recorte da vila 3D (filtro de maioria 3x3 igual ao relevo.py)
MBD = os.environ.get('VILA3D', r'C:/Users/Lucivaldo/Desktop/itaitu/Vila_Itaitu_3D') + '/dados/mapbiomas/mapbiomas_2025_itaitu'
MBA = np.load(MBD + '.npy'); MBJ = json.load(open(MBD + '.json', encoding='utf-8'))
viz = np.stack([np.roll(MBA, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1)]); MBF = MBA.copy()
cont = {k: (viz == k).sum(0) for k in np.unique(MBA)}; ks = np.array(list(cont)); MBF = ks[np.argmax(np.stack([cont[k] for k in ks]), 0)]
def classe(gx_, gz_):
    bx_, by_ = j2b(gx_, gz_); lon = LON0 + np.asarray(bx_) / KX; lat = LAT0 + np.asarray(by_) / KY
    mj = np.clip(((lon - MBJ['lon_px0']) / MBJ['dx']).astype(int), 0, MBF.shape[1] - 1); mi = np.clip(((MBJ['lat_px0'] - lat) / MBJ['dy']).astype(int), 0, MBF.shape[0] - 1)
    return MBF[mi, mj]
PXg, PZg = np.meshgrid((np.arange(W_) + .5) / S + X0, (np.arange(H_) + .5) / S + Z0)
CL = classe(PXg, PZg)
# zoneamento no mapa inteiro (pedido do Lucivaldo em 22/12/2026): chão e plantas por classe em todo lugar, menos no rio,
# e menos em volta dos lugares de missão fora da vila, que guardam a vegetação que o texto da missão descreve. O relevo fora da vila não muda.
_his0 = lj('data/historia.json')['lugares']; _lug = [(l['x'], l['z']) for l in _his0.values()] + [(p[0], p[2]) for p in mapa['pontos'].values()]
_ml = np.zeros((NZ, NX), bool)
for x_, z_ in _lug:
    if w[int(np.clip((z_ - Z0) / PS, 0, NZ - 1)), int(np.clip((x_ - X0) / PS, 0, NX - 1))] < .5: _ml[int(np.clip((z_ - Z0) / PS, 0, NZ - 1)), int(np.clip((x_ - X0) / PS, 0, NX - 1))] = True
_dl = distance_transform_edt(~_ml) * PS
ZW = np.maximum(w, np.clip((_dl - 22) / 13, 0, 1) * np.clip((longe_agua - 6) / 10, 0, 1))
WP = map_coordinates(ZW, [(PZg - Z0) / PS, (PXg - X0) / PS], order=1, mode='nearest')     # peso do zoneamento, na grade da pintura
WV = map_coordinates(w, [(PZg - Z0) / PS, (PXg - X0) / PS], order=1, mode='nearest')      # peso da vila trocada
print('classes MapBiomas no mapa (zoneamento):', {int(k): round(float(((CL == k) & (WP > .5)).sum()) / S / S / 1e4, 1) for k in np.unique(CL[WP > .5])}, '(ha)')

# ---------- pintura do chão: tira as ruas antigas perto da vila e marca as novas
pin = np.array(Image.open(ORIG + '/textures/pintura.png').convert('RGB')).astype(float); pin0 = pin.copy(); pis = np.array(Image.open(ORIG + '/textures/piso.png').convert('RGB')).astype(float)
zona = binary_dilation(M_VILA, iterations=int(30 * S))
lim = np.clip(distance_transform_edt(~zona) / S / 15, 0, 1)         # some devagar até 15 m depois da zona
pis = pis * lim[..., None]
pin[..., 0] = pin[..., 0] * np.maximum(lim, 0.0) + 0 * (1 - lim)
pis[..., 0] = np.maximum(pis[..., 0], M_RUA * 255.0)                 # rua de verdade: som de pedra, sem capim
pin[..., 0] = np.maximum(pin[..., 0], gaussian_filter(binary_dilation(M_CASA, iterations=3).astype(float), 2) * 190)   # terreiro em volta das casas
# cor do chão por classe, como o material "Uso do solo" da vila 3D: pasto e área sem mata = terra; afloramento e campo rupestre = rocha; urbano = terra batida
alvo = np.zeros_like(pin)
dcasa = distance_transform_edt(~M_CASA) / S
perto_casa = 1 - np.clip((dcasa - 3) / 11, 0, 1)                # terreiro: terra até ~3 m das casas, some até ~14 m (o shader só mostra terra acima de 0,35)
alvo[..., 0] = np.select([np.isin(CL, [15, 21]), CL == 24, np.isin(CL, [25, 30]), np.isin(CL, [12, 29])], [95, 140 * perto_casa + 40, 150, 40], 0)
alvo[..., 1] = np.select([np.isin(CL, [29]), np.isin(CL, [12])], [200, 110], 0)
alvo[..., 2] = np.where(np.isin(CL, [25, 30]), 70, 0)
ru = np.random.default_rng(5).uniform(.75, 1.15, (H_ // 16 + 1, W_ // 16 + 1)); ru = np.kron(ru, np.ones((16, 16)))[:H_, :W_]; ru = gaussian_filter(ru, 6)
alvo *= ru[..., None]; alvo = gaussian_filter(alvo, (8, 8, 0))     # borda macia entre classes (sem degrau de 30 m)
pin = np.maximum(pin * (1 - WP[..., None]), pin * (1 - WP[..., None]) + alvo * WP[..., None])
pin[..., 0] = np.maximum(pin[..., 0], gaussian_filter(binary_dilation(M_CASA, iterations=3).astype(float), 2) * 150)
fora = (1 - WV)                                                    # fora da vila: trilha, ramais, paredão e rocha antigos continuam
pin[..., 0] = np.maximum(pin[..., 0], pin0[..., 0] * (pin0[..., 0] > 115) * fora)
pin[..., 1] = np.maximum(pin[..., 1], pin0[..., 1] * fora); pin[..., 2] = np.maximum(pin[..., 2], pin0[..., 2] * fora)
Image.fromarray(pin.clip(0, 255).astype(np.uint8)).save(G + '/textures/pintura.png'); Image.fromarray(pis.clip(0, 255).astype(np.uint8)).save(G + '/textures/piso.png')

# ---------- tirar de dentro das casas e acertar a altura
OCUPA = binary_dilation(M_CASA, iterations=int(1.2 * S))
LIVRE_D, LIVRE_I = distance_transform_edt(OCUPA, return_indices=True)
OCUPA2 = binary_dilation(M_CASA, iterations=int(2.5 * S)); LIVRE2_I = distance_transform_edt(OCUPA2, return_indices=True)[1]   # NPC com barraca precisa de mais folga
RUA_D, RUA_I = distance_transform_edt(~M_RUA, return_indices=True)
def solta(x, z, rua=False, largo=False):
    """leva o ponto para fora das casas (ou para a rua mais perto, até 10 m)"""
    i, j = int(round((z - Z0) * S)), int(round((x - X0) * S))
    if not (0 <= i < H_ and 0 <= j < W_): return x, z, False
    if rua and RUA_D[i, j] > 0 and RUA_D[i, j] < 10 * S:
        ii, jj = RUA_I[:, i, j]; return X0 + jj / S, Z0 + ii / S, True
    if largo:
        if not OCUPA2[i, j]: return x, z, False
        ii, jj = LIVRE2_I[:, i, j]; return X0 + jj / S, Z0 + ii / S, True
    if not OCUPA[i, j]: return x, z, False
    ii, jj = LIVRE_I[:, i, j]; return X0 + jj / S, Z0 + ii / S, True
mov = {'pontos': 0}
def ponto3(p, chave='x'):
    """dict com x,y,z (ou lista [x,y,z]): sai de dentro da casa e ganha a nova altura"""
    if isinstance(p, dict):
        x, z, m = solta(p['x'], p['z']); p['x'], p['z'] = round(x, 2), round(z, 2)
        if 'y' in p: p['y'] = round(p['y'] + dalt(x, z), 2) if not m else round(alt(x, z), 2)
    else:
        x, z, m = solta(p[0], p[2]); p[0], p[2] = round(x, 2), round(z, 2); p[1] = round(alt(x, z), 2) if m else round(p[1] + dalt(x, z), 2)
    mov['pontos'] += m
    return p
mapa['inicio'] = ponto3(mapa['inicio']); mapa['pontos'] = {k: ponto3(v) for k, v in mapa['pontos'].items()}
mapa['props'] = [ponto3(p) for p in mapa['props']]; mapa['lixo'] = [ponto3(p) for p in mapa['lixo']]
# placas presas nas fachadas antigas saem: as casas novas têm os letreiros delas
pl0 = len(mapa['placas']); mapa['placas'] = [p for p in mapa['placas'] if dist_vila[min(H_ - 1, max(0, int((p['z'] - Z0) * S))), min(W_ - 1, max(0, int((p['x'] - X0) * S)))] > 25]
mapa['caminho'] = [list(solta(x, z, True)[:2]) for x, z in mapa['caminho']]
# plantas: nada dentro de casa nem na rua; as árvores do Blender entram como árvores do jogo
BL = binary_dilation(M_VILA, iterations=int(1.5 * S)); tir = 0
for k, L in mapa['plantas'].items():
    novo = []
    for p in L:
        i, j = int((p[2] - Z0) * S), int((p[0] - X0) * S)
        if 0 <= i < H_ and 0 <= j < W_ and BL[i, j]: tir += 1; continue
        if dalt(p[0], p[2]) != 0: p[1] = round(p[1] + dalt(p[0], p[2]), 2)
        novo.append(p)
    mapa['plantas'][k] = novo
# na zona trocada a vegetação antiga sai toda e entra a do zoneamento (densidade do vegetacao.py da vila 3D, metade para o celular)
wv = lambda x, z: float(map_coordinates(ZW, [[(z - Z0) / PS], [(x - X0) / PS]], order=1, mode='nearest')[0])
for k in mapa['plantas']:
    if k != 'paredao/Pedra': mapa['plantas'][k] = [p for p in mapa['plantas'][k] if wv(p[0], p[2]) < .5]
MODELO = {'mata_a': ('natureza/Arvore_A', 1.5, 2.4), 'mata_b': ('natureza/Arvore_C', 1.4, 2.2), 'caat_a': ('natureza/Arvore_B', .8, 1.3),
          'caat_b': ('natureza/Arvore_A', 1.1, 1.6), 'licuri': ('natureza/Arvore_C', .8, 1.1), 'mandacaru': ('natureza/Cacto_Leve', .9, 1.5),
          'arbusto': ('natureza/Arbusto', .7, 1.2), 'rupestre': ('natureza/Arbusto', .5, .8)}
DENS = {3: [('mata_a', 70), ('mata_b', 35), ('arbusto', 60), ('licuri', 2)], 4: [('caat_a', 35), ('caat_b', 8), ('arbusto', 90), ('licuri', 8), ('mandacaru', 4)],
        12: [('rupestre', 60), ('arbusto', 30), ('caat_a', 2)], 15: [('caat_b', 1.5), ('licuri', 1.5), ('arbusto', 6)],
        21: [('caat_a', 8), ('caat_b', 3), ('licuri', 5), ('arbusto', 40)], 25: [('arbusto', 5)], 29: [('rupestre', 25)]}
rz = np.random.default_rng(11); CEL = 4.0; zn = 0
ax_ = np.arange(X0, X1, CEL); az_ = np.arange(Z0, Z1, CEL); qx, qz = np.meshgrid(ax_, az_); qx = qx.ravel() + rz.uniform(0, CEL, qx.size); qz = qz.ravel() + rz.uniform(0, CEL, qz.size)
wq = map_coordinates(ZW, [(qz - Z0) / PS, (qx - X0) / PS], order=1, mode='nearest'); ok = wq >= .5; qx, qz = qx[ok], qz[ok]
ii = np.clip(((qz - Z0) * S).astype(int), 0, H_ - 1); jj = np.clip(((qx - X0) * S).astype(int), 0, W_ - 1)
aq = map_coordinates(agua.astype(float), [(qz - Z0) / PS, (qx - X0) / PS], order=1) > .01
livre = ~BL[ii, jj] & ~aq & (pin0[ii, jj, 0] <= 115) & (pin0[ii, jj, 1] < 120) & (pis[ii, jj].sum(-1) < 60); qx, qz = qx[livre], qz[livre]
cq = classe(qx, qz); uq = rz.uniform(0, 1, qx.size); ac = np.zeros(qx.size)
for k, lst in DENS.items():
    m = cq == k
    for nome, dens in lst:
        p = dens * .5 * CEL * CEL / 1e4; sel = m & (uq >= ac) & (uq < ac + p); ac[m] += p
        mod, s0, s1 = MODELO[nome]
        for x, z in zip(qx[sel], qz[sel]):
            mapa['plantas'][mod].append([round(float(x), 2), round(alt(x, z) - .05, 2), round(float(z), 2), round(float(rz.uniform(0, 6.28)), 2), round(float(rz.uniform(s0, s1)), 2)])
            zn += 1
print('plantas do zoneamento MapBiomas:', zn)
arv = d['arv']; rng = np.random.default_rng(3); nar = 0
for x, y, topo, r, clara in arv:
    ax, az = b2m(x, y); ax, az = geo.dobra(ax, az); ax, az = float(ax), float(az)
    if not (X0 + 2 < ax < X1 - 2 and Z0 + 2 < az < Z1 - 2): continue
    hb = float(map_coordinates(HB, [[y - hy[0]], [x - hx[0]]], order=1)[0]); h = max(2.5, topo - hb)
    tipo = 'natureza/Arvore_' + ('B' if clara else 'AC'[nar % 2])
    mapa['plantas'][tipo].append([round(ax, 2), round(alt(ax, az), 2), round(az, 2), round(float(rng.uniform(0, 6.28)), 2), round(float(min(3.2, max(0.7, h / 3.9))), 2)])
    nar += 1
mapa['malhas'] = ind
json.dump(mapa, open(G + '/data/mapa.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('plantas tiradas da vila', tir, '| árvores da vila 3D', nar, '| placas antigas tiradas', pl0 - len(mapa['placas']))

his = lj('data/historia.json')
for k, l in his['lugares'].items():
    ponto3(l)
    for c in l.get('coisas', []): ponto3(c)
gj('data/historia.json', his)
npcs = lj('data/npcs.json')
for k, n in npcs.items():
    if isinstance(n, dict) and 'x' in n: n['x'], n['z'] = [round(a, 2) for a in solta(n['x'], n['z'], largo=True)[:2]]
gj('data/npcs.json', npcs)
car = lj('data/carros.json')
for v_ in car['voltas']: v_['pontos'] = [[round(a, 2) for a in solta(x, z, True)[:2]] for x, z in v_['pontos']]
car['passeios'] = [[[round(a, 2) for a in solta(x, z)[:2]] for x, z in r] for r in car['passeios']]
for c in car['parados']: c['x'], c['z'] = [round(a, 2) for a in solta(c['x'], c['z'], True)[:2]]
gj('data/carros.json', car)
esp = lj('data/espalhados.json'); esp['lixo'] = [ponto3(p) for p in esp['lixo']]
esp['animais'] = {k: [list(solta(x, z)[:2]) for x, z in L] for k, L in esp['animais'].items()}; gj('data/espalhados.json', esp)
che = lj('data/chefes.json')
for k, c in che.items():
    c['x'], c['z'] = [round(a, 2) for a in solta(c['x'], c['z'])[:2]]; c['lugares'] = [[round(a, 2) for a in solta(x, z)[:2]] for x, z in c.get('lugares', [])]
gj('data/chefes.json', che)
print('pontos tirados de dentro das casas:', mov['pontos'])
np.save(V + '/mascara_vila.npy', np.stack([M_CASA, M_RUA]))
