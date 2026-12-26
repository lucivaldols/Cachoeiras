extends Node3D
# Vila 3D: fotos em terceira pessoa nos lugares da vila e duas vistas de cima; conta erros de carga.
var P; var J; var n := 0
const LUGARES := [[149.0, 46.0, 0.0, "inicio"], [150.0, 70.0, 3.14, "igreja_frente"], [143.0, 48.0, 1.57, "praca_oeste"], [175.0, 60.0, -1.57, "praca_leste"], [120.0, 20.0, 2.4, "rua_norte"], [100.0, 110.0, 0.8, "rua_sul"]]
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://v3_%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; P.hud.visible = false; await espera(0.5)
	print("inicio=", J.global_position, " chao=", P.mundo.altura(J.global_position.x, J.global_position.z))
	for l in LUGARES:
		J.ir_para(Vector3(l[0], P.mundo.altura(l[0], l[1]) + 0.3, l[1]), 0); P.mundo.atualizar_blocos(99); J._giro = l[2]; J._cima = -0.25; await espera(1.5)
		print(l[3], " jogador y=", snapped(J.global_position.y, 0.01), " chao=", snapped(P.mundo.altura(l[0], l[1]), 0.01)); await foto(l[3])
	var c := Camera3D.new(); add_child(c); c.far = 3000
	for v in [[Vector3(150, 160, 230), Vector3(150, 40, 70), "cima_sul"], [Vector3(-60, 220, 60), Vector3(120, 40, 60), "cima_oeste"], [Vector3(160, 0, 30), Vector3(142, 0, -6), "torre"], [Vector3(150, 0, 62), Vector3(150, 0, 92), "igreja_perto"], [Vector3(152, -1, 63), Vector3(158, -1, 59), "vendedora"], [Vector3(141, -1, 36), Vector3(147, -1, 32), "dona_palha"]]:
		if v[0].y == 0.0: v[0].y = P.mundo.altura(v[0].x, v[0].z) + 3.0; v[1].y = P.mundo.altura(v[1].x, v[1].z) + 10.0
		elif v[0].y == -1.0: v[0].y = P.mundo.altura(v[0].x, v[0].z) + 2.0; v[1].y = P.mundo.altura(v[1].x, v[1].z) + 0.9
		c.global_position = v[0]; c.look_at(v[1]); c.make_current(); P.mundo.alvo = c; P.mundo.atualizar_blocos(99); await espera(1.5); await foto(v[2])
	get_tree().quit()
