extends Node3D
# Sonda (26/12): diz o que existe em cada ponto "x,z": raio de cima para baixo (colisão) e malhas cuja caixa cobre o ponto.
var P
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); P.hud.visible = false
	await get_tree().create_timer(1.0).timeout
	var esp := get_world_3d().direct_space_state
	var malhas: Array = P.mundo.find_children("*", "MeshInstance3D", true, false)
	for a in OS.get_cmdline_user_args():
		var xz := a.split(","); var x := float(xz[0]); var z := float(xz[1])
		P.mundo.alvo = self; global_position = Vector3(x, 0, z); P.mundo.atualizar_blocos(99)
		for i in 3: await get_tree().physics_frame
		var rq := PhysicsRayQueryParameters3D.create(Vector3(x, 300, z), Vector3(x, -200, z)); var fora: Array[RID] = []
		var s := "SONDA %s:" % a
		for t in 4:
			rq.exclude = fora; var h := esp.intersect_ray(rq)
			if h.is_empty(): break
			s += " [col %s y %.2f]" % [str(h.collider.get_parent().name if h.collider is StaticBody3D else h.collider.name), h.position.y]; fora.append(h.rid)
		for n in malhas:
			var m := n as MeshInstance3D
			if not m.is_visible_in_tree() or not m.mesh: continue
			var c := m.global_transform * m.get_aabb()
			if x > c.position.x and x < c.end.x and z > c.position.z and z < c.end.z and c.size.length() < 30:
				s += " {mesh %s %s}" % [m.name, str(c.size.snapped(Vector3.ONE * 0.1))]
		print(s)
	get_tree().quit()
