extends Node3D
# vida, mana, folego, loja, bichos bravos, poderes, chefes, desmaio e salvamento
var P; var J: Jogador; var erros := 0; var n := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func espera(s): await get_tree().create_timer(s, true, true).timeout
func aperta(a): Controles.apertar(a); await get_tree().process_frame; await get_tree().process_frame; Controles.apertar(a, false); await espera(0.1)
func botao(t) -> bool:
	for b: Button in P.hud.painel.find_children("*", "Button", true, false):
		if b.text.begins_with(t) and not b.disabled: b.pressed.emit(); return true
	return false
func vai(x, z, olha := Vector3.INF):
	J.ir_para(Vector3(x, P.mundo.altura(x, z) + 0.2, z), 0.0); P.mundo.atualizar_blocos(99)
	if olha != Vector3.INF: J._giro = atan2(J.global_position.x - olha.x, J.global_position.z - olha.z); J.visual.rotation.y = J._giro + PI
	await espera(0.3)
func mob(e) -> Mob:
	for m: Mob in get_tree().get_nodes_in_group("perigo"):
		if (m.especie == e or m.chefe == e) and m.acordado(): return m
	return null
func _ready():
	Jogo.sem_salvar = true
	P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; await espera(1.0); await foto("comeco")
	vale(Jogo.d.vida == 100 and Jogo.d.mana == 100 and Jogo.tem("umbu") == 2, "comeca cheio e com kit inicial")
	# folego: corre em circulo na rua ate cansar
	Engine.time_scale = 4.0; Engine.physics_ticks_per_second = 240; Engine.max_physics_steps_per_frame = 32
	await vai(40, -9); Controles.correr_toque = true; Controles.joystick = Vector2(0, -1); var m := 0.0; var u := J.global_position; var t := 0.0
	while J.cansado <= 0.0 and t < 120:
		await get_tree().physics_frame; t += 1.0 / 60; J._giro = PI / 2 if fmod(t, 4.0) < 2.0 else -PI / 2; m += Vector2(J.global_position.x - u.x, J.global_position.z - u.z).length(); u = J.global_position
	vale(m > 470 and m < 530, "cansou depois de %d m" % m); t = 0.0; var rapido := 0.0; await espera(0.3); Engine.time_scale = 1.0; Engine.physics_ticks_per_second = 60; await foto("cansado"); Controles.toque = true; await espera(0.3); await foto("cansado_toque"); Controles.toque = false; Engine.time_scale = 4.0; Engine.physics_ticks_per_second = 240
	while J.cansado > 0.0 and t < 30: await get_tree().physics_frame; t += 1.0 / 240 * 4.0; J._giro = PI / 2; rapido = maxf(rapido, Vector2(J.velocity.x, J.velocity.z).length())
	vale(rapido < 3.6, "cansado so anda (%.1f m/s)" % rapido); await espera(0.8); vale(Vector2(J.velocity.x, J.velocity.z).length() > 6, "depois volta a correr"); Controles.joystick = Vector2.ZERO
	Engine.time_scale = 1.0; Engine.physics_ticks_per_second = 60; Controles.correr_toque = false
	# loja
	var v = get_tree().get_nodes_in_group("lojas").filter(func(x): return x.id == "vendedora")[0]; var f := Vector3(sin(v._giro), 0, cos(v._giro))
	await vai(v.global_position.x + f.x * 6, v.global_position.z + f.z * 6, v.global_position); await foto("banca_longe")
	await vai(v.global_position.x + f.x * 1.9, v.global_position.z + f.z * 1.9, v.global_position); vale(J.alvo == v, "alcanca a vendedora por cima da banca"); await aperta("interagir"); await espera(0.3); await foto("conversa"); vale(botao("Ver a loja"), "botao da loja"); await espera(0.2)
	vale(not botao("Comprar"), "sem moeda nao compra"); await foto("loja_sem_moeda"); Jogo.d.moedas = 900; P.hud._abrir_itens(true, "cajado"); await espera(0.2); vale(botao("Comprar"), "comprou cajado"); vale(Jogo.d.moedas == 820 and Jogo.ataque() == 20, "cajado equipado, ataque 20"); await espera(0.2); vale(not botao("Comprar"), "nao compra cajado duas vezes")
	for k in ["bota", "perneira", "cantil", "manga", "kit", "coco"]: P.hud._abrir_itens(true, k); await get_tree().process_frame; botao("Comprar")
	await espera(0.2); await foto("loja"); vale(Jogo.defesa() == 50 and Jogo.mana_max() == 150, "defesa 50, mana 150"); P.hud.fechar(); await aperta("mochila"); await espera(0.2); await foto("mochila"); P.hud._abrir_itens(false, "bota"); await espera(0.1); vale(botao("Tirar") and Jogo.defesa() == 30, "tirou a bota"); P.hud._abrir_itens(false, "perneira"); await espera(0.1); botao("Tirar"); P.hud.fechar(); vale(Jogo.defesa() == 0, "sem defesa")
	# ataque dos bichos: 10%
	for e in ["Cobra", "Escorpiao", "Carrapato", "Javali"]:
		Jogo.d.vida = 100; var b := mob(e); await vai(b._casa.x + 1.0, b._casa.z, b._casa); var t0 := Time.get_ticks_msec()
		while Jogo.d.vida == 100 and Time.get_ticks_msec() - t0 < 8000: await get_tree().physics_frame
		vale(Jogo.d.vida == 90, "%s tira 10 (vida %d)" % [e, Jogo.d.vida]); await foto("mob_" + e)
		if e == "Cobra":
			Jogo.equipar("bota"); Jogo.equipar("perneira"); Jogo.d.vida = 100; t0 = Time.get_ticks_msec()
			while Jogo.d.vida == 100 and Time.get_ticks_msec() - t0 < 8000: await get_tree().physics_frame
			vale(Jogo.d.vida == 95, "com defesa 50 tira 5"); Jogo.equipar("bota"); Jogo.equipar("perneira")
			Jogo.d.mana = 150; await aperta("escudo"); Jogo.d.vida = 100; await espera(0.5); await foto("escudo"); await espera(4.5); vale(Jogo.d.vida == 100 and Jogo.d.mana == 110, "escudo segura tudo e gasta 40")
		var c0: int = Jogo.d.moedas; t0 = Time.get_ticks_msec()
		while b.acordado() and Time.get_ticks_msec() - t0 < 15000: await aperta("atacar"); await espera(0.2)
		vale(not b.acordado() and Jogo.d.moedas > c0, "%s espantado com cajado em %.1f s" % [e, (Time.get_ticks_msec() - t0) / 1000.0]); await espera(0.6); await foto("fuga_" + e); await espera(2.2); vale(not b.visible, e + " sumiu")
		if e == "Cobra": b._sumido = 0.1; await vai(149, 46); await espera(0.4); vale(b.acordado(), "cobra volta depois")
	# poder, fruta, agua, kit
	var x := mob("Cobra"); await vai(x._casa.x + 3, x._casa.z, x._casa); Jogo.d.mana = 40; Controles.apertar("poder"); await espera(0.22); await foto("grito"); vale(Jogo.d.mana == 10 and not x.acordado(), "grito gasta 30 e espanta a cobra"); await espera(1); await aperta("bebida"); vale(Jogo.d.mana == 70, "bebeu o coco (%d)" % Jogo.d.mana)
	await vai(149, 46); Jogo.d.vida = 80; await aperta("fruta"); vale(Jogo.d.vida == 100 and Jogo.tem("umbu") == 1, "comeu o umbu menor que enche"); Jogo.d.vida = 10; await aperta("kit"); vale(Jogo.d.vida == 100 and Jogo.tem("kit") == 0, "kit cura tudo"); await aperta("fruta"); vale(Jogo.tem("umbu") == 1, "vida cheia nao gasta fruta")
	# conversa pausa o perigo
	x = mob("Escorpiao"); await vai(x._casa.x + 0.8, x._casa.z, x._casa); P.hud.abrir_album(); Jogo.d.vida = 100; await espera(3.5); vale(Jogo.d.vida == 100, "com tela aberta nao apanha"); P.hud.fechar()
	# chefes
	for id in ["escorpiao", "javali", "fogo"]:
		vale(mob(id) == null, id + " so aparece com a missao"); Jogo.aceitar(id); await espera(0.3); var b := mob(id); vale(b != null, id + " apareceu"); var copias := get_tree().get_nodes_in_group("chefes").filter(func(c): return c.chefe == id); var total: int = Jogo.chefes[id].lugares.size(); vale(copias.size() == total and total >= 3 and total <= 5, "%s: %d copias espalhadas" % [id, copias.size()]); var longe := 1e9; for c in copias: for c2 in copias: if c != c2: longe = minf(longe, c._casa.distance_to(c2._casa))
		vale(longe > 150, "%s: copias a pelo menos %.0f m uma da outra" % [id, longe]); vale(b.ajudantes.is_empty(), id + ": ajudantes so nascem perto"); Jogo.d.vida = 100; Jogo.d.mana = 150
		if id != "escorpiao": Jogo.equipar("bota") if not Jogo.d.usando.has("pes") else null; Jogo.equipar("perneira") if not Jogo.d.usando.has("pernas") else null
		await vai(b._casa.x + 9, b._casa.z + 5, b._casa); await espera(0.4); vale(b.ajudantes.size() == 3 and b.ajudantes[0].p.vida * 10 == b.p.vida, id + " tem 3 ajudantes com 10% da vida"); vale(P.guia.tem_alvo and P.guia.alvo.distance_to(b.global_position) < 3, "guia aponta o " + id); J._giro += 0.45; J.primeira_pessoa = false; await espera(0.2); await foto("chefe_" + id); var t0 := Time.get_ticks_msec(); var al := 0; var mn := 100; var k := 0
		while b.acordado() and Time.get_ticks_msec() - t0 < 90000:
			var d := b.global_position - J.global_position; J._giro = atan2(-d.x, -d.z); Controles.joystick = Vector2(0, -1) if b.distancia() > 2.4 else Vector2.ZERO; mn = mini(mn, Jogo.d.vida)
			if b._tonto > 0.3 and al < 1: al = 1; J._giro += 0.6; await espera(0.5); await foto("circulo_" + id)
			if Jogo.d.vida < 35: Jogo.d.vida = 100; k += 1
			if b.distancia() < 3.0: Controles.apertar("atacar"); await get_tree().physics_frame; Controles.apertar("atacar", false)
			await get_tree().physics_frame
		Controles.joystick = Vector2.ZERO; vale(Jogo.feito(id) == 1 and Jogo.estado(id) == "ativa", "%s (1 de varios) vencido em %.0f s, menor vida %d, curas %d" % [id, (Time.get_ticks_msec() - t0) / 1000.0, mn, k]); await espera(1.0); await foto("venceu_" + id); await espera(2); vale(b.ajudantes.all(func(x): return not x.acordado() and not x.visible), id + ": ajudantes foram embora juntos"); b._sumido = 0.1; await vai(149, 46); await espera(6.5); vale(not b.visible, id + ": vencido nao volta durante a missao")
		for c in copias: if c != b: c.assustar(99999)
		await espera(0.5); vale(Jogo.estado(id) == "concluida", id + ": missao acaba com todos vencidos"); b._sumido = 0.1; await espera(0.5); vale(b.acordado() and b.ajudantes.all(func(x): return x.acordado()), id + " volta com os ajudantes"); b.coragem = 0.0; b._fuga = 0.0; b.ajudantes.map(func(aj): aj.debandar())
	# desmaio
	x = mob("Cobra"); await vai(x._casa.x + 1, x._casa.z, x._casa); Jogo.d.usando.clear(); Jogo.d.vida = 10; var t1 := Time.get_ticks_msec()
	while P.hud.painel == null and Time.get_ticks_msec() - t1 < 8000: await get_tree().physics_frame
	await espera(0.5); await foto("desmaio"); vale(Jogo.d.vida == 100 and J.global_position.distance_to(Vector3(149, 40, 46)) < 3, "desmaiou e acordou na praca"); vale(botao("Continuar"), "continua"); await espera(0.2); vale(P.hud.painel == null and not Jogo.painel_aberto, "voltou ao jogo")
	Controles.toque = true; await espera(0.4); await foto("toque"); Controles.toque = false
	# salvamento antigo e estragado
	var s = JSON.parse_string(JSON.stringify(Jogo.d)); vale(Jogo.restaurar(s) and Jogo.tem("cajado") == 1, "salva a mochila")
	vale(Jogo.restaurar({"versao": 1.0, "moedas": 330.0, "xp": 90.0, "album": ["Tatu"]}) and Jogo.d.moedas == 330 and Jogo.d.vida == 100 and Jogo.tem("umbu") == 2, "progresso da 0.2 continua")
	vale(Jogo.restaurar({"vida": -5.0, "itens": {"xx": 3.0, "umbu": "a", "kit": 99.0}, "usando": {"mao": "kit", "pes": 3.0}}) and Jogo.d.vida == 1 and Jogo.d.itens == {"kit": 9} and Jogo.d.usando.is_empty(), "arquivo estragado nao quebra")
	P._voltar(); await espera(0.5); P.comecar("Brigadista", false); await espera(0.5); vale(P.jogador != null, "recomeca com outro"); print("ERROS: ", erros); get_tree().quit()
