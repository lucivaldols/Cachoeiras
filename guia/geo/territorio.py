"""Empacota os dados reais de Itaitu para o jogo ler: data/territorio.json + data/territorio.bin.

Entrada: Jogo_Godot/assets/environment/itaitu/ (gerado por mapbiomas.py e curvas.py).
Uso: py -X utf8 -I guia/geo/territorio.py

territorio.bin = gzip de grades uint8 (NZ linhas x NX colunas, linha = z), nesta ordem:
cobertura de cada ano de "anos_cobertura", fogo (0/1) de cada ano de "anos_fogo", vezes que queimou, último ano (ano-1900).
"""
import os, json, gzip
import numpy as np
from PIL import Image
from skimage.measure import approximate_polygon

AQ = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQ))
ENV = os.path.join(RAIZ, 'Jogo_Godot', 'assets', 'environment', 'itaitu')
DATA = os.path.join(RAIZ, 'Jogo_Godot', 'data')
# Cores do jogo para cada grupo e classe (paleta própria, inspirada na legenda do MapBiomas; não é a oficial)
CORES = {3: '1f8d49', 4: '7dc975', 5: '04381d', 6: '026975', 7: '02d659', 9: '7a5900', 11: '519799', 12: 'd6bc74', 13: 'd89f5c', 15: 'edde8e',
         21: 'ffefc3', 23: 'ffa07a', 24: 'd4271e', 25: 'db4d4f', 29: 'ffaa5f', 30: '9c0027', 33: '2532e4', 31: '091077', 41: 'f5b3c8', 77: 'b9d98e'}
GRUPO_NOME = {'mata': 'Mata', 'savana': 'Cerrado e caatinga arbustiva', 'campo': 'Campo nativo', 'rocha': 'Afloramento rochoso',
              'uso': 'Pasto e roça', 'urbano': 'Área urbana', 'agua': 'Água', 'outro': 'Outros'}


def ler(nome):
    return np.array(Image.open(os.path.join(ENV, nome)))


def main():
    ind = json.load(open(os.path.join(ENV, 'metadata', 'indice.json'), encoding='utf-8'))
    nx, nz = ind['grade']['tamanho']
    grades, anos = [], []
    resumo = {}
    for a in ind['cobertura']:
        g = ler(f'land_cover/cobertura_{a}.png'); assert g.shape == (nz, nx), g.shape
        grades.append(g); anos.append(a)
        m = json.load(open(os.path.join(ENV, 'metadata', f'cobertura_{a}.json'), encoding='utf-8'))
        resumo[str(a)] = dict(nativa=m['nativa_pct'], grupos=m['grupos_pct'])
    presentes = sorted(set(int(c) for g in grades for c in np.unique(g)))
    fogo = {}
    for a in ind['fogo_ano']:
        g = ler(f'fire_history/fogo_ano_{a}.png'); grades.append((g > 0).astype(np.uint8))
        fogo[str(a)] = round(100 * float((g > 0).mean()), 1)
    grades += [ler('fire_history/fogo_frequencia.png'), ler('fire_history/fogo_ultimo_ano.png')]
    cru = np.stack(grades).astype(np.uint8).tobytes()
    with open(os.path.join(DATA, 'territorio.bin'), 'wb') as f: f.write(gzip.compress(cru, 9, mtime=0))
    leg = json.load(open(os.path.join(ENV, 'metadata', 'cobertura_2025.json'), encoding='utf-8'))  # só para conferir a coleção
    legenda = {str(c): dict(nome=ind['legenda'][str(c)]['nome'], grupo=ind['legenda'][str(c)]['grupo'], cor=CORES.get(c, '888888')) for c in presentes if c != 0}
    # curvas de nível: menos pontos (tolerância de 1,5 m) para desenhar leve no celular
    cv = json.load(open(os.path.join(ENV, 'terrain', 'curvas_nivel.json'), encoding='utf-8'))
    curvas = []
    for l in cv['linhas']:
        p = approximate_polygon(np.array(l['pontos']), tolerance=1.5)
        if len(p) >= 2: curvas.append(dict(cota=l['cota'], mestra=l['mestra'], p=np.round(p, 1).ravel().tolist()))
    sem = ind.get('fogo_anos_sem_cicatriz', [])
    freq = grades[-2]
    out = dict(
        versao=1, grade=ind['grade'], bin=dict(tamanho=len(cru), ordem='cobertura por ano, fogo por ano, vezes, ultimo_ano-1900'),
        anos_cobertura=anos, anos_fogo=ind['fogo_ano'], anos_sem_cicatriz=sem, anos_consultados=ind.get('fogo_anos_consultados', []),
        legenda=legenda, grupos=GRUPO_NOME, resumo=resumo, fogo_pct=fogo,
        fogo_total=dict(area_pct=round(100 * float((freq > 0).mean()), 1), anos=sorted({int(v) + 1900 for v in np.unique(grades[-1]) if v})),
        curvas=curvas, curvas_info=dict(equidistancia=cv['equidistancia_m'], min=cv['altitude_min'], max=cv['altitude_max']),
        credito_mapbiomas=ind['credito'], colecao_cobertura=leg['colecao'],
        credito_dem='Copernicus DEM GLO-30 © DLR e.V. 2010-2014 e © Airbus Defence and Space GmbH 2014-2018, fornecido no âmbito do COPERNICUS pela União Europeia e ESA',
        aviso='Cada quadrado é uma célula de 30 m do MapBiomas. O mapa do jogo encurta o oeste e o norte, então as distâncias não são exatas.',
        selo_real='Dado real · MapBiomas', selo_simulacao='Simulação educativa')
    json.dump(out, open(os.path.join(DATA, 'territorio.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('ok', len(anos), 'anos de cobertura,', len(fogo), 'de fogo,', len(curvas), 'curvas;',
          os.path.getsize(os.path.join(DATA, 'territorio.bin')), 'bytes bin,', os.path.getsize(os.path.join(DATA, 'territorio.json')), 'bytes json; classes', presentes)


if __name__ == '__main__':
    main()
