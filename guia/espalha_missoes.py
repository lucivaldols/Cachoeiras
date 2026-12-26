"""Espalha os pontos de missão de natureza pelas 4 trilhas reais das cachoeiras (26/12/2026, pedido do Lucivaldo).
Antes: 28 dos 86 pontos a menos de 100 m da praça e uns 15 empilhados num pedaço só da trilha do oeste; Véu de Noiva
e Arapongas sem missão. Pontos da história da vila (igreja, placas, casarão...) ficam onde estão: são lugares reais.
Cada ponto vai para uma fração do comprimento da trilha, 5 m ao lado dela (lados alternados), e leva junto a placa e
as coisas dele. A ordem segue a sequência das missões (a primeira de cada cadeia fica mais perto da vila).
Rodar depois do mundo_glb.py (ele reescreve historia.json a partir do mapa antigo):  py -I guia/espalha_missoes.py
Pode rodar de novo: a posição sai só da tabela. Cópia do antes em guia/v/antes_espalha_*.json (só na primeira vez)."""
import os, sys, json, math, shutil
import numpy as np

D = os.path.dirname(os.path.abspath(__file__)); DD = os.path.join(D, '..', 'Jogo_Godot', 'data')
TRILHAS = 'C:/Users/Lucivaldo/Desktop/itaitu/Vila_Itaitu_3D/dados/trilhas.json'
# trilha: 0 Coxinho (1,4 km), 1 Véu de Noiva (2,2 km), 2 Piancó (2,9 km), 3 Arapongas (5,1 km)
TABELA = {
    # Coxinho: bichos, nascentes e água (missões do começo)
    'caatinga': (0, .18), 'm_trilha_bichos': (0, .30), 'nascente_2': (0, .45), 'queimada_1': (0, .55),
    'nascente_3': (0, .62), 'm_clareira': (0, .70), 'm_fonte': (0, .80), 'poco_escuro': (0, .90),
    # Véu de Noiva: a mata, a pedra contada em capítulos e os rios
    'm_taboca': (1, .17), 'mata': (1, .25), 'm_nascente_mata': (1, .32), 'm_devoniano': (1, .40), 'm_savana': (1, .46),
    'm_f_corrego': (1, .53), 'm_f_rio_ouro': (1, .60), 'm_f_cruz': (1, .67), 'm_f_meio': (1, .74), 'm_f_paciencia': (1, .81),
    'm_marinheira': (1, .87), 'm_cafundo': (1, .92), 'm_sonhos': (1, .97),
    # Piancó: a serra alta, depois do trecho que divide com o Coxinho (crista, mirante, campo rupestre, sempre-vivas, paredão)
    'm_crista': (2, .40), 'mirante': (2, .45), 'm_topo': (2, .50), 'sempre_viva_1': (2, .55), 'sempre_viva_2': (2, .60),
    'sempre_viva_3': (2, .65), 'sempre_viva_4': (2, .70), 'm_polinizadores': (2, .74), 'queimada_3': (2, .78),
    'm_coroa': (2, .82), 'campo_rupestre': (2, .86), 'm_craton': (2, .90), 'paredao': (2, .94),
    # Arapongas: a trilha longa
    'queimada_2': (3, .20), 'garimpo': (3, .35), 'gruta': (3, .55),
}
LADO = 5.0      # 5 m do meio da trilha: a estrada de terra tem 6 m de largura, a placa fica 2 m fora dela
# textos das missões que apontavam o lugar antigo ("a oeste", "rio acima da ponte", escada da torre que saiu do mapa)
TEXTOS = {
    'mirante': {"andamento": "O mirante fica na trilha do Piancó, no alto da serra. Siga a linha amarela do mapa.", "oferta": "Do mirante a gente vê fumaça de longe. Vá até ele, na trilha do Piancó, e olhe a serra por mim."},
    'castelo_dagua': {"andamento": "Duas nascentes ficam na trilha do Coxinho; a outra, perto da vila, a oeste. Siga a luz."},
    'agua_escura': {"andamento": "Fica no fim da trilha do Coxinho, perto da cachoeira."},
    'tres_biomas': {"andamento": "Caatinga e campo de pedra: trilha do Coxinho e do Piancó. Mata: trilha do Véu de Noiva."},
    'sempre_vivas': {"andamento": "Ficam na trilha do Piancó, no alto, depois do mirante."},
    'guardiao': {"andamento": "São os lugares dos focos de fogo: nas trilhas do Coxinho, do Piancó e das Arapongas, e um perto da vila."},
    'ouro': {"andamento": "O garimpo velho fica na trilha das Arapongas."},
    'pedra_antiga': {"andamento": "O paredão fica no fim da trilha do Piancó, perto da cachoeira.", "oferta": "Estas pedras viram o oxigênio aparecer no ar. Vá até o paredão, no fim da trilha do Piancó, de quartzito e encoste a mão nele."},
    'megafauna': {"andamento": "A gruta fica na trilha das Arapongas, depois do garimpo."},
    'cinzas': {"andamento": "Fica na trilha do Coxinho, depois da segunda nascente."},
    'bahia_bebe': {"andamento": "Fica na trilha do Coxinho, depois da terceira nascente."},
    'dois_rios': {"andamento": "Ficam no fim da trilha do Véu de Noiva, uma perto da outra."},
    'sonhos': {"andamento": "Fica no fim da trilha do Véu de Noiva.", "oferta": "Tem cachoeira com nome de sonho. Siga a trilha do Véu de Noiva até o fim e ache a placa."},
    'crista': {"andamento": "Fica na trilha do Piancó, perto do mirante."},
    'craton': {"andamento": "Fica no fim da trilha do Piancó, perto do paredão."},
    'cinco_formacoes': {"andamento": "As cinco placas ficam em fila na trilha do Véu de Noiva."},
    'devoniano': {"andamento": "Fica na trilha do Véu de Noiva, na mata."},
    'savana': {"andamento": "Fica na trilha do Véu de Noiva, logo depois da placa do devoniano."},
    'nove_mil': {"andamento": "O campo rupestre fica na trilha do Piancó, no alto."},
    'jardim_altitude': {"andamento": "Fica na trilha do Piancó, perto do campo rupestre."},
    'polinizadores': {"andamento": "Fica na trilha do Piancó, depois das sempre-vivas."},
    'trilha_bichos': {"andamento": "Fica no começo da trilha do Coxinho."},
    'taboca': {"andamento": "Fica no começo da trilha do Véu de Noiva."},
    'sem_subir': {"andamento": "Fica na trilha do Piancó, logo depois do mirante."},
    'sem_parque': {"andamento": "Fica na trilha do Véu de Noiva, na mata.", "oferta": "Tem nascente que ninguém protege por lei. Vá até a placa na mata da trilha do Véu de Noiva."},
}

