extends Node3D
# Caixa (AABB no mundo) das malhas cujo nome começa com cada argumento.
var P
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await get_tree().create_timer(0.5).timeout
	for a in OS.get_cmdline_user_args():
		for n in P.mundo.get_node("MundoBlender").find_children(a + "*", "MeshInstance3D", true, false):
			var c: AABB = (n as MeshInstance3D).global_transform * (n as MeshInstance3D).get_aabb()
			print("CX ", n.name, " de ", c.position.snapped(Vector3.ONE * 0.1), " ate ", c.end.snapped(Vector3.ONE * 0.1))
	get_tree().quit()
