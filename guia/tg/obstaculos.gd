extends Node3D
# Varre cada metro quadrado de rua (guia/v/rua.bin, 801x801 a partir de -400) e anota o que tem colisão em pé nela,
# de 0,35 m a 1,8 m acima do chão. Saída: v/bloqueio.bin (1 = bloqueado) e a lista por objeto.
const DIR := "C:/Users/Lucivaldo/Desktop/Caca_Cachoeiras_Vila3D/guia/v/"
func _ready():
	Jogo.sem_salvar = true; Jogo.leve = true
	var P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await get_tree().create_timer(1.0).timeout
	for c in get_tree().get_nodes_in_group("carros_parados"): c.queue_free()     # carro anda; aqui só o que é fixo
	await get_tree().physics_frame
	var R := FileAccess.get_file_as_bytes(DIR + "rua.bin"); var N := 801
	var B := PackedByteArray(); B.resize(N * N)
	var e := get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new(); var cx := BoxShape3D.new(); cx.size = Vector3(0.6, 1.45, 0.6); q.shape = cx
	var por := {}; var n := 0
	for j in N:
		for i in N:
			if R[j * N + i] != 1: continue
			var x := -400.0 + i; var z := -400.0 + j
			var y: float = P.mundo.altura(x, z)
			var rr := e.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, y + 60, z), Vector3(x, y - 60, z)))
			if rr and str(rr.collider.name).begins_with("Chao"): y = rr.position.y
			q.transform = Transform3D(Basis(), Vector3(x, y + 0.35 + 0.725, z))
			for h in e.intersect_shape(q, 4):
				var c = h.collider
				if str(c.name).begins_with("Chao") or c is CharacterBody3D or c.is_in_group("pessoas"): continue
				var pai = c.get_parent(); var nome := str(pai.name if pai and pai is MeshInstance3D else c.name)
				if nome.begins_with("@"): nome += " em (%.0f,%.0f) filhos %s" % [c.global_position.x, c.global_position.z, str(c.get_children().map(func(k): return k.shape.get_class() + (str(k.shape.size) if k.shape is BoxShape3D else "") if k is CollisionShape3D else k.name))]
				B[j * N + i] = 1; n += 1
				if not por.has(nome): por[nome] = [0, x, z]
				por[nome][0] += 1
				break
		if j % 100 == 0: await get_tree().process_frame
	var f := FileAccess.open(DIR + "bloqueio.bin", FileAccess.WRITE); f.store_buffer(B); f.close()
	var lista := por.keys(); lista.sort_custom(func(a, b): return por[a][0] > por[b][0])
	for k in lista: print("BLOQ %4d m2 | %s | (%.0f, %.0f)" % [por[k][0], k, por[k][1], por[k][2]])
	print("RUA BLOQUEADA: %d m2" % n)
	get_tree().quit()
