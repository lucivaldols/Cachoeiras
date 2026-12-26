extends Node3D
# Diz que objeto do GLB tem colisão perto de um ponto (QUEM_X, QUEM_Z).
func _ready():
	Jogo.sem_salvar = true; Jogo.leve = true
	var P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await get_tree().create_timer(1.0).timeout
	var x := float(OS.get_environment("QUEM_X")); var z := float(OS.get_environment("QUEM_Z"))
	var q := PhysicsShapeQueryParameters3D.new(); var s := SphereShape3D.new(); s.radius = 4.0; q.shape = s
	var y: float = P.mundo.altura(x, z)
	q.transform = Transform3D(Basis(), Vector3(x, y + 1.0, z))
	for r in get_world_3d().direct_space_state.intersect_shape(q, 32):
		var c = r.collider; var cam := []
		var n = c
		for k in 4:
			if n == null: break
			cam.append(str(n.name)); n = n.get_parent()
		var aabb := ""
		var pai = c.get_parent()
		if pai is MeshInstance3D: aabb = str(pai.global_transform * pai.get_aabb())
		var formas := []
		for f in c.get_children(): if f is CollisionShape3D: formas.append("%s %s" % [f.shape.get_class(), str(f.shape.size) if f.shape is BoxShape3D else ""])
		var irmaos := []
		for k2 in c.get_parent().get_children().slice(0, 6): irmaos.append(str(k2.name) + ":" + k2.get_class())
		print("COL ", " < ".join(cam), " ", c.get_class(), " pos ", c.global_position, " formas ", formas, " script ", c.get_script(), " grupos ", c.get_groups(), " irmaos ", irmaos, " ", aabb)
	get_tree().quit()
