extends Node3D
# anda CADA rua da vila pelo MEIO da rua modelada (guia/ruas_meio.py), a pé correndo e de carro. Trava = 2 s sem avançar 1 m:
# carro dá ré e tenta desviar 2 vezes; se não sair, anota o objeto que segura, tira foto (user://trava_*.png) e encerra a rua. Nunca teleporta.
var P; var J; var M
var travas := []
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; Jogo.leve = true
	P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; M = P.mundo; await espera(1.5)
	Engine.time_scale = 1.5; Engine.max_physics_steps_per_frame = 8   # devagar para dar para assistir
	var ruas: Array = JSON.parse_string(FileAccess.get_file_as_string("C:/Users/Lucivaldo/Desktop/Caca_Cachoeiras_Vila3D/guia/v/_teste_ruas.json"))
	for modo in ["a pé", "carro"]:
		var k = null
		if modo == "carro":
			k = P._carro("Popular", PackedVector2Array()); P.add_child(k)
		var nt := 0; var metros := 0.0
		for r in ruas:
			var p: Array = r.p; var pts := []
			for i in range(0, p.size(), 2): pts.append(Vector2(p[i], p[i + 1]))
			var ini: Vector2 = pts[0]; var dir: Vector2 = (pts[min(3, pts.size() - 1)] - ini).normalized()
			if k:
				if J.carro: k.interagir(J)
				k.global_position = Vector3(ini.x, M.altura(ini.x, ini.y) + 0.6, ini.y); k.vel = 0.0
				k.rotation.y = atan2(dir.x, dir.y); k.interagir(J)
			else:
				J.ir_para(Vector3(ini.x, M.altura(ini.x, ini.y) + 0.4, ini.y), 0)
			await espera(0.3)
			var alvo := 1; var t_par := 0.0; var ult := ini; var t := 0.0
			var tentativas := 0
			while alvo < pts.size() and t < 400.0:
				await get_tree().physics_frame
				var dt := get_physics_process_delta_time(); t += dt
				var no: Node3D = k if k else J
				var eu := Vector2(no.global_position.x, no.global_position.z)
				while alvo < pts.size() - 1 and eu.distance_to(pts[alvo]) < (5.0 if k else 2.0): alvo += 1
				if alvo == pts.size() - 1 and eu.distance_to(pts[alvo]) < 3.0: break
				var para: Vector2 = (pts[alvo] - eu).normalized()
				if k:
					var frente := Vector2(k.global_basis.z.x, k.global_basis.z.z)
					Controles.joystick = Vector2(clampf(frente.angle_to(para) * 2.0, -1, 1), -0.75)
				else:
					J._giro = atan2(-para.x, -para.y); Controles.correr_toque = true; Controles.joystick = Vector2(0, -1)
				if eu.distance_to(ult) > 1.0:
					metros += eu.distance_to(ult); ult = eu; t_par = 0.0
				else:
					t_par += dt
				if no.global_position.y < M.altura(eu.x, eu.y) - 2.0:
					travas.append([modo, r.nome, eu, "caiu por baixo do chão"]); nt += 1
					await foto("trava_%02d_%s" % [travas.size(), modo.replace(" ", "")]); break
				if t_par > 2.0:
					# travou: SEM teleporte. Carro dá ré e tenta desviar (2 vezes); se não sair, anota quem segura, tira foto e encerra a rua
					var o := _bateu(no)
					if k and tentativas < 2:
						tentativas += 1
						var lado := 1.0 if tentativas == 1 else -1.0
						for f in 60:
							Controles.joystick = Vector2(-lado, 0.8); await get_tree().physics_frame
						t_par = 0.0; ult = Vector2(no.global_position.x, no.global_position.z); continue
					travas.append([modo, r.nome, eu, o]); nt += 1
					print("TRAVOU AGORA %s | %s | (%.0f, %.0f) | %s" % [modo, r.nome, eu.x, eu.y, o])
					await foto("trava_%02d_%s" % [travas.size(), modo.replace(" ", "")])
					break
		Controles.joystick = Vector2.ZERO; Controles.correr_toque = false
		if k and J.carro: k.interagir(J)
		print("%s: %d ruas, %.0f m andados, %d travadas" % [modo, ruas.size(), metros, nt])
	for x in travas: print("TRAVOU %s | %s | (%.0f, %.0f) | %s" % [x[0], x[1], x[2].x, x[2].y, x[3]])
	get_tree().quit()
func foto(nome):
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("user://%s.png" % nome)
func _bateu(no) -> String:
	var r := "?"
	if no.has_method("get_slide_collision_count"):
		for i in no.get_slide_collision_count():
			var c = no.get_slide_collision(i)
			if absf(c.get_normal().y) < 0.7:
				var sh = c.get_collider_shape(); var f = sh.shape if sh is CollisionShape3D else null
				var col = c.get_collider(); var dono = col.get_parent() if col else null
				var sc = col.get_script() if col else null
				var e_carro: bool = (sc and "carro" in sc.resource_path) or (col and (col.is_in_group("carros_parados") or col is VehicleBody3D))
				if not e_carro and col:
					for k2 in col.get_children():
						if k2 is CollisionShape3D and k2.shape is BoxShape3D and absf(k2.shape.size.x - 2.0) < 0.3 and k2.shape.size.z >= 3.9: e_carro = true
				if e_carro: return "CARRO no caminho (não é parede)"
				r = "%s [%s] alt %.2f" % [(dono.name if dono and not dono is Window else (col.name if col else "?")), (f.get_class() if f else "?"), c.get_position().y - no.global_position.y]
				if f is BoxShape3D: r += " caixa " + str(f.size.round())
	if r == "?":
		var M2 = get_tree().root.find_child("Mundo", true, false)
		r += " chao=%s vel=%.1f y-chao=%.1f" % [no.is_on_floor() if no.has_method("is_on_floor") else "-", (no.velocity.length() if "velocity" in no else -1.0), no.global_position.y - (M2.altura(no.global_position.x, no.global_position.z) if M2 else 0.0)]
		if "nadando" in no: r += " nadando=%s" % no.nadando
		if "pode_mover" in no: r += " pode_mover=%s" % no.pode_mover
		r += " pausa=%s" % get_tree().paused
	return r
