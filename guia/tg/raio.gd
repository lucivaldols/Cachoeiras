extends Node3D
var P
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await get_tree().create_timer(1.0).timeout
	var e := get_world_3d().direct_space_state
	for z in [-21.0, -22.5, -24.0, -25.5, -27.0, -31.0, -17.0]:
		for h in [0.5, 1.0, 1.8]:
			var y: float = P.mundo.altura(-55.5, z) + h
			var q := PhysicsRayQueryParameters3D.create(Vector3(-55.5, y, z), Vector3(-66.0, y, z))
			var r := e.intersect_ray(q)
			print("RAIO z %.1f h %.1f -> %s" % [z, h, ("nada" if r.is_empty() else "%s em x %.2f" % [r.collider.get_parent().name, r.position.x])])
	get_tree().quit()