G = np.load(os.path.join(D, 'v', 'mundo_glb.npz')); H, C = G['H'], G['C'].astype(bool)
OX, OZ, PS = float(G['OX']), float(G['OZ']), float(G['PASSO'])
def hn(x, z):
    fx = min(max((x - OX) / PS, 0), H.shape[1] - 1.001); fz = min(max((z - OZ) / PS, 0), H.shape[0] - 1.001)
    i, j = int(fx), int(fz); fx -= i; fz -= j
    return float((H[j, i] * (1 - fx) + H[j, i + 1] * fx) * (1 - fz) + (H[j + 1, i] * (1 - fx) + H[j + 1, i + 1] * fx) * fz)
def bloqueado(x, z):
    i = int(np.clip((x - OX) / PS, 0, C.shape[1] - 1)); j = int(np.clip((z - OZ) / PS, 0, C.shape[0] - 1))
    return bool(C[j, i])

T = json.load(open(TRILHAS, encoding='utf-8'))
caminhos = []
for tr in (T if isinstance(T, list) else [T[k] for k in sorted(T, key=int)]):
    pts = np.array([[p[0], -p[1]] for p in tr['caminho']], float)      # Blender (x, y) -> jogo (x, z = -y)
    seg = np.hypot(*np.diff(pts, axis=0).T); caminhos.append((tr['nome'], pts, np.concatenate([[0], np.cumsum(seg)])))

