extends Node3D
# Lista malhas em forma de caixa (poucos vértices, > 1,5 m nos 3 lados) perto da vila, para achar blocos soltos.
var P
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); P.hud.visible = false
	await get_tree().create_timer(1.0).timeout
	var malhas: Array = P.mundo.find_children("*", "MeshInstance3D", true, false)
	for n in malhas:
		var m := n as MeshInstance3D
		if not m.mesh: continue
		var c := m.global_transform * m.get_aabb()
		if absf(c.get_center().x) > 300 or absf(c.get_center().z) > 300: continue
		if c.size.x < 1.5 or c.size.z < 1.5 or c.size.y < 1.2 or c.size.length() > 25: continue
		var nv := 0
		for i in m.mesh.get_surface_count(): nv += (m.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
		if nv > 40: continue
		var mats := []
		for i in m.mesh.get_surface_count(): mats.append(m.mesh.surface_get_material(i).resource_name if m.mesh.surface_get_material(i) else "-")
		print("CAIXA %s | %.1f %.1f y %.1f | %s | nv %d | %s | vis %s" % [m.name, c.get_center().x, c.get_center().z, c.position.y, str(c.size.snapped(Vector3.ONE * 0.1)), nv, str(mats), m.is_visible_in_tree()])
	get_tree().quit()
