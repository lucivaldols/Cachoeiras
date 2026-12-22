extends Node3D
# Painel Ambiental (dados reais MapBiomas + curvas de nível): carrega, abre pelo menu e pelo mapa,
# cabe na tela (720 e 600 de altura), troca de ano, toque no mapa diz o que tem ali, fecha.
var P; var erros := 0; var n := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func botao(raiz: Node, texto: String) -> Button:
	for b: Button in raiz.find_children("*", "Button", true, false):
		if b.text == texto: return b
	return null
func _ready():
	Jogo.sem_salvar = true
	# dados
	var t := Territorio.dados()
	vale(t != null, "dados reais carregados")
	if t == null: print("ERROS ", erros); get_tree().quit(); return
	vale(t.anos.size() == 41 and t.anos[0] == 1985 and t.anos[-1] == 2025, "41 anos de cobertura, 1985 a 2025")
	vale(t.anos_fogo.size() == 25, "25 anos com fogo no distrito")
	vale(t.classe(0, 0, 2025) == 24, "centro da vila em 2025 = Área Urbanizada (%d)" % t.classe(0, 0, 2025))
	vale(t.classe(9999, 0, 2025) == -1, "fora do mapa = -1")
	vale(t.ano_valido(1900) == 1985 and t.ano_valido(2030) == 2025, "ano fora da faixa vai para o mais perto")
	var queimados := 0; var ultimo_ok := true
	for k in t.nz:
		for i in t.nx:
			var x := t.origem.x + (i + 0.5) * t.passo; var z := t.origem.y + (k + 0.5) * t.passo
			if t.queimou(x, z, 2012):
				queimados += 1
				if t.ultimo_fogo(x, z) != 2012 or t.vezes_queimou(x, z) != 1: ultimo_ok = false
	vale(queimados > 0 and ultimo_ok, "células queimadas em 2012 com último fogo = 2012 (%d células)" % queimados)
	vale(t.textura_cobertura(2025).get_width() == t.nx and t.textura_fogo(2025) != null and t.textura_fogo(2020) == null, "texturas do mapa")
	# jogo
	P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await get_tree().create_timer(1.0).timeout
	vale(botao(P.hud._opcoes, "Painel ambiental") != null, "menu tem Painel ambiental")
	P.hud.abrir_mapa(); await get_tree().process_frame
	var pm := botao(P.hud.painel, "Painel ambiental")
	vale(pm != null, "mapa grande tem botão Painel ambiental")
	if pm: pm.pressed.emit()
	await get_tree().process_frame
	vale(P.hud.painel != null and P.hud.painel.find_child("PainelAmbiental", true, false) != null, "botão do mapa abre o painel")
	for alt in [720, 600]:
		get_window().size = Vector2i(1280, alt); await get_tree().process_frame
		P.hud.abrir_painel_ambiental(); for i in 3: await get_tree().process_frame
		var tela := get_viewport().get_visible_rect()
		var pa: PainelAmbiental = P.hud.painel.find_child("PainelAmbiental", true, false)
		var v := botao(P.hud.painel, "Voltar ao jogo")
		vale(v != null and tela.encloses(v.get_global_rect()), "%d: Voltar ao jogo dentro da tela %s" % [alt, v.get_global_rect() if v else null])
		vale(tela.encloses(pa._mapa.get_global_rect()), "%d: mapa dentro da tela %s" % [alt, pa._mapa.get_global_rect()])
		vale(pa._selo.text == "Dado real · MapBiomas, ano 2025", "%d: selo do dado real (%s)" % [alt, pa._selo.text])
		await foto("painel_2025_%d" % alt)
		pa._passo(-13); await get_tree().process_frame
		vale(pa.ano == 2012 and "0,7%" in pa._fogo_txt.text, "%d: volta para 2012 e mostra o fogo (%s)" % [alt, pa._fogo_txt.text])
		pa._tocou(Vector2(0, 0))
		vale(pa.t.nome_classe(pa.t.classe(0, 0, 2012)) in pa._aqui.text and "2012" in pa._aqui.text, "toque no centro diz a classe do dado: %s" % pa._aqui.text)
		await foto("painel_2012_%d" % alt)
		pa.mostrar_ano(2020)
		vale("nenhuma cicatriz" in pa._fogo_txt.text, "2020: sem cicatriz no distrito (%s)" % pa._fogo_txt.text)
		pa.mostrar_ano(1985)
		await foto("painel_1985_%d" % alt)
		v.pressed.emit(); await get_tree().process_frame
		vale(P.hud.painel == null and not Jogo.painel_aberto, "%d: Voltar fecha o painel" % alt)
	await missoes()
	print("ERROS ", erros); get_tree().quit()

