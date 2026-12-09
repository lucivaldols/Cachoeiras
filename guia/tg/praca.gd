extends Node3D
var P; var J; var n := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; P.hud.visible = false; await espera(0.5)
	var cam := Camera3D.new(); add_child(cam); cam.current = true
	for l in [[160, 60, 40, 150, 46], [175, 120, 40, 165, 95], [140, 100, 30, 160, 80], [190, 40, 30, 165, 70], [158, 75, 70, 158, 76.5]]:
		P.mundo.alvo = cam; cam.global_position = Vector3(l[0], P.mundo.altura(l[0], l[1]) + l[2], l[1]); P.mundo.atualizar_blocos(99)
		cam.look_at(Vector3(l[3], P.mundo.altura(l[3], l[4]), l[4])); await espera(1.0); await foto("praca_%d_%d" % [l[0], l[1]])
	get_tree().quit()
