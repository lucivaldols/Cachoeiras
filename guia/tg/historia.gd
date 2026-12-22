extends Node3D
# Missoes do roteiro: lugares com varios pontos, fatos, lista de alvos, mudas, personagens novos
var P; var J; var erros := 0; var n := 0
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func espera(s): await get_tree().create_timer(s).timeout
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
func chega(nome):
	var q: Array = Jogo.mapa.pontos[nome]
	J.ir_para(Vector3(q[0], P.mundo.altura(q[0], q[2]) + 0.3, q[2])); await espera(0.6)
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; await espera(0.8)
	vale(Jogo.missoes.size() == 39, "39 missoes (%d)" % Jogo.missoes.size())
	for id in ["contadora", "dona_palha", "mestre_fitas", "raizeira", "guardiao"]:
		vale(get_tree().get_nodes_in_group("pessoas").any(func(x): return x.id == id), "personagem " + id)
	for m in Jogo.missoes:
		if m.tipo == "local":
			for p in Jogo.pontos_de(m): vale(Jogo.mapa.pontos.has(p), "ponto %s de %s" % [p, m.id])
			for p in Jogo.pontos_de(m): # a parede invisivel fica 8 m antes da borda; o boneco precisa chegar a 4,5 m do ponto
				var q: Array = Jogo.mapa.pontos.get(p, [0, 0, 0]); var o: Array = Jogo.mapa.origem; var fim: Vector2 = Vector2(o[0], o[1]) + Vector2(Jogo.mapa.celulas[0] - 1, Jogo.mapa.celulas[1] - 1) * Jogo.mapa.passo
				vale(q[0] > o[0] + 12 and q[0] < fim.x - 12 and q[2] > o[1] + 12 and q[2] < fim.y - 12, "ponto %s de %s dentro da parede da borda" % [p, m.id])
	vale(not Jogo.oferta_de("contadora").is_empty() and Jogo.oferta_de("contadora").id == "nome_da_vila", "contadora oferece Pedra grande")
	# lugar unico
	Jogo.aceitar("nome_da_vila"); await chega("igreja"); await espera(0.5)
	vale(Jogo.estado("nome_da_vila") == "concluida", "chegou na igreja"); await foto("igreja")
	# varios pontos, com fato e guia apontando o que falta
	Jogo.aceitar("freguesia"); await espera(0.3)
	vale(P.guia.tem_alvo, "guia aponta uma placa")
	for p in ["placa_1838", "placa_1839", "placa_1956"]:
		await chega(p); await espera(0.3)
	vale(Jogo.feito("freguesia") == 3 and Jogo.estado("freguesia") == "ativa", "3 de 4 placas")
	await chega("placa_1838"); vale(Jogo.feito("freguesia") == 3, "placa repetida nao conta")
	var q: Array = Jogo.mapa.pontos.placa_2020
	vale(P.guia.alvo.distance_to(Vector3(q[0], q[1], q[2])) < 0.5, "guia aponta a placa que falta")
	await chega("placa_2020"); await foto("placa_fato"); await espera(4.6); await foto("placa_medalha")
	vale(Jogo.estado("freguesia") == "concluida", "4 placas = missao cumprida")
	# compra com lista
	Jogo.aceitar("feira_de_segunda"); var m0 = Jogo.d.moedas; Jogo.d.moedas = 999
	Jogo.comprar("cajado"); vale(Jogo.feito("feira_de_segunda") == 0, "cajado nao conta na feira")
	for i in ["rapadura", "beiju", "umbu"]: Jogo.comprar(i)
	vale(Jogo.estado("feira_de_segunda") == "concluida", "feira com rapadura, beiju e umbu")
	# registro com lista
	Jogo.d.album = ["Tatu", "Cabra", "Abelha"]; Jogo.d.missoes["catalogo"] = {"estado": "concluida", "n": 12}
	Jogo.aceitar("tatu_bola"); vale(Jogo.feito("tatu_bola") == 1, "so o tatu conta (%d)" % Jogo.feito("tatu_bola"))
	Jogo.registrar("Sabia"); vale(Jogo.feito("tatu_bola") == 1, "sabia nao e da lista")
	for e in ["Veado_Catingueiro", "Raposa_do_Campo", "Lagarto"]: Jogo.registrar(e)
	vale(Jogo.estado("tatu_bola") == "concluida", "4 bichos da caatinga")
	# mudas
	Jogo.d.missoes["fogo"] = {"estado": "concluida", "n": 5}; Jogo.aceitar("guardiao")
	await chega("queimada_3"); await espera(0.5)
	vale(P._plantadas.has("queimada_3"), "muda nasceu na queimada"); J.ir_para(J.global_position + Vector3(4, 1.5, 4)); await espera(0.6); await foto("muda")
	# lugares visitados
	for p in ["erva_1", "erva_3", "paredao", "placa_2020"]:
		await chega(p); await foto(p)
	print("ERROS: ", erros); get_tree().quit()
