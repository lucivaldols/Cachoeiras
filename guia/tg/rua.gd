extends Node3D
# fotos das ruas: calcada, guia e casas fora do leito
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
	var c: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/carros.json"))
	var lugares := [[140.0, 46.0, 0.0], [133.0, 92.0, 2.2], [130.0, 88.0, 1.6], [60.0, -6.0, 1.8], [30.0, -60.0, 2.5], [200.0, 60.0, -1.0], [-40.0, -40.0, 0.7], [95.0, 60.0, 0.0], [170.0, 130.0, 3.0]]
	for l in lugares:
		J.ir_para(Vector3(l[0], P.mundo.altura(l[0], l[1]) + 0.3, l[1]), 0); P.mundo.atualizar_blocos(99); J._giro = l[2]; J._cima = -0.12; await espera(1.0); await foto("rua_%d_%d" % [l[0], l[1]])
	J.ir_para(Vector3(140, P.mundo.altura(140, 46) + 0.3, 46), 0); J._giro = 0.0; J.trocar_camera() if J.has_method("trocar_camera") else null; await espera(0.6)
	print("altura no meio da rua e na calcada: ", P.mundo.altura(140, 46))
	get_tree().quit()
