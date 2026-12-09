extends Node3D
# acha chao plano, seco, fora da rua e sem parede perto de cada alvo; imprime JSON
const C0 := Vector2(160.95, 89.45)
func _ready():
	var m := Mundo.new(); add_child(m)
	await get_tree().physics_frame; await get_tree().physics_frame
	var u := Vector2(5.1, 16.3).normalized(); var v := Vector2(-u.y, u.x)
	var A := {
		"igreja": C0 + v * 15, "placa_1838": C0 + v * 14 + u * 9, "placa_1839": C0 + v * 14 - u * 9, "placa_1956": C0 + v * 26 + u * 12, "placa_2020": C0 + v * 26 - u * 12,
		"npc_contadora": C0 + v * 18 + u * 4, "npc_fitas": C0 + v * 30, "npc_palha": Vector2(149, 60), "npc_raizeira": Vector2(205, 120), "npc_guardiao": Vector2(-160, -66),
		"erva_1": Vector2(212, 124), "erva_2": Vector2(200, 130), "erva_3": Vector2(214, 112), "erva_4": Vector2(196, 112),
		"gaiola": Vector2(178, 30), "engenho": Vector2(235, 70), "danca": C0 + v * 34,
		"nascente_2": Vector2(-200, -332), "nascente_3": Vector2(-95, -358), "poco_escuro": Vector2(-255, -362),
		"caatinga": Vector2(-40, -150), "mata": Vector2(-300, -205), "campo_rupestre": Vector2(-432, -250),
		"sempre_viva_1": Vector2(-425, -232), "sempre_viva_2": Vector2(-445, -272), "sempre_viva_3": Vector2(-412, -212), "sempre_viva_4": Vector2(-452, -298),
		"garimpo": Vector2(-150, -352), "ruinas_brejo": Vector2(60, -60), "timbo": Vector2(250, 180),
		"paredao": Vector2(-446, -195), "gruta": Vector2(-318, 110),
		"queimada_1": Vector2(16, -378), "queimada_2": Vector2(-24, 256), "queimada_3": Vector2(-426, -140), "queimada_4": Vector2(374, 42)}
	var s := get_world_3d().direct_space_state; var R := {}
	for k in A:
		var c: Vector2 = A[k]; var achou := false
		for raio in range(0, 44, 2):
			var passos: int = maxi(1, raio * 3)
			for i in passos:
				var a := i * TAU / passos; var q := c + Vector2(cos(a), sin(a)) * raio
				var raio_luz := s.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, 140, q.y), Vector3(q.x, -5, q.y), 1))
				var h: float = raio_luz.position.y if raio_luz else m.altura(q.x, q.y)
				var lo := h; var hi := h; var ok := true
				for j in 10:
					var b := j * TAU / 10
					for r in [1.5, 3.5]:
						var x: float = q.x + cos(b) * r; var z: float = q.y + sin(b) * r
						var rl := s.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, 140, z), Vector3(x, -5, z), 1)); var y: float = rl.position.y if rl else m.altura(x, z)
						lo = minf(lo, y); hi = maxf(hi, y)
						if m.nivel_agua(x, z) > y - 0.3 or m.tem_calcamento(x, z): ok = false
				if not ok or hi - lo > 0.9: continue
				var f := SphereShape3D.new(); f.radius = 1.6; var pq := PhysicsShapeQueryParameters3D.new(); pq.shape = f; pq.transform.origin = Vector3(q.x, h + 2.2, q.y); pq.collision_mask = 1
				if s.intersect_shape(pq, 4).size() > 0: continue
				R[k] = [snappedf(q.x, 0.1), snappedf(h, 0.01), snappedf(q.y, 0.1), raio]; achou = true; break
			if achou: break
		if not achou: R[k] = null
	print("ACHOU ", JSON.stringify(R)); get_tree().quit()
