extends Node3D
# avisos nunca se cobrem; escudo, grito, golpe e bancas em lugar aberto
var P; var J; var n := 0; var ruim := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func confere(o):
	await espera(0.4); var H = P.hud; var L := []
	for a in H._avisos.get_children(): L.append(a.get_global_rect())
	if H._chefe.visible: L.append(H._chefe.get_global_rect())
	L.append(H._mapa.get_global_rect()); L.append(H._vida.get_parent().get_global_rect())
	var bate := 0
	for i in L.size():
		for k in i:
			if L[i].grow(-1).intersects(L[k].grow(-1)): bate += 1
	ruim += bate; print(o, " avisos ", H._avisos.get_child_count(), " batidas ", bate)
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Mulher" if "Mulher" in Jogo.PERSONAGENS else Jogo.PERSONAGENS[2], false); J = P.jogador; await espera(1)
	for t in ["Um aviso curto", "Falta mana para o escudo. Beba água.", "Falta mana para o escudo. Beba água.", "Ufa! 500 metros correndo. Descanse andando por 15 s."]: Jogo.aviso.emit(t)
	await confere("quatro textos"); Jogo.especie_registrada.emit("Tatu"); Jogo.especie_registrada.emit("Cobra"); Jogo.aviso.emit("Você subiu para o nível 2!"); await confere("fichas"); await foto("avisos")
	P.hud.abrir_mochila(); await espera(1); await foto("mochila"); print("escondidos ", not P.hud._avisos.visible); P.hud.fechar(); await confere("volta")
	Jogo.d.itens["cajado"] = 1; Jogo.equipar("cajado"); Jogo.aceitar("fogo"); await espera(0.3); var b = get_tree().get_nodes_in_group("chefes")[0]
	J.ir_para(b._casa + Vector3(5, 0.5, 3), 0); P.mundo.atualizar_blocos(99); J._giro = atan2(5, 3) + 0.5; await espera(0.6); await confere("chefe"); J.defender(); await espera(0.4); await foto("escudo"); J.gritar(); await espera(0.18); await foto("grito"); await espera(1.0); J.atacar(); await espera(0.14); await foto("golpe")
	for v in get_tree().get_nodes_in_group("lojas"):
		var f := Vector3(sin(v._giro), 0, cos(v._giro)); J.ir_para(v.global_position + f * 3.5 + f.cross(Vector3.UP) * 1.2 + Vector3.UP * 0.2, 0); P.mundo.atualizar_blocos(99); J._giro = v._giro; await espera(0.8); await foto("loja_" + v.id)
	print("BATIDAS ", ruim); get_tree().quit()