# acha um ponto do mapa onde o toque, no ano dado, dá o "ponto" de missão pedido
func acha(pa: PainelAmbiental, ponto: String, ano: int) -> Vector2:
	pa.mostrar_ano(ano)
	var t := pa.t
	for k in t.nz:
		for i in t.nx:
			var p := Vector2(t.origem.x + (i + 0.5) * t.passo, t.origem.y + (k + 0.5) * t.passo)
			if ponto in pa.o_que_tem(p): return p
	return Vector2(INF, INF)

# as 5 missões do painel: dá para cumprir cada uma só com o que o dado real mostra
func missoes():
	var plano := {
		"guardioes": [["ano", 2012], ["toque:queimou", 2012]],
		"recuperacao": [["ano", 1985], ["ano", 2015], ["toque:voltou", 2015]],
		"observadores": [["ano", 2005], ["ano", 2025], ["toque:virou_cidade", 2025]],
		"nascentes": [["toque:nascente", 2025], ["ano", 1985]],
		"ciencia": [["toque:mata", 2025], ["toque:cerrado", 2025], ["toque:cidade", 2025], ["toque:queimou", 2025]]}
	for id: String in plano:
		var m := Jogo.missao(id)
		vale(m.tipo == "painel", "%s existe e é de painel" % id)
		Jogo.d.missoes[m.requer] = {"estado": "concluida", "n": 1}
		vale(Jogo.oferta_de(m.dono).get("id", "") == id or Jogo.estado(id) == "nova", "%s: %s pode oferecer depois de %s" % [id, m.dono, m.requer])
		Jogo.aceitar(id)
		var moedas: int = Jogo.d.moedas
		P.hud.abrir_painel_ambiental(1990); for i in 2: await get_tree().process_frame   # 1990: ano que nenhuma missão pede
		var pa: PainelAmbiental = P.hud.painel.find_child("PainelAmbiental", true, false)
		for passo: Array in plano[id]:
			if passo[0] == "ano":
				pa.mostrar_ano(passo[1])
			else:
				var p := acha(pa, passo[0], passo[1])
				vale(p.x != INF, "%s: existe lugar para %s em %d" % [id, passo[0], passo[1]])
				if p.x != INF: pa._tocou(p)
			await get_tree().process_frame
		vale(Jogo.estado(id) == "concluida" and Jogo.d.moedas == moedas + int(m.moedas), "%s concluída (%d de %d) e pagou %d moedas" % [id, Jogo.feito(id), int(m.total), int(m.moedas)])
		await foto("missao_" + id)
		P.hud.fechar()
	# ano repetido não conta duas vezes
	var r := Jogo.missao("guardioes"); Jogo.d.missoes.erase("guardioes"); Jogo.aceitar("guardioes")
	Jogo.painel("ano:2012"); Jogo.painel("ano:2012")
	vale(Jogo.feito("guardioes") == 1, "ano repetido conta uma vez só")
	# salvar no meio da missão e carregar: o andamento continua
	var texto := JSON.stringify(Jogo.d); Jogo.restaurar(JSON.parse_string(texto))
	vale(Jogo.estado("guardioes") == "ativa" and Jogo.feito("guardioes") == 1, "salvo e carregado: 1 de 2 continua")
	Jogo.painel("ano:2012"); vale(Jogo.feito("guardioes") == 1, "depois de carregar, 2012 repetido ainda não conta")
	Jogo.painel("toque:queimou"); vale(Jogo.estado("guardioes") == "concluida", "depois de carregar, termina a missão")
