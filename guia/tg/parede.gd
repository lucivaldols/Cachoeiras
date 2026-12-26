extends Node3D
# 26/12: o jogador não atravessa parede de casa do GLB (a colisão "parede" tinha sumido na 0.10.6)
var P; var J; var erros := 0
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; await get_tree().create_timer(1.0).timeout
	var corpos: int = P.mundo.get_node("MundoBlender").find_children("*", "StaticBody3D", true, false).size()
	vale(corpos > 200, "paredes e troncos do GLB com colisão: %d corpos" % corpos)
	# rua em frente à Casa rosa das janelas azuis (fachada em x -57,9): tenta as 4 direções (o joystick segue a câmera)
	var menor := 999.0
	for d: Vector2 in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]:
		J.global_position = Vector3(-55.5, P.mundo.altura(-55.5, -24.0) + 0.3, -24.0); J.velocity = Vector3.ZERO
		await get_tree().create_timer(0.4).timeout
		Controles.joystick = d
		await get_tree().create_timer(2.5).timeout
		Controles.joystick = Vector2.ZERO
		print("direcao ", d, " x final %.2f" % J.global_position.x)
		menor = minf(menor, J.global_position.x)
	vale(menor < -56.8, "chegou até a parede (x %.2f)" % menor)
	vale(menor > -58.0, "não entrou na casa (fachada em -57,9)")
	print("ERROS: ", erros); get_tree().quit()
