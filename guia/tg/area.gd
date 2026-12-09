extends Node3D
# golpe em area e missoes iguais para todos os personagens
var P; var J; var erros := 0
func espera(s): await get_tree().create_timer(s).timeout
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; await espera(0.5)
	var bichos: Array = []
	for m: Mob in get_tree().get_nodes_in_group("perigo"):
		if not m.chefe and m.acordado() and bichos.size() < 3: bichos.append(m)
	var c: Vector3 = J.global_position
	for i in bichos.size():
		var b: Mob = bichos[i]; var a := TAU * i / bichos.size(); b._casa = c + Vector3(cos(a), 0, sin(a)) * 1.8; b.global_position = b._casa; b.coragem = 1000.0
	await espera(0.2); Jogo.d.vida = 100; J.escudo = 30.0
	Controles.apertar("atacar"); await get_tree().physics_frame; Controles.apertar("atacar", false); await espera(0.6)
	var feridos := bichos.filter(func(b): return b.coragem < 1000.0).size()
	vale(bichos.size() == 3 and feridos == 3, "um golpe acertou %d de %d bichos em volta" % [feridos, bichos.size()])
	Jogo.d.missoes["nascente"] = {"estado": "concluida", "n": 1}; Jogo.aceitar("bichos"); Jogo.d.moedas = 77
	P._voltar(); await espera(0.5); P.comecar("Aventureira", true); await espera(0.5)
	vale(Jogo.d.personagem == "Aventureira" and Jogo.estado("nascente") == "concluida" and Jogo.estado("bichos") == "ativa" and Jogo.d.moedas == 77, "trocou de personagem e as missoes continuam")
	print("ERROS ", erros); get_tree().quit()
