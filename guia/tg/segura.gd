extends Node3D
# foto de longe: parado fora do circulo por 12 s, sem levar ataque, e a foto sai
var P; var J; var n := 0; var erros := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; await espera(0.5)
	for m: Mob in get_tree().get_nodes_in_group("perigo"):
		if m.especie in Jogo.d.album: continue
		var R: float = m.perto_demais(); var achou := false; Jogo.d.vida = 100
		for k in 12: # procura um lado sem tronco na frente
			var a := k * TAU / 12; var q := m.global_position + Vector3(cos(a), 0, sin(a)) * (R + 1.2); q.y = P.mundo.altura(q.x, q.z) + 0.2
			J.ir_para(q, 0); P.mundo.atualizar_blocos(99); J._giro = atan2(cos(a), sin(a)) + 0.25; await espera(0.5)
			if J.alvo == m: achou = true; break
		vale(achou, "%s: da para mirar a %.1f m (ataca a %.1f, foto ate %.0f)" % [m.especie, m.distancia(), R, m.alcance]); Jogo.d.vida = 100; await foto(m.especie); await espera(12)
		vale(Jogo.d.vida == 100 and m.distancia() > R, "%s nao atacou em 12 s" % m.especie); Controles.apertar("interagir"); await espera(0.1); Controles.apertar("interagir", false); await espera(0.3); vale(m.especie in Jogo.d.album, m.especie + " no album"); await espera(5); vale(Jogo.d.vida == 100 or m.p.corre > 0, "depois da foto, vida %d" % Jogo.d.vida)
		if m.p.corre == 0: J.ir_para(m.global_position + Vector3(1, 0.3, 0), 0); await espera(3); vale(Jogo.d.vida < 100, m.especie + " ataca quem entra no circulo")
	print("ERROS ", erros); get_tree().quit()
