"""MapBiomas (GeoTIFF baixado da plataforma) -> máscaras pequenas nas coordenadas do jogo.

Uso:  py -X utf8 -I guia/geo/mapbiomas.py [pasta_dos_tif]
      (padrão: C:/Users/Lucivaldo/Downloads/mapbiomas_itaitu)

Cada pixel da saída é um quadrado de PASSO metros do jogo. O valor é lido do pixel de 30 m do MapBiomas
que fica embaixo (vizinho mais próximo), passando pela mesma deformação do mapa (geo.desdobra).
Não inventa detalhe: vários pixels da saída repetem a mesma célula de 30 m.
Saída em Jogo_Godot/assets/environment/itaitu/{land_cover,fire_history,metadata}/.
"""
import sys, os, re, json, glob, datetime
import numpy as np, tifffile
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SAIDA = os.path.join(RAIZ, 'Jogo_Godot', 'assets', 'environment', 'itaitu')
OX, OZ, LX, LZ, PASSO = -480.0, -480.0, 882.0, 762.0, 6.0   # área do terreno (data/mapa.json: origem, células × passo 2)
NX, NZ = int(LX / PASSO), int(LZ / PASSO)

# Legenda da Coleção 11, conferida no .aux.xml do GeoTIFF baixado (código -> nome, grupo do jogo). Grupos: mata, savana, campo, rocha, uso, urbano, agua, outro
CLASSES = {
    3: ('Formação Florestal', 'mata'), 4: ('Formação Savânica', 'savana'), 5: ('Mangue', 'mata'), 6: ('Floresta Alagável', 'mata'),
    7: ('Savana Alagada (beta)', 'savana'), 77: ('Formação Herbáceo Arbustiva (beta)', 'campo'), 84: ('Marisma (beta)', 'campo'),
    91: ('Parque eólico (beta)', 'uso'),
    49: ('Restinga Arbórea', 'mata'), 11: ('Campo Alagado e Área Pantanosa', 'campo'), 12: ('Formação Campestre', 'campo'),
    32: ('Apicum', 'outro'), 29: ('Afloramento Rochoso', 'rocha'), 50: ('Restinga Herbácea ou Arbustiva', 'campo'), 13: ('Outras Formações não Florestais', 'campo'),
    15: ('Pastagem', 'uso'), 9: ('Silvicultura', 'uso'), 39: ('Soja', 'uso'), 20: ('Cana', 'uso'), 40: ('Arroz', 'uso'), 62: ('Algodão (beta)', 'uso'),
    41: ('Outras Lavouras Temporárias', 'uso'), 46: ('Café', 'uso'), 47: ('Citrus', 'uso'), 35: ('Dendê', 'uso'), 48: ('Outras Lavouras Perenes', 'uso'),
    21: ('Mosaico de Usos', 'uso'), 23: ('Praia, Duna e Areal', 'outro'), 24: ('Área Urbanizada', 'urbano'), 30: ('Mineração', 'uso'),
    75: ('Usina Fotovoltaica', 'uso'), 25: ('Outras Áreas não Vegetadas', 'outro'), 33: ('Rio, Lago e Oceano', 'agua'), 31: ('Aquicultura', 'agua'),
    27: ('Não Observado', 'outro'), 0: ('Sem dado', 'outro'),
}
NATIVA = {'mata', 'savana', 'campo', 'rocha'}


def _lzw(buf):
    """Decodificador LZW do TIFF (MSB, códigos 9 a 12 bits)."""
    out = bytearray(); tab = [bytes([i]) for i in range(256)] + [b'', b'']; bits = 9; pos = 0; prev = None; n = len(buf) * 8
    while pos + bits <= n:
        i = pos >> 3; v = int.from_bytes(buf[i:i + 3].ljust(3, b'\0'), 'big'); cod = (v >> (24 - (pos & 7) - bits)) & ((1 << bits) - 1); pos += bits
        if cod == 256: tab = tab[:258]; bits = 9; prev = None; continue
        if cod == 257: break
        if prev is None: ent = tab[cod]
        else:
            ent = tab[cod] if cod < len(tab) else prev + prev[:1]
            tab.append(prev + ent[:1])
        out += ent; prev = ent
        if len(tab) + 1 >= (1 << bits) and bits < 12: bits += 1
    return bytes(out)


