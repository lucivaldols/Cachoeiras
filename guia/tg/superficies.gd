extends Node3D
# Fase B (26/12): por que cada material do GLB ganhou ou não a textura de parede/madeira/casca.
var P
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await get_tree().create_timer(1.0).timeout
	var conta := {}
	for n in P.mundo.get_node("MundoBlender").find_children("*", "MeshInstance3D", true, false):
		var m := n as MeshInstance3D
		if not m.mesh: continue
		for i in m.mesh.get_surface_count():
			var ov := m.get_surface_override_material(i)
			var o := m.mesh.surface_get_material(i)
			var nome := str(o.resource_name) if o else "-"
			var motivo := "trocado" if ov is ShaderMaterial else "?"
			if motivo == "?" and o is BaseMaterial3D:
				var b := o as BaseMaterial3D
				motivo = "imagem" if b.albedo_texture else ("cor_vertice" if b.vertex_color_use_as_albedo else ("transparente" if b.transparency != 0 else "nome"))
			var arr := m.mesh.surface_get_arrays(i); var tri: int = (arr[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3 if arr[Mesh.ARRAY_INDEX] else 0
			var k := motivo + " | " + nome.rstrip("0123456789.").strip_edges()
			conta[k] = conta.get(k, 0) + tri
	var ks := conta.keys(); ks.sort_custom(func(a, b): return conta[a] > conta[b])
	for k in ks.slice(0, 40): print("SUP ", k, " ", conta[k])
	get_tree().quit()
