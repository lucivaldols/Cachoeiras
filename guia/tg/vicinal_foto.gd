extends Node3D
# Fotos das ruas no jogo (para comparar com o Blender): de cima e na altura do olho.
var P; var n := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://vf_%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); P.hud.visible = false; await espera(0.5)
	var cam := Camera3D.new(); add_child(cam); cam.current = true
	# x, z, altura da câmera, olhar x, olhar z
	for l in [[-899, 2780, 40, -899, 2830], [-899, 2850, 1.7, -899, 2780], [-500, 1500, 60, -500, 1560], [-2112, 3472, 2.2, -2119.6, 3478.9], [-2127, 3486, 2.2, -2119.6, 3478.9], [-92, -2644, 2.2, -98.3, -2650.2], [-1764, -820, 2.2, -1770.3, -825.6], [-384, -1082, 2.2, -389.8, -1088]]:
		P.mundo.alvo = cam; cam.global_position = Vector3(l[0], P.mundo.altura(l[0], l[1]) + l[2], l[1]); P.mundo.atualizar_blocos(99)
		cam.look_at(Vector3(l[3], P.mundo.altura(l[3], l[4]), l[4])); await espera(1.5); await foto("%d_%d_%d" % [l[0], l[1], l[2]])
	get_tree().quit()