def le_lzw(tf, p):
    """Monta a imagem uint8 de 1 banda, em blocos ou faixas, comprimida em LZW (preditor 1 ou 2)."""
    if p.dtype != np.uint8 or p.predictor not in (1, 2) or p.compression.name != 'LZW': raise ValueError(f'formato não suportado: {p.dtype} {p.compression.name} pred {p.predictor}')
    H, W = p.shape[:2]; fh = tf.filehandle
    tw, th = (p.tilewidth, p.tilelength) if p.is_tiled else (W, p.rowsperstrip or H)
    img = np.zeros((-(-H // th) * th, -(-W // tw) * tw), np.uint8); por_linha = -(-W // tw)
    for k, (off, cnt) in enumerate(zip(p.dataoffsets, p.databytecounts)):
        fh.seek(off); d = np.frombuffer(_lzw(fh.read(cnt)), np.uint8)
        r, c = divmod(k, por_linha); bloco = np.zeros(tw * th, np.uint8); bloco[:min(d.size, bloco.size)] = d[:bloco.size]
        bloco = bloco.reshape(th, tw)
        if p.predictor == 2: bloco = np.cumsum(bloco, axis=1, dtype=np.uint8)   # diferença horizontal, soma em módulo 256
        img[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = bloco
    return img[:H, :W]


def georef(arq):
    """Lê a posição do GeoTIFF: (lon0, lat0, dlon, dlat, epsg, dados)."""
    with tifffile.TiffFile(arq) as tf:
        p = tf.pages[0]; tags = p.tags
        if 33550 not in tags or 33922 not in tags:
            raise ValueError('sem georreferência (ModelPixelScale/ModelTiepoint)')
        sx, sy = tags[33550].value[:2]; tp = tags[33922].value
        i0, j0, lon0, lat0 = tp[0], tp[1], tp[3], tp[4]
        epsg = None
        if 34735 in tags:
            k = tags[34735].value
            for n in range(k[3]):
                cod, _, _, val = k[4 + 4 * n: 8 + 4 * n]
                if cod in (2048, 3072): epsg = val
        try: dados = p.asarray()
        except ValueError:   # LZW sem imagecodecs: decodifica aqui (o Pillow falha em LZW com blocos)
            dados = le_lzw(tf, p)
    if dados.ndim == 3: dados = dados[..., 0] if dados.shape[-1] < dados.shape[0] else dados[0]
    if epsg not in (4326, 4674, None):
        raise ValueError(f'projeção EPSG:{epsg} não suportada (esperado 4326 ou 4674, em graus)')
    return lon0 - i0 * sx, lat0 + j0 * sy, sx, sy, epsg, dados


def grade_lonlat():
    """Longitude e latitude do centro de cada pixel da saída."""
    x = OX + (np.arange(NX) + 0.5) * PASSO; z = OZ + (np.arange(NZ) + 0.5) * PASSO
    X, Z = np.meshgrid(x, z)
    rx, rz = geo.desdobra(X, Z)
    return geo.LO + rx / geo.MX, geo.LA - rz / geo.MZ


def amostra(arq):
    lon0, lat0, dlon, dlat, epsg, d = georef(arq)
    LON, LAT = grade_lonlat()
    col = np.floor((LON - lon0) / dlon).astype(int); lin = np.floor((lat0 - LAT) / dlat).astype(int)
    fora = (col < 0) | (lin < 0) | (col >= d.shape[1]) | (lin >= d.shape[0])
    if fora.all(): raise ValueError('o arquivo não cobre Itaitu')
    v = d[np.clip(lin, 0, d.shape[0] - 1), np.clip(col, 0, d.shape[1] - 1)].astype(np.int64)
    v[fora] = 0
    return v, dict(epsg=epsg or 4326, resolucao_graus=[dlon, dlat], resolucao_m=round(dlon * geo.MX, 1), cobre_tudo=bool(~fora.any()))


def tipo_e_ano(nome):
    b = os.path.basename(nome).lower(); anos = [int(a) for a in re.findall(r'(?<!\d)(19[89]\d|20[0-4]\d)(?!\d)', b)]
    if 'frequ' in b: return 'fogo_frequencia', None
    if 'ultim' in b or 'last' in b: return 'fogo_ultimo_ano', None
    if 'fogo' in b or 'fire' in b or 'queim' in b or 'burn' in b: return 'fogo_ano', (anos[-1] if anos else None)
    return 'cobertura', (anos[-1] if anos else None)


def ficha(arq, tipo, ano, info, extra):
    col = 'MapBiomas Fogo, Coleção 5.1 (cicatrizes anuais de fogo)' if tipo.startswith('fogo') else 'MapBiomas Brasil, Coleção 11 (cobertura e uso da terra, 30 m)'
    return dict(camada=tipo, ano=ano, fonte='Projeto MapBiomas, https://brasil.mapbiomas.org', colecao=col, licenca='CC BY 4.0',
                arquivo_original=os.path.basename(arq), baixado_em=datetime.date.fromtimestamp(os.path.getmtime(arq)).isoformat(),
                processado_em=datetime.date.today().isoformat(), grade=dict(origem=[OX, OZ], passo_m=PASSO, tamanho=[NX, NZ]),
                aviso='A célula real tem cerca de 30 m; o mapa do jogo encurta o oeste e o norte (guia/geo/geo.py).', **info, **extra)


def resumo_cobertura(v):
    cods, n = np.unique(v, return_counts=True); tot = n.sum()
    por = {int(c): round(100 * k / tot, 1) for c, k in zip(cods, n)}
    grupos = {}
    for c, p in por.items(): g = CLASSES.get(c, ('?', 'outro'))[1]; grupos[g] = round(grupos.get(g, 0) + p, 1)
    desconhecidos = [c for c in por if c not in CLASSES]
    return dict(classes_pct=por, grupos_pct=grupos, nativa_pct=round(sum(p for g, p in grupos.items() if g in NATIVA), 1), codigos_desconhecidos=desconhecidos)


def processa(*pastas, anos_fogo=None):
    """anos_fogo=(1985, 2025): anos pedidos na plataforma; os que vierem sem arquivo de fogo ficam como 'sem cicatriz mapeada'."""
    arqs = sorted(a for pasta in pastas for a in glob.glob(os.path.join(pasta, '*.tif')) + glob.glob(os.path.join(pasta, '*.tiff')))
    if not arqs: sys.exit(f'nenhum .tif em {pastas}')
    for s in ('land_cover', 'fire_history', 'metadata'): os.makedirs(os.path.join(SAIDA, s), exist_ok=True)
    indice = dict(cobertura=[], fogo_ano=[], fogo_frequencia=False, fogo_ultimo_ano=False, grade=dict(origem=[OX, OZ], passo_m=PASSO, tamanho=[NX, NZ]),
                  legenda={str(c): dict(nome=n, grupo=g) for c, (n, g) in CLASSES.items()}, credito='Projeto MapBiomas – Coleção 11 de Cobertura e Uso da Terra e Coleção 5.1 do MapBiomas Fogo, https://brasil.mapbiomas.org (CC BY 4.0)')
    problemas = []; queima = {}
    for arq in arqs:
        tipo, ano = tipo_e_ano(arq)
        try: v, info = amostra(arq)
        except Exception as e: problemas.append(f'{os.path.basename(arq)}: {e}'); continue
        if tipo in ('cobertura', 'fogo_ano') and ano is None: problemas.append(f'{os.path.basename(arq)}: sem ano no nome'); continue
        if tipo == 'cobertura':
            r = resumo_cobertura(v); nome = f'land_cover/cobertura_{ano}'
            Image.fromarray(v.astype(np.uint8)).save(os.path.join(SAIDA, nome + '.png'))
            indice['cobertura'].append(ano); extra = r
            if r['codigos_desconhecidos']: problemas.append(f'{os.path.basename(arq)}: códigos fora da legenda {r["codigos_desconhecidos"]}')
        else:
            if tipo == 'fogo_ultimo_ano':   # guarda anos como (ano - 1900), 0 = nunca queimou
                vv = np.where(v > 1900, v - 1900, 0); extra = dict(anos=sorted(int(a) for a in np.unique(v[v > 1900])))
            elif tipo == 'fogo_frequencia':
                vv = np.clip(v, 0, 255); extra = dict(maximo=int(vv.max()), area_queimada_pct=round(100 * float((vv > 0).mean()), 1))
            else:
                vv = (v > 0).astype(np.int64); extra = dict(area_queimada_pct=round(100 * float(vv.mean()), 1)); queima[ano] = vv
            nome = f'fire_history/{tipo}' + (f'_{ano}' if ano else '')
            Image.fromarray(vv.astype(np.uint8)).save(os.path.join(SAIDA, nome + '.png'))
            if tipo == 'fogo_ano': indice['fogo_ano'].append(ano)
            else: indice[tipo] = True
        if not info['cobre_tudo']: problemas.append(f'{os.path.basename(arq)}: não cobre toda a área (bordas ficaram sem dado)')
        json.dump(ficha(arq, tipo, ano, info, extra), open(os.path.join(SAIDA, 'metadata', os.path.basename(nome) + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('ok', os.path.basename(arq), '->', nome, extra.get('nativa_pct', ''), flush=True)
    if queima:   # frequência e último ano calculados aqui a partir dos mapas anuais
        anos = sorted(queima); pilha = np.stack([queima[a] for a in anos])
        freq = pilha.sum(0); ult = np.zeros_like(freq)
        for a in anos: ult = np.where(queima[a] > 0, a - 1900, ult)
        base = dict(fonte='Projeto MapBiomas, https://brasil.mapbiomas.org', colecao='MapBiomas Fogo, Coleção 5.1 (cicatrizes anuais de fogo)', licenca='CC BY 4.0',
                    derivado_de=[f'fogo_ano_{a}' for a in anos], processado_em=datetime.date.today().isoformat(), grade=dict(origem=[OX, OZ], passo_m=PASSO, tamanho=[NX, NZ]),
                    aviso='Calculado pelo jogo somando os mapas anuais do MapBiomas Fogo; não é um produto pronto do MapBiomas.')
        for tipo, arr, extra in (('fogo_frequencia', np.clip(freq, 0, 255), dict(maximo=int(freq.max()), area_queimada_pct=round(100 * float((freq > 0).mean()), 1))),
                                 ('fogo_ultimo_ano', ult, dict(anos=sorted(int(a) + 1900 for a in np.unique(ult[ult > 0])), codificacao='ano - 1900; 0 = sem fogo mapeado'))):
            if indice[tipo]: continue   # já veio pronto da plataforma
            Image.fromarray(arr.astype(np.uint8)).save(os.path.join(SAIDA, 'fire_history', tipo + '.png')); indice[tipo] = True
            json.dump(dict(camada=tipo, **base, **extra), open(os.path.join(SAIDA, 'metadata', tipo + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('ok derivado ->', tipo, extra, flush=True)
    if anos_fogo:
        indice['fogo_anos_consultados'] = list(anos_fogo)
        indice['fogo_anos_sem_cicatriz'] = [a for a in range(anos_fogo[0], anos_fogo[1] + 1) if a not in queima]
        indice['fogo_nota'] = 'Anos sem cicatriz: a plataforma informou que não há cicatriz de fogo mapeada no distrito de Itaitu nesse ano.'
    indice['cobertura'].sort(); indice['fogo_ano'].sort(); indice['problemas'] = problemas
    json.dump(indice, open(os.path.join(SAIDA, 'metadata', 'indice.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for p in problemas: print('PROBLEMA', p)
    return indice


if __name__ == '__main__':
    args = sys.argv[1:]; anos = None
    if '--fogo-anos' in args:
        i = args.index('--fogo-anos'); anos = tuple(int(x) for x in args[i + 1].split('-')); del args[i:i + 2]
    processa(*(args or ['C:/Users/Lucivaldo/Downloads/mapbiomas_itaitu']), anos_fogo=anos)
