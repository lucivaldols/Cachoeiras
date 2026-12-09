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
	Jogo.arquivo = "user://teste.json"; var t0 := Time.get_ticks_msec(); P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	print("carregou em ", (Time.get_ticks_msec() - t0) / 1000.0); vale(not Jogo.tem_salvo(), "sem progresso antigo")
	P.comecar("Aventureira", false); J = P.jogador; await espera(1.0)
	var y := -1.0; var maior := 0.0; var onde := 0.0
	for k in 160:
		var x := 143.0 + k * 0.05; var r = get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, 60, 54), Vector3(x, 20, 54), 1))
		if r and y > 0 and r.position.y < 41 and absf(r.position.y - y) > maior: maior = absf(r.position.y - y); onde = x
		if r: y = r.position.y
	print("degrau da praca: ", maior, " m em x ", onde)
	J.ir_para(Vector3(onde - 1.5, P.mundo.altura(onde - 1.5, 54) + 0.1, 54)); await espera(0.4); vale(await anda(Vector2(onde + 1.5, 54), 0.5, 6, false), "sobe o degrau andando"); vale(await anda(Vector2(onde - 1.5, 54), 0.5, 6, false), "desce o degrau")
	Controles.toque = true; await espera(0.3); var T = P.hud.toque; toca(T._centro + Vector2(0, 70), 0, true); await espera(0.6); vale(J.velocity.length() > 2, "anda pelo toque"); toca(T._centro, 0, false); await espera(0.5); vale(J.velocity.length() < 0.3, "para ao soltar, no chao"); Controles.toque = false
	Jogo.aceitar("nascente"); Jogo.registrar("Tatu"); var p := J.global_position; P._voltar(); await espera(0.5); await foto("continuar")
	vale(Jogo.tem_salvo(), "arquivo salvo"); Jogo.recomecar("Guia"); vale(Jogo.carregar(), "leu o arquivo"); P.comecar(Jogo.d.personagem, true); J = P.jogador; await espera(0.8)
	vale(Jogo.d.personagem == "Aventureira" and Jogo.estado("nascente") == "ativa" and "Tatu" in Jogo.d.album and J.global_position.distance_to(p) < 0.6, "continuou de onde parou"); await foto("voltou")
	Jogo.sem_salvar = true; DirAccess.remove_absolute(ProjectSettings.globalize_path(Jogo.arquivo)); print("ERROS: ", erros); get_tree().quit()
