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
func tris(m: Mesh) -> int:
	if m is PlaneMesh: return 800
	if not m is ArrayMesh: return 12
	var n := 0
	for k in m.get_surface_count():
		n += (m.surface_get_array_index_len(k) if m.surface_get_array_index_len(k) > 0 else m.surface_get_array_len(k)) / 3
	return n
func dono(n: Node) -> String:
	var q := n
	while q and q.get_parent() != P.mundo and q.get_parent() != P._vivos and q.get_parent() != P: q = q.get_parent()
	return (n.scene_file_path if n.scene_file_path else str(q.name if q else "?").rstrip("0123456789@")) 
func arq(n) -> String:
	var q: Node = n
	while q:
		if q.scene_file_path.ends_with(".glb"): return q.scene_file_path.get_file()
		q = q.get_parent()
	return n.get_class() + " " + dono(n)
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Turista", false); J = P.jogador
	var tipos := {}
	for n in P.find_children("*", "", true, false):
		var k: String = n.get_class() + " | " + arq(n); tipos[k] = tipos.get(k, 0) + 1
	var l := tipos.keys(); l.sort_custom(func(a, b): return tipos[a] > tipos[b])
	for k in l.slice(0, 16): print(tipos[k], "  ", k)
	for q in [Vector2(149, 46), Vector2(-338, -360)]:
		J.ir_para(Vector3(q.x, P.mundo.altura(q.x, q.y) + 0.3, q.y)); await espera(2.0); var T := {}; var cam := J.camera
		for n in P.find_children("*", "GeometryInstance3D", true, false):
			if not n.is_visible_in_tree(): continue
			var m: Mesh = n.mesh if n is MeshInstance3D else (n.multimesh.mesh if n is MultiMeshInstance3D else null)
			if not m: continue
			var c: int = n.multimesh.instance_count if n is MultiMeshInstance3D else 1
			var meio: Vector3 = n.global_transform * n.get_aabb().get_center(); var d: float = meio.distance_to(cam.global_position) - n.get_aabb().size.length() / 2
			if n.visibility_range_end > 0 and d > n.visibility_range_end: continue
			var k: String = ("MM " + m.resource_path.get_file() + " " + m.resource_name if n is MultiMeshInstance3D else arq(n)); var a: Array = T.get_or_add(k, [0, 0, 0]); a[0] += tris(m) * c; a[1] += m.get_surface_count(); a[2] += c
		var ks := T.keys(); ks.sort_custom(func(a, b): return T[a][0] > T[b][0]); print("--- ", q, " em volta inteira: [triangulos, desenhos, pecas]")
		for k in ks.slice(0, 13): print("  ", T[k], " ", k)
	await foto("x"); get_tree().quit()
