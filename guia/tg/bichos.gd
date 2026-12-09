extends Node3D
# todos os bichos, para conferir a cor
func _ready():
	var l := DirectionalLight3D.new(); l.rotation = Vector3(-0.8, 0.5, 0); add_child(l); var w := WorldEnvironment.new(); w.environment = Environment.new(); w.environment.background_mode = 1; w.environment.background_color = Color("8fb0c0"); w.environment.ambient_light_source = 2; w.environment.ambient_light_color = Color.WHITE; w.environment.ambient_light_energy = 0.5; add_child(w)
	var c := Camera3D.new(); add_child(c); c.position = Vector3(0, 3.4, 7); c.look_at(Vector3(0, 0.2, 0)); c.fov = 48; c.current = true; var i := 0
	for n in Jogo.animais.keys() + ["Fogo"]:
		var b := Boneco.criar("animais/" + n if n != "Fogo" else "riscos/Fogo_Florestal"); add_child(b); b.position = Vector3((i % 6 - 2.5) * 1.5, 0, (i / 6 - 1) * 1.9); b.rotation.y = 0.5; b.tocar("Parado"); i += 1
	await get_tree().create_timer(0.6).timeout; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("user://bichos.png"); get_tree().quit()
