extends Node3D
func _ready():
	var P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	Jogo.sem_salvar = true; P.comecar("Guia", false); await get_tree().create_timer(1.0).timeout
	P.hud.visible = false
	for cx in [[155.0, 80.0, 110.0, "vila"], [190.0, 90.0, 150.0, "vila_larga"]]:
		P.jogador.ir_para(Vector3(cx[0], 45, cx[1])); P.mundo.atualizar_blocos(999)
		var c := Camera3D.new(); add_child(c); c.projection = Camera3D.PROJECTION_ORTHOGONAL; c.size = cx[2]; c.keep_aspect = Camera3D.KEEP_HEIGHT
		c.position = Vector3(cx[0], 200, cx[1]); c.rotation_degrees = Vector3(-90, 0, 0); c.far = 400; c.make_current()
		for i in 30: await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("user://%s.png" % cx[3]); c.queue_free()
	get_tree().quit()
