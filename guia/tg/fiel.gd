extends Node3D
# Vila igual ao Blender: o jogador fica em pé no chão que aparece? Fotos de rua, meio-fio e casas.
var P; var J; var n := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://fiel_%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; P.hud.visible = false; await espera(0.5)
	var c := Camera3D.new(); add_child(c); c.fov = 60
	for v in [[149, 46, 0.0, "praca"], [120, 20, 2.4, "rua_norte"], [100, 110, 0.8, "rua_sul"], [-40, -42, 1.6, "rua_cemiterio"], [-58, -30, 0.0, "cemiterio_chao"], [200, 70, -1.6, "bar_fofoca"], [60, -110, 3.0, "borracharia"], [10, -40, 1.0, "pousada"], [230, 90, 0.5, "taipa_grama"], [167, 12, 2.0, "artesanally"], [-14, -55, 0.0, "quadra"], [108, 84, 1.2, "mercadinho"]]:
		var a := Vector3(v[0], P.mundo.altura(v[0], v[1]) + 1.5, v[1])
		J.ir_para(a, v[2]); await espera(1.5)
		var p: Vector3 = J.global_position
		print("PE ", v[3], " jogador_y=", snapped(p.y, 0.01), " piso=", snapped(P.mundo.altura(p.x, p.z), 0.01), " dif=", snapped(p.y - P.mundo.altura(p.x, p.z), 0.01))
		var f := Vector3(sin(v[2]), 0, cos(v[2]))
		c.global_position = p - f * 4.5 + Vector3.UP * 2.0; c.look_at(p + f * 6.0 + Vector3.UP * 0.6); c.make_current(); P.mundo.alvo = c; P.mundo.atualizar_blocos(99); await espera(1.4); await foto(v[3])
	get_tree().quit()
