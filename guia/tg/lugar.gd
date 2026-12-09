extends Node3D
# procura chao plano e livre para bichos e chefes; mede ossos e item da mao
func _ready():
	var m := Mundo.new(); add_child(m)
	var cam := []
	for p in Jogo.mapa.caminho: cam.append(Vector2(p[0], p[1]))
	var dist := func(q: Vector2) -> float:
		var b := INF
		for i in cam.size() - 1: b = minf(b, q.distance_to(Geometry2D.get_closest_point_to_segment(q, cam[i], cam[i + 1])))
		return b
	await get_tree().physics_frame; await get_tree().physics_frame
	var s := get_world_3d().direct_space_state; var L := []
	for x in range(-420, -140, 8):
		for z in range(-410, -70, 8):
			var h := m.altura(x, z); var lo := h; var hi := h; var ok := true
			for k in 12:
				var a := k * TAU / 12; var r := 7.0; var q := m.altura(x + cos(a) * r, z + sin(a) * r); lo = minf(lo, q); hi = maxf(hi, q)
				if m.nivel_agua(x + cos(a) * r, z + sin(a) * r) > q - 0.3 or m.tem_calcamento(x + cos(a) * r, z + sin(a) * r): ok = false
			if not ok or hi - lo > 2.2: continue
			var f := SphereShape3D.new(); f.radius = 7.0; var pq := PhysicsShapeQueryParameters3D.new(); pq.shape = f; pq.transform.origin = Vector3(x, h + 2, z); pq.collision_mask = 1
			L.append([dist.call(Vector2(x, z)), x, z, snappedf(hi - lo, 0.1), s.intersect_shape(pq, 30).size()])
	L.sort(); var n := 0
	for l in L:
		if l[0] > 9 and l[0] < 45: print(l); n += 1
		if n > 80: break
	for p in []:
		var b := Boneco.criar("personagens/" + p); add_child(b); var sk: Skeleton3D = b.find_children("*", "Skeleton3D", true, false)[0]; var i := []
		for k in sk.get_bone_count(): if "item" in sk.get_bone_name(k) or "braco" in sk.get_bone_name(k) or "mao" in sk.get_bone_name(k): i.append(sk.get_bone_name(k))
		print(p, " ", i, " malhas ", sk.find_children("*", "MeshInstance3D", true, false).map(func(o): return o.name)); print(sk.find_children("*", "BoneAttachment3D", true, false).map(func(o): return o.name + ":" + o.bone_name))
	get_tree().quit()
