extends Node3D
# Fase B (26/12): malhas (e materiais) cuja caixa cobre cada ponto "x,z" — para saber de onde vem uma parede.
var P
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await get_tree().create_timer(1.0).timeout
	for a in OS.get_cmdline_user_args():
		var xz := a.split(","); var p := Vector2(float(xz[0]), float(xz[1]))
		for n in P.find_children("*", "MeshInstance3D", true, false):
			var m := n as MeshInstance3D
			if not m.mesh or not m.is_visible_in_tree(): continue
			var c := m.global_transform * m.get_aabb()
			if p.x < c.position.x or p.x > c.end.x or p.y < c.position.z or p.y > c.end.z or c.size.length() > 80: continue
			var s := "QM %s %s pai=%s:" % [a, m.name, m.get_parent().name]
			for i in m.mesh.get_surface_count():
				var o := m.mesh.surface_get_material(i); var ov := m.get_surface_override_material(i)
				s += " [%s %s ov=%s]" % [o.resource_name if o else "-", o.get_class() if o else "", ov.get_class() if ov else "-"]
			if m.material_override: s += " MO=" + m.material_override.get_class()
			print(s)
	get_tree().quit()
