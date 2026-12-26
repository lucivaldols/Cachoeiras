extends Node3D
# pontos de calçamento (piso.png) na vila; anda 1,2 s em 4 direções; anota o que segura o jogador
var P; var J
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; Jogo.leve = true
	P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; await espera(1.5)
	var M = P.mundo; var rng := RandomNumberGenerator.new(); rng.seed = 5
	var pts := []
	while pts.size() < 70:
		var x := rng.randf_range(-250, 250); var z := rng.randf_range(-300, 250)
		if M.tem_calcamento(x, z): pts.append(Vector2(x, z))
	var n := 0; var trav := 0; var em := {}
	for a in pts:
		for g in [0.0, PI / 2, PI, -PI / 2]:
			J.ir_para(Vector3(a.x, M.altura(a.x, a.y) + 0.4, a.y), 0); await espera(0.25)
			J._giro = g; var p0: Vector3 = J.global_position
			Controles.joystick = Vector2(0, -1); await espera(1.2); Controles.joystick = Vector2.ZERO
			n += 1
			var d := Vector2(J.global_position.x - p0.x, J.global_position.z - p0.z).length()
			if d < 2.5:
				trav += 1; var k := "nada"
				for i in J.get_slide_collision_count():
					var c := J.get_slide_collision(i)
					if absf(c.get_normal().y) < 0.7:
						var sh = c.get_collider_shape()
						var f = sh.shape if sh is CollisionShape3D else null
						k = (f.get_class() if f else str(sh)) + (" alt %.2f" % (c.get_position().y - J.global_position.y))
						if f is BoxShape3D: k += " caixa %s" % str(f.size.round())
				em[k.split(" alt")[0]] = em.get(k.split(" alt")[0], 0) + 1
				if trav <= 15: print("TRAVOU (%.0f,%.0f) dir %.0f° andou %.1f: %s" % [a.x, a.y, rad_to_deg(g), d, k])
	print("tentativas %d travou %d" % [n, trav]); print("bateu em ", em); get_tree().quit()
