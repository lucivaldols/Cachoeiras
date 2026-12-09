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
func mede(o):
	await espera(0.3); var M := 1048576.0
	print("%-12s tex %4d  malhas %4d  video %4d  ram %4d MB | obj %d nos %d | tri %dk draws %d" % [o, Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / M, Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / M, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / M, OS.get_static_memory_usage() / M, Performance.get_monitor(Performance.OBJECT_COUNT), Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
func _ready():
	Jogo.sem_salvar = true; await mede("vazio"); P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	await mede("inicio"); P.comecar("Turista", false); J = P.jogador; await mede("praca")
	for volta in 3:
		for q in [Vector2(149, 46), Vector2(60, 10), Vector2(-60, -50), Vector2(-160, -84), Vector2(-260, -180), Vector2(-338, -300), Vector2(-338, -360)]:
			J.ir_para(Vector3(q.x, P.mundo.altura(q.x, q.y) + 0.3, q.y)); await espera(1.5); await mede("v%d %d,%d" % [volta, q.x, q.y])
	await foto("x"); get_tree().quit()
