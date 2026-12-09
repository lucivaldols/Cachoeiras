extends Node3D
# item na mao e golpe, de perto
func _ready():
	var l := DirectionalLight3D.new(); l.rotation = Vector3(-0.8, -0.5, 0); add_child(l)
	var w := WorldEnvironment.new(); w.environment = Environment.new(); w.environment.background_mode = 1; w.environment.background_color = Color("8fb0c0"); w.environment.ambient_light_source = 2; w.environment.ambient_light_color = Color.WHITE; w.environment.ambient_light_energy = 0.5; add_child(w)
	var c := Camera3D.new(); add_child(c); c.position = Vector3(-2.6, 1.6, 5.0); c.look_at(Vector3(0, 0.9, 0)); c.fov = 34; c.current = true
	var B := []
	for i in 5:
		var b := Boneco.criar("personagens/" + Jogo.PERSONAGENS[i]); add_child(b); b.position.x = (i - 2) * 1.5; b.tocar("Parado"); B.append(b)
	var n := 0
	for it in ["itens/Item_Cajado", "itens/Item_Lanterna"]:
		for b in B: b.segurar(it)
		for an in ["Parado"]:
			for b in B: b.tocar(an)
			await get_tree().create_timer(0.5).timeout
			n += 1; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("user://%d.png" % n)
		for t in [0.12, 0.26]:
			for b in B: b.golpear()
			await get_tree().create_timer(t).timeout
			n += 1; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("user://%d.png" % n)
			await get_tree().create_timer(0.8).timeout
			for b in B: b.tocar("Parado")
	get_tree().quit()
