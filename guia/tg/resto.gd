extends Node3D
# Joga sozinho e confere. Usa os mesmos comandos de quem joga (joystick, botao), nunca teleporta no percurso.
var P; var J: Jogador; var erros := 0; var n := 0
func foto(nome):
	for i in 4: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func espera(s): await get_tree().create_timer(s, true, true).timeout
func anda(q: Vector2, perto := 1.5, limite := 60.0, correr := true) -> bool:
	var t := 0.0; var ult := J.global_position; var parado := 0.0; var desvio := 0.0; var dl := 1.0
	Controles.correr_toque = correr
	while t < limite:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var d := q - Vector2(J.global_position.x, J.global_position.z)
		if d.length() < perto: Controles.joystick = Vector2.ZERO; return true
		J._giro = atan2(-d.x, -d.y)
		parado = parado + 1.0 / 60 if J.global_position.distance_to(ult) < 0.02 else 0.0
		ult = J.global_position
		if parado > 0.4: desvio = 0.7; dl = -dl; parado = 0.0; travou += 1
		desvio -= 1.0 / 60
		Controles.joystick = Vector2(0, -1) if desvio <= 0 else Vector2(dl, -0.25).normalized()
	Controles.joystick = Vector2.ZERO
	print("   parou em ", J.global_position, " querendo ", q); return false
var travou := 0
func rota(limite := 240.0) -> bool:
	for q in P.guia.rota().slice(1):
		if not await anda(q, 2.0, limite): return false
	return true
func aperta(a):
	Controles.apertar(a); await get_tree().process_frame; Controles.apertar(a, false); await espera(0.15)
func botao(t) -> bool:
	for b: Button in P.hud.painel.find_children("*", "Button", true, false):
		if b.text.begins_with(t): b.pressed.emit(); return true
	return false
func fala_com(id):
	for x in get_tree().get_nodes_in_group("pessoas"):
		if x.id == id:
			vale(await anda(Vector2(x.global_position.x, x.global_position.z), 2.0), "chegou perto de " + id)
			await espera(0.4); vale(J.alvo == x, "pode conversar com " + id); await aperta("interagir"); vale(P.hud.painel != null, "abriu conversa com " + id)
			return x
func toca(p, dedo, sim):
	var e := InputEventScreenTouch.new(); e.position = p; e.index = dedo; e.pressed = sim; get_viewport().push_input(e, true)
func tecla(k, sim):
	var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = sim; Input.parse_input_event(e)
func _ready():
	Jogo.sem_salvar = true
	P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	for quem in Jogo.PERSONAGENS:
		P.comecar(quem, false); J = P.jogador; await espera(0.5)
		var iguais := get_tree().get_nodes_in_group("pessoas").filter(func(x): return x.modelo == quem and not x.is_queued_for_deletion())
		vale(iguais.is_empty() and J.is_on_floor(), quem + " comeca no chao e sem sosia")
		if quem == "Ambientalista": break
		P._voltar(); await espera(0.3)
	var a := J.global_position; tecla(KEY_W, true); await espera(1.0); tecla(KEY_W, false); await espera(0.3); vale(a.distance_to(J.global_position) > 2.0, "anda com W")
	tecla(KEY_SPACE, true); await espera(0.15); tecla(KEY_SPACE, false); vale(J.velocity.y > 1.0, "pula com espaco"); await espera(1.0)
	tecla(KEY_TAB, true); await espera(0.1); tecla(KEY_TAB, false); vale(P.hud.painel != null, "Tab abre o album"); await espera(0.1); tecla(KEY_ESCAPE, true); await espera(0.1); tecla(KEY_ESCAPE, false); vale(P.hud.painel == null, "Esc fecha")
	Controles.toque = true; await espera(0.3); a = J.global_position; var T = P.hud.toque
	toca(T._centro + Vector2(0, -70), 0, true); toca(T.botoes["correr"][0], 1, true); toca(T.botoes["correr"][0], 1, false); await espera(1.0); var corre: float = Vector2(J.velocity.x, J.velocity.z).length(); toca(T.botoes["pular"][0], 2, true); await espera(0.15); vale(J.velocity.y > 1.0, "dois dedos: anda e pula"); toca(T.botoes["pular"][0], 2, false); await foto("toque"); toca(T._centro, 0, false)
	vale(corre > 5.5, "corre pelo toque %.1f" % corre); Controles.correr_toque = false; await espera(1.2); vale(Vector2(J.velocity.x, J.velocity.z).length() < 0.3, "para ao soltar"); Controles.toque = false
	# degrau da praca: da rua para a praca, andando
	J.ir_para(Vector3(143.5, P.mundo.altura(143.5, 52) + 0.2, 52)); await espera(0.4); var y0 := J.global_position.y; vale(await anda(Vector2(151, 54), 0.8, 8, false), "sobe o degrau da praca andando"); print("   subiu ", J.global_position.y - y0)
	J.ir_para(Vector3(-160, P.mundo.altura(-160, -84) + 0.3, -84)); await espera(0.3); await fala_com("brigadista"); await foto("brigadista"); botao("Aceitar"); await espera(0.3)
	for i in 6:
		var l = get_tree().get_nodes_in_group("lixo"); l.sort_custom(func(x, y): return x.global_position.distance_to(J.global_position) < y.global_position.distance_to(J.global_position))
		var p: Vector3 = l[0].global_position; J.ir_para(Vector3(p.x + 4, P.mundo.altura(p.x + 4, p.z) + 0.3, p.z)); await espera(0.3); await anda(Vector2(p.x, p.z), 1.2, 12); await espera(0.3); if i == 0: await foto("lixo")
		await aperta("interagir"); await espera(0.4)
	vale(Jogo.estado("lixo") == "concluida", "trilha limpa"); print("   coletados ", Jogo.d.coletados)
	Jogo.d.missoes["nascente"] = {"estado": "concluida", "n": 1}; Jogo.aceitar("bichos"); var ruins := []
	for id in Jogo.animais:
		var b = get_tree().get_nodes_in_group("bichos").filter(func(x): return x.especie == id)[0]; var p: Vector3 = b.global_position; var deu := false
		for k in 8:
			var o := p + Vector3(cos(k * 0.8), 0, sin(k * 0.8)) * 3.0; J.ir_para(Vector3(o.x, maxf(P.mundo.altura(o.x, o.z), P.mundo.nivel_agua(o.x, o.z) - 1.0) + 0.2, o.z)); var d: Vector3 = b.global_position - J.global_position; J._giro = atan2(-d.x, -d.z); await espera(0.3)
			if J.alvo is Animal and J.alvo.especie == id:
				deu = true; if id in ["Tatu", "Veado_Catingueiro", "Cobra", "Cabra", "Bem_te_vi", "Borboleta"]: await foto(id)
				await aperta("interagir"); break
		if not deu: ruins.append(id)
	vale(ruins.is_empty(), "todos os bichos podem ser registrados " + str(ruins)); vale(Jogo.estado("bichos") == "concluida", "missao dos bichos"); await espera(0.3); P.hud.abrir_album(); await espera(0.3); await foto("album")
	print("ERROS: ", erros); get_tree().quit()
