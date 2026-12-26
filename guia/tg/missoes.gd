extends Node3D
# Mapa da Memória: confere as 54 missões novas (dados, fluxo de cada tipo) e fotografa placas e NPCs novos.
var P; var J; var n := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://missoes_%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; P.hud.visible = false; await espera(0.5)
	# 1) dados
	var novas := []
	for m in Jogo.missoes:
		if str(m.alvo).begins_with("m_") or m.dono in ["tropeiro", "torcedora"]: novas.append(m.id)
	print("MISSOES total=", Jogo.missoes.size(), " lugares=", Jogo.lugares.size())
	var falta := []
	for m in Jogo.missoes:
		if m.tipo == "local":
			for p in Jogo.pontos_de(m):
				if not Jogo.mapa.pontos.has(p): falta.append(m.id + ":" + p)
	print("PONTOS_FALTANDO ", falta)
	if false:
		pass
	# 2) um de cada tipo
	for t in [["botafogo", "local", "m_campo"], ["sao_roque", "local", "igreja,m_cruzeiro"], ["quintal_sementes", "compra", "banana"], ["em_2070", "painel", "toque:cerrado,toque:queimou"], ["conjunto_tupi", "radio", "itaitu"], ["estrada", "dirigir", ""]]:
		Jogo.aceitar(t[0])
		if t[1] == "local":
			for p in t[2].split(","): Jogo.visitar(t[0], p)
		elif t[1] == "compra": Jogo.evento("compra", t[2])
		elif t[1] == "painel":
			for p in t[2].split(","): Jogo.painel(p)
		elif t[1] == "radio": Jogo.evento("radio", t[2])
		elif t[1] == "dirigir":
			for i in 40: Jogo.evento("dirigir", "")
		print("FLUXO ", t[0], " -> ", Jogo.estado(t[0]))
	print("OFERTA tropeiro=", Jogo.oferta_de("tropeiro").get("id", ""), " torcedora=", Jogo.oferta_de("torcedora").get("id", ""))
	# 3) fotos
	var c := Camera3D.new(); add_child(c); c.fov = 60
	for k in ["m_memorial", "m_campo", "m_casarao", "m_acai", "m_motor", "m_canavial", "m_cemiterio", "m_escola", "m_clareira", "m_fonte", "m_f_meio", "m_f_paciencia", "m_crista", "m_rezadeira", "torcedora", "tropeiro"]:
		var a: Vector3
		if Jogo.lugares.has(k): var l = Jogo.lugares[k]; a = Vector3(l.x, l.y, l.z)
		else: var q = Jogo.npcs[k]; a = Vector3(q.x, P.mundo.altura(q.x, q.z), q.z)
		var o := a + Vector3(-3, 0, 3); o.y = P.mundo.altura(o.x, o.z)
		J.ir_para(o + Vector3.UP * 0.2, 0)
		c.global_position = o + Vector3.UP * 9.0; c.look_at(a + Vector3.UP * 1.0); c.make_current(); P.mundo.alvo = c; P.mundo.atualizar_blocos(99); await espera(1.6); await foto(k)
	get_tree().quit()
