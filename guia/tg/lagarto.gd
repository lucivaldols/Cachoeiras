extends Node3D
var P; var J
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; await espera(0.5)
	var ls = get_tree().get_nodes_in_group("bichos").filter(func(x): return x.especie == "Lagarto")
	for b in ls.slice(0, 3):
		var p: Vector3 = b.global_position; print("lagarto em ", p)
		for k in 8:
			var o := p + Vector3(cos(k * 0.8), 0, sin(k * 0.8)) * 3.0; J.ir_para(Vector3(o.x, P.mundo.altura(o.x, o.z) + 0.2, o.z)); var d: Vector3 = b.global_position - J.global_position; J._giro = atan2(-d.x, -d.z); J._cima = -0.3
			await espera(0.35)
			print("  k", k, " dist ", snappedf(J.global_position.distance_to(b.global_position), 0.1), " alvo ", J.alvo, " pode ", b.pode_interagir(), " visivel ", b.visible, " ", b.global_position)
	get_tree().quit()
