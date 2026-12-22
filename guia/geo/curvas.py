"""Curvas de nível de Itaitu a partir do Copernicus DEM GLO-30 (ESA), em coordenadas do jogo.

Uso: py -X utf8 -I guia/geo/curvas.py [caminho do .tif] [equidistância_m]
Baixar o bloco (livre, sem cadastro, 42 MB):
https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S12_00_W041_00_DEM/Copernicus_DSM_COG_10_S12_00_W041_00_DEM.tif
Saída: Jogo_Godot/assets/environment/itaitu/terrain/ (curvas_nivel.json, altitude.png, curvas_preview.png).
"""
import sys, os, json, zlib, datetime
import numpy as np, tifffile
from PIL import Image
from scipy.ndimage import map_coordinates
from skimage.measure import find_contours

AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import geo
RAIZ = os.path.dirname(os.path.dirname(AQ))
SAIDA = os.path.join(RAIZ, 'Jogo_Godot', 'assets', 'environment', 'itaitu', 'terrain')
OX, OZ, LX, LZ = -480.0, -480.0, 882.0, 762.0      # mesmo terreno do jogo (mapbiomas.py)
PASSO = 3.0                                        # grade da curva, em metros do jogo
TIF = 'C:/Users/Lucivaldo/Downloads/dem_copernicus/Copernicus_DSM_COG_10_S12_00_W041_00_DEM.tif'


def bloco_float(fh, off, cnt, tw, th):
    """Bloco float32 Deflate com preditor de ponto flutuante (TIFF predictor 3)."""
    fh.seek(off); b = np.frombuffer(zlib.decompress(fh.read(cnt)), np.uint8).reshape(th, tw * 4)
    b = np.cumsum(b, axis=1, dtype=np.uint8)                       # desfaz a diferença horizontal dos bytes
    return np.ascontiguousarray(b.reshape(th, 4, tw).transpose(0, 2, 1)).view('>f4').reshape(th, tw).astype(np.float32)


def le_janela(arq, lon_min, lon_max, lat_min, lat_max):
    """Lê só os blocos do DEM que cobrem a janela. Devolve (altitudes, lon0, lat0, passo)."""
    with tifffile.TiffFile(arq) as tf:
        p = tf.pages[0]; sx, sy = p.tags[33550].value[:2]; tp = p.tags[33922].value
        lon0, lat0 = tp[3] - tp[0] * sx, tp[4] + tp[1] * sy
        if p.dtype != np.float32 or p.compression.name != 'ADOBE_DEFLATE' or p.predictor != 3 or not p.is_tiled:
            return p.asarray(), lon0, lat0, sx       # outro formato: deixa o tifffile tentar
        H, W = p.shape; tw, th = p.tilewidth, p.tilelength; nc = -(-W // tw)
        c0, c1 = int((lon_min - lon0) / sx) // tw, int((lon_max - lon0) / sx) // tw
        r0, r1 = int((lat0 - lat_max) / sy) // th, int((lat0 - lat_min) / sy) // th
        out = np.zeros(((r1 - r0 + 1) * th, (c1 - c0 + 1) * tw), np.float32)
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                k = r * nc + c
                out[(r - r0) * th:(r - r0 + 1) * th, (c - c0) * tw:(c - c0 + 1) * tw] = bloco_float(tf.filehandle, p.dataoffsets[k], p.databytecounts[k], tw, th)
        return out, lon0 + c0 * tw * sx, lat0 - r0 * th * sy, sx


def main(arq=TIF, eq=10.0):
    x = OX + np.arange(0, LX + 1e-6, PASSO); z = OZ + np.arange(0, LZ + 1e-6, PASSO)
    X, Z = np.meshgrid(x, z); rx, rz = geo.desdobra(X, Z)
    LON, LAT = geo.LO + rx / geo.MX, geo.LA - rz / geo.MZ
    A, lon0, lat0, d = le_janela(arq, LON.min() - .002, LON.max() + .002, LAT.min() - .002, LAT.max() + .002)
    # Copernicus: o valor vale para o centro do pixel (PixelIsPoint) -> índice = (lon - lon0)/d
    alt = map_coordinates(A, [(lat0 - LAT) / d, (LON - lon0) / d], order=1, mode='nearest')
    if not np.isfinite(alt).all() or alt.min() < 0: raise SystemExit('DEM com buraco na área do jogo')
    niveis = np.arange(np.ceil(alt.min() / eq) * eq, alt.max(), eq)
    linhas = []
    for n in niveis:
        for c in find_contours(alt, n):
            if len(c) < 4: continue
            pts = np.round(np.stack([OX + c[:, 1] * PASSO, OZ + c[:, 0] * PASSO], 1), 1)   # [x, z] do jogo
            linhas.append(dict(cota=int(n), mestra=bool(n % (5 * eq) == 0), pontos=pts.tolist()))
    os.makedirs(SAIDA, exist_ok=True)
    velho = geo.dem(X.ravel(), Z.ravel()).reshape(X.shape)          # DEM que o jogo já usa, para comparar
    dif = alt - velho
    meta = dict(fonte='Copernicus DEM GLO-30 (ESA / Copernicus), https://dataspace.copernicus.eu',
                licenca='Licença Copernicus DEM GLO-30: uso livre com crédito "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved"',
                arquivo_original=os.path.basename(arq), processado_em=datetime.date.today().isoformat(),
                aviso='É um modelo de superfície (DSM): em mata fechada e telhados a cota inclui a altura das copas e casas. Resolução ~30 m; as curvas são suavizadas pela interpolação. Coordenadas no mapa do jogo, que encurta o oeste e o norte (guia/geo/geo.py).',
                equidistancia_m=eq, mestra_a_cada_m=5 * eq, altitude_min=round(float(alt.min()), 1), altitude_max=round(float(alt.max()), 1),
                grade=dict(origem=[OX, OZ], passo_m=PASSO, tamanho=[len(x), len(z)]),
                comparacao_dem_do_jogo=dict(media_m=round(float(dif.mean()), 1), desvio_m=round(float(dif.std()), 1), max_abs_m=round(float(np.abs(dif).max()), 1)),
                curvas=len(linhas))
    json.dump(dict(**meta, linhas=linhas), open(os.path.join(SAIDA, 'curvas_nivel.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(meta, open(os.path.join(SAIDA, 'curvas_nivel_ficha.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # altitude em 16 bits: valor = (altitude - 400) * 50  ->  0,02 m por passo
    Image.fromarray(np.clip((alt - 400) * 50, 0, 65535).astype(np.uint16)).save(os.path.join(SAIDA, 'altitude.png'))
    print(json.dumps(meta, ensure_ascii=False, indent=1)[:900])
    return alt, linhas, meta


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0] if a else TIF, float(a[1]) if len(a) > 1 else 10.0)
