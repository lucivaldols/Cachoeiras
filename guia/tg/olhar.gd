extends Node3D
# fotos em terceira pessoa: LUGARES = [[x, z, giro, nome], ...] (prefixo do arquivo em FOTO)
var P; var J; var n := 0
const LUGARES := [[-5.0, -196.0, 1.57, "ginasio_leste"], [-19.0, -176.0, 3.14, "ginasio_norte"], [-36.0, -200.0, -1.57, "ginasio_oeste"], [143.0, 48.0, 1.57, "placa_1838"], [143.0, 96.0, 1.57, "contadora"], [143.0, 60.0, 1.57, "mestre_fitas"], [-171.0, -77.0, 1.57, "brigadista"]]
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%s_%02d_%s.png" % [OS.get_environment("FOTO"), n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; P.hud.visible = false; await espera(0.5)
	for l in LUGARES:
		J.ir_para(Vector3(l[0], P.mundo.altura(l[0], l[1]) + 0.3, l[1]), 0); P.mundo.atualizar_blocos(99); J._giro = l[2]; J._cima = -0.25; await espera(1.2); await foto(l[3])
	get_tree().quit()
