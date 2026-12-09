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
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Turista", false); J = P.jogador; await espera(1.0); var fotos := 0; var maior := 0.0; var cam := 0.0
	for id in Jogo.animais:
		var b = get_tree().get_nodes_in_group("bichos").filter(func(x): return x.especie == id)[0]
		for k in 8:
			var o: Vector3 = b.global_position + Vector3(cos(k * 0.8), 0, sin(k * 0.8)) * 3.0; J.ir_para(Vector3(o.x, maxf(P.mundo.altura(o.x, o.z), P.mundo.nivel_agua(o.x, o.z) - 1.0) + 0.1, o.z)); await espera(0.7)
			if J.alvo is Animal: break
		if not J.alvo is Animal: continue
		var p := J.global_position; var c := J.camera.global_position; var n0: int = Jogo.d.album.size(); Controles.apertar("interagir"); var m := 0.0
		for q in 90:
			await get_tree().process_frame
			m = maxf(m, J.global_position.distance_to(p)); cam = maxf(cam, J.camera.global_position.distance_to(c)); p = J.global_position; c = J.camera.global_position
		Controles.apertar("interagir", false); fotos += int(Jogo.d.album.size() > n0); maior = maxf(maior, m)
	print("fotos ", fotos, "; maior salto num quadro: boneco ", maior, " m, camera ", cam, " m"); await foto("x"); get_tree().quit()
