extends Node3D
# 26/12: voz nas perguntas dos NPCs, ronco do motor ao acelerar, passantes andando com a olhada para parede
var P; var J; var erros := 0
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; await espera(1.0)
	# 1) pergunta ao pesquisador: a resposta tem que tocar
	var npc: Node = null
	for n in get_tree().get_nodes_in_group("interativo"):
		if n is Npc and n.id == "pesquisador": npc = n
	vale(npc != null, "achou o pesquisador")
	if npc:
		P.hud.conversar(npc); await espera(0.3)
		var c: Array = npc.dados.conversas[0]
		P.hud._falar(npc, c[1], {}); await espera(0.3)
		vale(Som.falando(), "resposta de '%s' tocando" % c[0])
		P.hud.fechar()
	# 2) ronco: entra num carro parado e acelera
	var carro: Node = null
	for n in get_tree().get_nodes_in_group("interativo"):
		if n is CharacterBody3D and n.has_method("porta") and (carro == null or n.global_position.distance_to(J.global_position) < carro.global_position.distance_to(J.global_position)): carro = n
	vale(carro != null, "achou um carro")
	if carro:
		carro.interagir(J); await espera(0.5)
		vale(carro._som_motor.playing, "motor ligado ao entrar")
		var p0: float = carro._som_motor.pitch_scale
		Controles.joystick = Vector2(0, -1); await espera(3.0)
		var p1: float = carro._som_motor.pitch_scale
		Controles.joystick = Vector2.ZERO
		print("tom parado %.2f, acelerando %.2f, vel %.1f" % [p0, p1, carro.vel])
		vale(p1 > p0 + 0.3, "tom sobe ao acelerar")
		carro.interagir(J); await espera(0.3)
		vale(not carro._som_motor.playing, "motor desliga ao sair")
	# 3) passantes andam
	var ps := get_tree().get_nodes_in_group("passantes")
	var antes := ps.map(func(p): return p.global_position)
	await espera(6.0)
	var andaram := 0
	for i in ps.size(): if ps[i].global_position.distance_to(antes[i]) > 0.5: andaram += 1
	print("passantes %d, andaram %d" % [ps.size(), andaram])
	vale(ps.size() == 0 or andaram > 0, "passantes continuam andando")
	print("ERROS: ", erros); get_tree().quit()