def na_trilha(t, f, lado):
    nome, pts, ac = caminhos[t]; s = f * ac[-1]; i = int(np.clip(np.searchsorted(ac, s) - 1, 0, len(pts) - 2))
    a, b = pts[i], pts[i + 1]; L = max(ac[i + 1] - ac[i], 1e-6); p = a + (b - a) * ((s - ac[i]) / L)
    d = (b - a) / L; n = np.array([-d[1], d[0]])
    for sd in (lado, -lado):
        q = p + n * LADO * sd
        if not bloqueado(*q): return q
    return p

TODAS = np.concatenate([np.stack([p[:-1], p[1:]], 1) for _, p, _ in caminhos])      # todos os trechos [a, b]
def longe_da_trilha(x, z, minimo=4.5):
    """placa, flor e pedra ficam a pelo menos 4,5 m do meio de qualquer trilha (na curva caíam em cima dela)"""
    p = np.array([x, z], float)
    for _ in range(4):
        a, b = TODAS[:, 0], TODAS[:, 1]; ab = b - a; l2 = np.maximum((ab ** 2).sum(1), 1e-9)
        t = np.clip(((p - a) * ab).sum(1) / l2, 0, 1); pr = a + ab * t[:, None]; d = np.hypot(*(p - pr).T); k = int(np.argmin(d))
        if d[k] >= minimo: break
        v = p - pr[k]
        if d[k] < 1e-3: v = np.array([-ab[k][1], ab[k][0]])
        p = pr[k] + v / np.linalg.norm(v) * (minimo + .2)
    return float(p[0]), float(p[1])

ARQ = ['historia.json', 'mapa.json', 'missoes.json']
for a in ARQ:
    bk = os.path.join(D, 'v', 'antes_espalha_' + a)
    if not os.path.exists(bk): shutil.copy2(os.path.join(DD, a), bk)
Hj = json.load(open(os.path.join(DD, 'historia.json'), encoding='utf-8'))
Mj = json.load(open(os.path.join(DD, 'mapa.json'), encoding='utf-8'))
L = Hj['lugares']; movidos = []; lado = 1
for nome, (t, f) in TABELA.items():
    q = na_trilha(t, f, lado); lado = -lado; x, z = round(float(q[0]), 2), round(float(q[1]), 2); y = round(hn(x, z), 2)
    if nome in L:
        l = L[nome]; dx, dz = x - l['x'], z - l['z']
        movidos.append((nome, caminhos[t][0], round(l['x']), round(l['z']), round(x), round(z)))
        l['x'], l['y'], l['z'] = x, y, z
        for c in l.get('coisas', []):
            cx, cz = longe_da_trilha(c['x'] + dx, c['z'] + dz)
            c['x'], c['z'] = round(cx, 2), round(cz, 2); c['y'] = round(hn(c['x'], c['z']), 2)
    elif nome in Mj.get('pontos', {}):
        p = Mj['pontos'][nome]; movidos.append((nome, caminhos[t][0], round(p[0]), round(p[2]), round(x), round(z)))
        Mj['pontos'][nome] = [x, y, z]
    else:
        print('AVISO: ponto não existe:', nome)
json.dump(Hj, open(os.path.join(DD, 'historia.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(Mj, open(os.path.join(DD, 'mapa.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
Mi = json.load(open(os.path.join(DD, 'missoes.json'), encoding='utf-8')); nt = 0
for m in Mi:
    if m['id'] in TEXTOS: m.update(TEXTOS[m['id']]); nt += 1
json.dump(Mi, open(os.path.join(DD, 'missoes.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('textos de missão com a trilha certa:', nt)
for m in movidos: print('  %-16s %-26s (%5d,%5d) -> (%5d,%5d)' % m)
print('pontos espalhados:', len(movidos))
# conferência: pontos diferentes a menos de 20 m um do outro
P = {k: (l['x'], l['z']) for k, l in L.items()}
for k, p in Mj.get('pontos', {}).items(): P.setdefault(k, (p[0], p[2]))
perto = [(a, b, round(math.dist(P[a], P[b]), 1)) for i, a in enumerate(P) for b in list(P)[i + 1:] if math.dist(P[a], P[b]) < 20 and (a in TABELA or b in TABELA)]
print('pontos espalhados a menos de 20 m de outro:', perto if perto else 'nenhum')
