extends Node3D
var P
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await get_tree().create_timer(0.5).timeout
	for n in P.find_children("Trilhas e estradas*", "MeshInstance3D", true, false):
		var m := n as MeshInstance3D
		print("VIC ", m.name, " vis=", m.is_visible_in_tree(), " aabb=", m.global_transform * m.get_aabb(), " surf=", m.mesh.get_surface_count(), " mat=", m.get_active_material(0), " ", m.mesh.surface_get_material(0).resource_name if m.mesh.surface_get_material(0) else "")
		var a := m.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX] as PackedVector3Array
		for i in [0, a.size()/3, a.size()/2]:
			var p := m.global_transform * a[i]
			print("  v ", p, " chao=", P.mundo.altura(p.x, p.z))
	get_tree().quit()
