extends Node3D
# Vão do paredão: em cada cachoeira, sai do poço e do alto do paredão em 16 direções correndo 5 s.
# Caiu = ficou mais de 1,5 m abaixo do chão medido (entrou num vão) ou parou abaixo do chão.
# Também abre a tela do Mapa em 3 tamanhos de tela e confere se "Voltar ao jogo" fica visível.
var P; var J; var M
var erros := 0
func espera(s): await get_tree().create_timer(s).timeout
func foto(nome):
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("user://%s.png" % nome)
func _ready():
	Jogo.sem_salvar = true; Jogo.leve = true
	P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; M = P.mundo; await espera(1.5)
	Engine.time_scale = 2.0; Engine.max_physics_steps_per_frame = 8
	var C := {"Coxinho": [Vector2(-403, -1105), Vector2(-406, -1123)], "Véu de Noiva": [Vector2(-1792, -826), Vector2(-1806, -826)],
		"Piancó": [Vector2(-104, -2647), Vector2(-110, -2690)], "Arapongas": [Vector2(-2141, 3476), Vector2(-2150, 3440)]}
	for nome in ["Piancó"] if OS.get_environment("SO_PIANCO") != "" else C:
		var piores := []
		for ini: Vector2 in C[nome]:
			for k in 16:
				var a := k * TAU / 16.0
				J.ir_para(Vector3(ini.x, M.altura(ini.x, ini.y) + 0.5, ini.y), 0); await espera(0.4)
				J._giro = a; Controles.correr_toque = true; Controles.joystick = Vector2(0, -1)
				var pior := 99.0; var onde := Vector3.ZERO
				for f in 150:
					await get_tree().physics_frame
					var p: Vector3 = J.global_position
					var q := PhysicsRayQueryParameters3D.create(p + Vector3(0, 60, 0), p + Vector3(0, 0.3, 0)); q.exclude = [J.get_rid()]
					var hit := {}; var fora := [J.get_rid()]
					for t in 12:      # só conta o CHÃO acima do jogador; paredão ou pedra por cima é marquise de pedra, não vão
						q.exclude = fora; hit = get_world_3d().direct_space_state.intersect_ray(q)
						if hit.is_empty() or str(hit.collider.name).begins_with("Chao"): break
						fora.append(hit.rid)
					var d: float = (p.y - hit.position.y) if not hit.is_empty() else 0.0      # chão/pedra ACIMA do jogador = está dentro de um vão
					if d < pior and not J.nadando: pior = d; onde = p
				Controles.joystick = Vector2.ZERO; Controles.correr_toque = false
				if pior < -1.5: piores.append("%s rumo %d: %.1f m abaixo do chão em (%.0f, %.0f)" % [nome, k, -pior, onde.x, onde.z])
		if piores.is_empty(): print("ok   %s: 32 caminhadas sem cair em vão" % nome)
		else:
			erros += piores.size()
			for x in piores: print("VAO  ", x)
	Engine.time_scale = 1.0
	for tam in [Vector2i(1280, 720), Vector2i(1600, 900), Vector2i(960, 540)]:
		get_window().size = tam; await espera(0.5)
		P.hud.abrir_mapa(); await espera(0.6)
		var b = null
		for n in P.hud.find_children("*", "Button", true, false):
			if n.is_visible_in_tree() and "Voltar" in n.text: b = n
		var tela := Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size)
		var ok: bool = b != null and tela.encloses(b.get_global_rect())
		print(("ok   " if ok else "ERRO ") + "mapa %s: botão Voltar %s" % [tam, (str(b.get_global_rect()) if b else "não achado")])
		if not ok: erros += 1
		await foto("mapa_%dx%d" % [tam.x, tam.y]); P.hud.fechar(); await espera(0.3)
	print("ERROS: ", erros)
	get_tree().quit()
