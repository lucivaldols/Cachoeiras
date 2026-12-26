extends Node3D
# Mede a colisão (raio de cima para baixo) numa grade de 0,5 m em volta de QUEM_X, QUEM_Z e mostra o maior degrau.
func _ready():
	Jogo.sem_salvar = true; Jogo.leve = true
	var P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await get_tree().create_timer(1.0).timeout
	var x0 := float(OS.get_environment("QUEM_X")); var z0 := float(OS.get_environment("QUEM_Z"))
	var e := get_world_3d().direct_space_state
	var linhas := []
	for j in range(-16, 17):
		var l := []
		for i in range(-16, 17):
			var x := x0 + i * 0.5; var z := z0 + j * 0.5
			var r := e.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, 200, z), Vector3(x, -200, z)))
			l.append(r.position.y if r else -999.0)
			if r and i % 4 == 0 and j % 4 == 0: print("PT %.1f %.1f y %.2f %s mundo.altura %.2f" % [x, z, r.position.y, r.collider.name, P.mundo.altura(x, z)])
		linhas.append(l)
	var pior := 0.0; var onde := Vector2.ZERO
	for j in 33:
		for i in 32:
			var d: float = abs(linhas[j][i + 1] - linhas[j][i])
			if d > pior: pior = d; onde = Vector2(x0 + i * 0.5, z0 + (j - 16) * 0.5)
	print("PIOR degrau %.2f m em %s" % [pior, onde])
	get_tree().quit()
