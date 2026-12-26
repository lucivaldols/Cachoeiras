extends Node3D
# anda pelos caminhos dos carros (seguem as ruas) e anota onde o jogador trava e em quê
var P; var J
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; Jogo.leve = true
	P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; await espera(1.5)
	var trechos := 0; var travou := 0; var em := {}
	var C = JSON.parse_string(FileAccess.get_file_as_string("res://data/carros.json"))
	for v in C.voltas:
		var pts: Array = v.pontos
		for i in range(0, pts.size() - 4, 6):
			var a := Vector2(pts[i][0], pts[i][1]); var b := Vector2(pts[i + 4][0], pts[i + 4][1])
			if a.distance_to(b) < 4.0: continue
			J.ir_para(Vector3(a.x, P.mundo.altura(a.x, a.y) + 0.3, a.y), 0); await espera(0.3)
			var d := (b - a).normalized(); var p0: Vector3 = J.global_position
			J._giro = atan2(-d.x, -d.y)
			Controles.joystick = Vector2(0, -1); await espera(1.4); Controles.joystick = Vector2.ZERO
			trechos += 1
			var andou := Vector2(J.global_position.x - p0.x, J.global_position.z - p0.z).length()
			if andou < 3.0:
				travou += 1
				var nome := "?"
				for k in J.get_slide_collision_count():
					var c = J.get_slide_collision(k).get_collider()
					if c and absf(J.get_slide_collision(k).get_normal().y) < 0.7: nome = str(c.name) + "/" + (str(c.get_parent().name) if c.get_parent() else "")
				em[nome] = em.get(nome, 0) + 1
				if travou <= 12: print("TRAVOU em (%.0f, %.0f) andou %.1f m, bateu: %s" % [a.x, a.y, andou, nome])
	print("trechos %d, travou %d" % [trechos, travou]); print("bateu em: ", em)
	get_tree().quit()
