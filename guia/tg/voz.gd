extends Node3D
# vozes: toda fala tem audio, toca no canal Vozes, musica abaixa e volta, ficha espera a voz
var P; var erros := 0
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func espera(s): await get_tree().create_timer(s).timeout
func tem(quem, t) -> bool: return ResourceLoader.exists("res://audio/voz/%s/%s.ogg" % [quem, t.md5_text()])
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Aventureira", false); await espera(0.8)
	var falta := []
	for k in Jogo.npcs:
		var n = Jogo.npcs[k]
		for t in [n.oi] + n.conversas.map(func(c): return c[1]):
			if not tem(k, t): falta.append(k + ": " + t.left(30))
	for m in Jogo.missoes:
		for c in ["oferta", "andamento", "fim"]:
			if not tem(m.dono, m[c]): falta.append(m.id + "." + c)
	for p in ["Guia", "Turista", "Aventureira", "Brigadista", "Ambientalista"]:
		for l in Jogo.lugares.values():
			if l.f != "" and not tem("eu_" + p, l.f): falta.append(p + " lugar " + l.t)
		for a in Jogo.animais.values():
			if not tem("eu_" + p, a.fato): falta.append(p + " bicho " + a.nome)
	vale(falta.is_empty(), "toda fala tem audio (faltam %d: %s)" % [falta.size(), str(falta.slice(0, 5))])
	vale(AudioServer.get_bus_index("voz") >= 0 and Som.CANAIS.has("voz"), "canal Vozes com barra de volume")
	var d := Som.falar("contadora", Jogo.npcs.contadora.oi)
	vale(d > 1.0 and Som.falando(), "contadora fala (%.1f s)" % d)
	await espera(0.6)
	var a: AudioEffectAmplify = AudioServer.get_bus_effect(AudioServer.get_bus_index("musica"), 0)
	vale(a.volume_db < -8.0, "musica abaixa durante a fala (%.1f dB)" % a.volume_db)
	Som.calar(); await espera(1.2)
	vale(not Som.falando() and a.volume_db > -0.5, "calar para a voz e a musica volta")
	vale(Som.falar("ninguem", "texto sem audio") == 0.0, "texto sem audio nao quebra")
	# conversa fala; fechar cala
	for x in get_tree().get_nodes_in_group("pessoas"):
		if x.id == "pesquisador": P.hud.conversar(x)
	await espera(0.3); vale(Som.falando(), "pesquisador fala na conversa"); P.hud.fechar(); await espera(0.2); vale(not Som.falando(), "fechar a conversa cala")
	# lugar: o personagem conta; a medalha espera
	Jogo.aceitar("nome_da_vila"); Jogo.d.missoes["nome_da_vila"] = {"estado": "concluida", "n": 1}; Jogo.aceitar("freguesia")
	for p in ["placa_1838", "placa_1839", "placa_1956"]: Jogo.visitar("freguesia", p)
	Som.calar(); Jogo.visitar("freguesia", "placa_2020"); await espera(0.3)
	vale(Som.falando(), "chegar na placa: a aventureira conta a historia")
	# ponto sem curiosidade (engenho): sem ficha muda, o dono da missao fala o final na hora
	await espera(9.0); Som.calar(); await espera(0.3)
	Jogo.d.missoes["estoque"] = {"estado": "concluida", "n": 1}; Jogo.aceitar("engenho"); await espera(0.3)
	Jogo.visitar("engenho", "engenho"); await espera(0.6)
	vale(Jogo.estado("engenho") == "concluida", "engenho cumprida ao chegar")
	vale(Som.falando(), "chegar no engenho: o vendedor fala o final logo (sem silencio)")
	print("ERROS: ", erros); get_tree().quit()
