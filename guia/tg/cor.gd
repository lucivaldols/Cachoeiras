extends Node3D
func _ready():
	for n in ["Cobra", "Javali", "Tatu", "Cabra"]:
		var b: Node = load("res://assets/animais/%s.glb" % n).instantiate()
		for m: MeshInstance3D in b.find_children("*", "MeshInstance3D", true, false):
			for s in m.mesh.get_surface_count():
				var t: BaseMaterial3D = m.mesh.surface_get_material(s); print(n, " ", m.name, " ", t.resource_name, " usa cor ", t.vertex_color_use_as_albedo, " ", t.albedo_color, " tem cor ", m.mesh.surface_get_arrays(s)[Mesh.ARRAY_COLOR] != null)
	get_tree().quit()
