extends Node3D
var P
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await get_tree().create_timer(0.5).timeout
	var cam := Camera3D.new(); add_child(cam); cam.current = true
	var p := Vector3(-905.39, P.mundo.altura(-905.39, 2816.24), 2816.24)
	P.mundo.alvo = cam; cam.global_position = p + Vector3(0, 30, 0); P.mundo.atualizar_blocos(99)
	await get_tree().create_timer(1.5).timeout
	for n in P.find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		if not g.is_visible_in_tree(): continue
		var b := g.global_transform * g.get_aabb()
		if b.size.length() > 0 and b.grow(0.5).has_point(p): print("COBRE ", g.get_path(), " ", g.get_class(), " aabb=", b)
	get_tree().quit()
