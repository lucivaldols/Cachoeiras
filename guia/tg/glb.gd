extends Node3D
# mundo real do Blender (GLB): carrega, jogador fica no chão, anda na rua, colisão de casa, NPCs e placas no chão, fotos
var P; var J; var n := 0; var erros := 0
func foto(nome):
	for i in 4: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func _ready():
	Jogo.sem_salvar = true; Jogo.leve = true
	var t0 := Time.get_ticks_msec()
	P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; await espera(2.0)
	print("carregou em %.1f s; memória %.0f MB" % [(Time.get_ticks_msec() - t0) / 1000.0, OS.get_static_memory_usage() / 1e6])
	vale(P.mundo.has_node("MundoBlender"), "mundo do Blender carregado")
	var ini: Array = Jogo.mapa.inicio
	vale(J.is_on_floor() and absf(J.global_position.y - P.mundo.altura(J.global_position.x, J.global_position.z)) < 0.6, "jogador em pé no chão da praça (y %.2f, chão %.2f)" % [J.global_position.y, P.mundo.altura(J.global_position.x, J.global_position.z)])
	J._giro = 0.0; J._cima = -0.15; await foto("praca")
	var p0: Vector3 = J.global_position
	Controles.joystick = Vector2(0, -1); await espera(4.0); Controles.joystick = Vector2.ZERO; await espera(0.5)
	vale(J.global_position.distance_to(p0) > 4.0 and J.global_position.y > P.mundo.altura(J.global_position.x, J.global_position.z) - 1.0, "andou %.1f m sem cair no chão" % J.global_position.distance_to(p0))
	await foto("andou")
	var fora := 0; var npcs := get_tree().get_nodes_in_group("pessoas")
	for q in npcs:
		if absf(q.global_position.y - P.mundo.altura(q.global_position.x, q.global_position.z)) > 1.2: fora += 1
	vale(npcs.size() > 5 and fora <= npcs.size() / 10, "%d moradores, %d fora do chão" % [npcs.size(), fora])
	var lug: Dictionary = Jogo.lugares if Jogo.get("lugares") else {}
	for id in ["igreja"]:
		if Jogo.lugares.has(id):
			var l: Dictionary = Jogo.lugares[id]; J.ir_para(Vector3(l.x, l.y + 0.5, l.z + 12), 0); await espera(1.5); J._giro = PI; await foto("igreja")
	# cachoeiras reais
	for c in [["coxinho", -406, -1114], ["veu", -1803, -827]]:
		var x: float = c[1]; var z: float = c[2]
		J.ir_para(Vector3(x + 30, P.mundo.altura(x + 30, z) + 1.0, z), 0); await espera(2.0)
		vale(J.global_position.y > P.mundo.altura(J.global_position.x, J.global_position.z) - 1.5, "perto da %s: em pé (y %.1f)" % [c[0], J.global_position.y])
		J._giro = PI / 2; J._cima = -0.1; await foto(c[0])
	var arv := 0
	for b in P.mundo._blocos:
		for t in b.itens:
			if t.contains("Arvore"): arv += b.itens[t].size()
	vale(arv > 3000, "%d árvores na mata das trilhas" % arv)
	J.ir_para(Vector3(-406 + 30, P.mundo.altura(-376, -1060) + 1.0, -1060), 0); await espera(2.5); J._giro = 0.0; J._cima = -0.1; await foto("trilha_mata")
	P.hud.abrir_mapa(); await espera(0.5); await foto("mapa_inteiro"); P.hud.fechar()
	var torre = P.mundo.find_child("Torre branca*", true, false)
	vale(torre != null, "torre da praça no mundo")
	if torre:
		var mi: MeshInstance3D = torre if torre is MeshInstance3D else torre.find_children("*", "MeshInstance3D", true, false)[0]
		var cx := mi.global_transform * mi.get_aabb()
		var mat = mi.get_active_material(0)
		print("torre: visivel %s, centro %s, tamanho %s, fim de visao %.0f, cor %s, transparencia %s" % [mi.is_visible_in_tree(), cx.get_center().round(), cx.size.round(), mi.visibility_range_end, mat.albedo_color if mat else "-", mat.transparency if mat else "-"])
		var c := cx.get_center(); J.ir_para(Vector3(c.x, P.mundo.altura(c.x, c.z + 30) + 0.5, c.z + 30), 0); await espera(1.5)
		J._giro = 0.0; J._cima = 0.35; await foto("torre")
	print("fps ", Engine.get_frames_per_second())
	print("ERROS: ", erros); get_tree().quit()
