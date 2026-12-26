extends Node3D
# Fotos das ruas no jogo (para comparar com o Blender): de cima e na altura do olho.
var P; var n := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://rf_%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); P.hud.visible = false; await espera(0.5)
	var cam := Camera3D.new(); add_child(cam); cam.current = true
	# x, z, altura da câmera, olhar x, olhar z
	for l in [[-8, 20, 14, -8, 40], [0, -10, 1.7, -10, 30], [-180, -95, 14, -188, -115], [-175, -100, 1.7, -195, -125], [30, -30, 18, 42, -15], [-20, 60, 25, -20, 20]]:
		P.mundo.alvo = cam; cam.global_position = Vector3(l[0], P.mundo.altura(l[0], l[1]) + l[2], l[1]); P.mundo.atualizar_blocos(99)
		cam.look_at(Vector3(l[3], P.mundo.altura(l[3], l[4]), l[4])); await espera(1.5); await foto("%d_%d_%d" % [l[0], l[1], l[2]])
	get_tree().quit()
