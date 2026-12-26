extends Node3D
# Moto de trilha: o jogador sobe e fica sentado; fotos de lado, frente, de trás (câmera do jogo) e deitando na curva.
var P; var J; var n := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://moto_%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; P.hud.visible = false; await espera(0.5)
	var m: Carro = null
	for k in get_tree().get_nodes_in_group("carros_parados"):
		if k.modelo == "Moto": m = k
	print("moto em ", m.global_position, " chao ", P.mundo.altura(m.global_position.x, m.global_position.z), " rodas ", m._rodas.size(), " frente ", m._frente.size())
	var c := Camera3D.new(); add_child(c); c.fov = 50
	var mp: Vector3 = m.global_position; var f: Vector3 = m.global_basis.z; var l: Vector3 = m.global_basis.x
	c.global_position = mp + l * 3.2 + Vector3.UP * 1.0; c.look_at(mp + Vector3.UP * 0.6); c.make_current(); P.mundo.alvo = c; P.mundo.atualizar_blocos(99); await espera(1.0); await foto("vazia_lado")
	J.ir_para(m.porta(), 0); await espera(0.3); m.interagir(J); await espera(1.0)
	print("piloto ", J.visual.global_position, " visivel ", J.visual.visible, " anim ", J.boneco.atual)
	for v in [[l * 3.0 + Vector3.UP * 1.1, "lado"], [f * 3.2 + l * 1.6 + Vector3.UP * 1.4, "frente"], [-l * 2.6 - f * 1.2 + Vector3.UP * 1.6, "tras_outro_lado"]]:
		c.global_position = mp + v[0]; c.look_at(mp + Vector3.UP * 0.9); c.make_current(); await espera(0.6); await foto(v[1])
	J.camera.make_current(); await espera(1.0); await foto("camera_do_jogo")
	m._inclina = -0.38; m._assentar(); c.global_position = mp + f * 4.0 + Vector3.UP * 1.0; c.look_at(mp + Vector3.UP * 0.8); c.make_current(); await espera(0.6); await foto("curva")
	get_tree().quit()
