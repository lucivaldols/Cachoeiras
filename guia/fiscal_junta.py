"""AGENTE FISCAL: junta as duas varreduras (jogo + Blender) numa lista só de defeitos.
Uso: py -I fiscal_junta.py <fiscal_jogo.json> <larguras.json> <saida.md>
Não corrige nada: anota tudo, agrupado por tipo, com o lugar (x, z do jogo) para ir direto."""
import json, sys, collections
J = json.load(open(sys.argv[1], encoding='utf-8')); L = json.load(open(sys.argv[2], encoding='utf-8')); S = sys.argv[3]
lin = ['# Relatório do agente fiscal', '']
total = 0
def secao(titulo, itens, fmt):
    global total
    lin.append(f'## {titulo} ({len(itens)})'); lin.append('')
    for i in itens: lin.append('- ' + fmt(i))
    if not itens: lin.append('- nada encontrado')
    lin.append(''); total += len(itens)
# 1) piso sem textura (junta por material)
por_mat = collections.OrderedDict()
for s in J['sem_textura']: por_mat.setdefault(s['material'], []).append(s)
secao('Piso de rua/estrada/trilha sem textura', list(por_mat.items()),
      lambda kv: f"material **{kv[0]}** em {len(kv[1])} peça(s): " + ', '.join(f"{p['peca']} (x {p['x']}, z {p['z']})" for p in kv[1][:6]))
# 2) colisão em cima da via
col = sorted(J['colisao'].items(), key=lambda kv: -kv[1]['pontos'])
secao('Coisa com colisão em cima da via (trava jogador/carro)', col,
      lambda kv: f"{kv[0]}: x {kv[1]['x']}, z {kv[1]['z']} ({kv[1]['via']}, {kv[1]['pontos']} ponto(s))")
# 3) visível em cima da via
vis = sorted(J['visivel'].items(), key=lambda kv: -kv[1]['pontos'])
secao('Coisa visível em cima da via (placa, poste...)', vis,
      lambda kv: f"{kv[0]}: x {kv[1]['x']}, z {kv[1]['z']} ({kv[1]['via']}, {kv[1]['pontos']} ponto(s))")
# 4) trilha sem placa
sem = [t for t in J['trilhas'] if not t['ok']]
secao('Início de trilha sem placa indicativa', sem,
      lambda t: f"{t['cachoeira']}: x {round(t['x'], 1)}, z {round(t['z'], 1)} (placa mais perto: {t['placa_mais_perto_m']} m)")
# 4b) placa/objeto/ponto/pessoa dentro de casa ou na via
mv = [m for m in J.get('mover', []) if m['tipo'] != 'ponto']      # ponto de missão é gatilho invisível: pode ficar na rua
secao('Placa, objeto de missão, ponto de missão ou pessoa dentro de casa ou em cima da via', mv,
      lambda m: f"{m['tipo']} {m['id']} ({m['nome']}): x {round(m['x'], 1)}, z {round(m['z'], 1)}: {m['motivo']}" + (f" -> livre em x {m['novo'][0]}, z {m['novo'][2]}" if m.get('novo') else ' -> SEM ponto livre perto'))
# 4c) calçada cortando a rua
cr = sorted(J.get('calcada_na_rua', []), key=lambda c: -c['celulas'])
secao('Calçada cortando a rua (esquina)', cr, lambda c: f"x {round(c['x'], 1)}, z {round(c['z'], 1)}: {c['calcada']} por cima da rua ({c['celulas']} m²)")
# 4e) (26/12) bloco no meio da rua, vão entre ruas, degrau entre trechos, calçada com ponta solta
bl = sorted(J.get('bloco_na_rua', []), key=lambda c: -c['celulas'])
secao('Bloco ou parede no meio da rua (rua à vista dos dois lados)', bl, lambda c: f"{c['nome']}: x {round(c['x'], 1)}, z {round(c['z'], 1)} ({c['via']}, {c['celulas']} m²)")
va = sorted(J.get('vao_entre_ruas', []), key=lambda c: -c['celulas'])
secao('Vão entre trechos de rua (terra ou outro piso entre a mesma rua)', va, lambda c: f"x {round(c['x'], 1)}, z {round(c['z'], 1)}: {c['tipo']} ({c['celulas']} m²)")
dg = sorted(J.get('degrau_na_rua', []), key=lambda c: -c['maior_m'])
secao('Degrau entre trechos de rua (peças sobrepostas que não se unem)', dg, lambda c: f"x {round(c['x'], 1)}, z {round(c['z'], 1)}: {c['pisos']}, degrau de {c['maior_m']} m ({c['celulas']} ponto(s))")
cs = sorted(J.get('calcada_solta', []), key=lambda c: -c['celulas'])
secao('Calçada com ponta solta (a rua continua, a calçada some)', cs, lambda c: f"x {round(c['x'], 1)}, z {round(c['z'], 1)}: {c['calcada']} ({c['celulas']} ponto(s))")
# 4d) rua sem calçada/meio-fio (do Blender)
sc = L.get('sem_calcada', [])
secao('Rua da vila sem calçada com meio-fio do lado', sc, lambda c: f"{c['rua']}: {c['falta_pct']}% da beira sem calçada ({c['trechos']} trecho(s); ex.: x {c['x']}, z {c['z']})")
# 5) larguras fora do padrão (principal 6 m, secundária 4 m, trilha 1,5 m; medida com passo de 0,25 m)
g = collections.defaultdict(list)
for n, x, y, w in L['medidas']: g[n].append((w, x, -y))
ruins = []
for n, ms in sorted(g.items()):
    ws = sorted(m[0] for m in ms); med = ws[len(ws) // 2]
    estreito = [m for m in ms if m[0] < med - 1.0 and m[0] > 2.2]
    if estreito: ruins.append((n, med, estreito))
secao('Via que estreita no meio (largura cai mais de 1 m da normal dela)', ruins,
      lambda r: f"{r[0]} (normal {r[1]} m): " + ', '.join(f"{w} m em x {x}, z {z}" for w, x, z in r[2][:5]) + (f' e mais {len(r[2]) - 5}' if len(r[2]) > 5 else ''))
lin.insert(2, f'**{total} defeito(s) no total.** Pontos de via varridos no jogo: {J["pontos_via"]}; medidas de largura: {len(L["medidas"])}.')
lin.insert(3, '')
open(S, 'w', encoding='utf-8').write('\n'.join(lin))
print(f'FISCAL: {total} defeito(s) -> {S}')
