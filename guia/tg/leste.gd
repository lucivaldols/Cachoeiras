extends Node3D
# Mapa grande: estrada de pedra até a BA-425, a BR, vista de cima do leste e o jogador andando além da borda antiga (x 400).
var P; var J; var n := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://leste_%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; P.hud.visible = false; await espera(0.5)
	print("mapa ", Jogo.mapa.origem, " ", Jogo.mapa.celulas)
	for l in [[380.0, 200.0, 2.6, "estrada_pedra"], [415.0, 262.0, 2.2, "antiga_borda"], [600.0, 290.0, -1.57, "ba425"], [730.0, 300.0, 1.57, "fim_leste"]]:
		J.ir_para(Vector3(l[0], P.mundo.altura(l[0], l[1]) + 0.3, l[1]), 0); P.mundo.atualizar_blocos(99); J._giro = l[2]; J._cima = -0.22; await espera(1.5)
		print(l[3], " jogador ", J.global_position.snapped(Vector3.ONE * 0.01), " chao ", snapped(P.mundo.altura(l[0], l[1]), 0.01)); await foto(l[3])
	var c := Camera3D.new(); add_child(c); c.far = 4000
	for v in [[Vector3(560, 260, 520), Vector3(520, 40, 230), "cima_leste"], [Vector3(150, 420, 480), Vector3(250, 30, 60), "cima_tudo"]]:
		c.global_position = v[0]; c.look_at(v[1]); c.make_current(); P.mundo.alvo = c; P.mundo.atualizar_blocos(99); await espera(2.0); await foto(v[2])
	get_tree().quit()
