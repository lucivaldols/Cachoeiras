extends Node3D
# botoes de toque no carro, menu que abre, moradores andando na calcada
var P; var J; var n := 0; var erros := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func toca(dedo, p, sim):
	var e := InputEventScreenTouch.new(); e.index = dedo; e.position = p; e.pressed = sim; Input.parse_input_event(e); await get_tree().process_frame
func _ready():
	Jogo.sem_salvar = true; Jogo.leve = "leve" in OS.get_cmdline_user_args(); P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; Controles.toque = true; await espera(0.5)
	var ps := get_tree().get_nodes_in_group("passantes"); vale(ps.size() >= 6, "%d moradores andando" % ps.size())
	var antes := ps.map(func(p): return p.global_position); await espera(4.0)
	var andaram := 0
	for i in ps.size(): if ps[i].global_position.distance_to(antes[i]) > 2.0: andaram += 1
	vale(andaram >= ps.size() / 2, "%d de %d andaram em 4 s" % [andaram, ps.size()])
	for i in 3:
		var p: Passante = ps[i]; var d: Vector3 = Vector3(sin(p.boneco.rotation.y), 0, cos(p.boneco.rotation.y))
		J.ir_para(p.global_position + d * 7 + Vector3.UP, 0); P.mundo.atualizar_blocos(99); J._giro = atan2(d.x, d.z); J._cima = -0.2; await espera(1.2); await foto("morador_%d" % i)
	J.ir_para(ps[0].global_position + Vector3(1.5, 0.5, 0), 0); await espera(0.4); J._giro = PI / 2; await espera(0.3)
	if J.alvo == ps[0]: P.hud.toque.tem_alvo = true; Controles.apertar("interagir"); await espera(0.1); Controles.apertar("interagir", false); await espera(0.5); await foto("cumprimentou")
	# menu
	await foto("menu_fechado"); P.hud._menu.pressed.emit(); await espera(0.3); vale(P.hud._opcoes.visible, "menu abriu"); await foto("menu_aberto")
	P.hud._opcoes.get_child(2).pressed.emit(); await espera(0.3); vale(P.hud.painel != null and not P.hud._opcoes.visible, "Radio abriu pelo menu e o menu fechou"); P.hud.fechar(); await espera(0.3)
	# carro com botoes
	var pk: Carro = get_tree().get_nodes_in_group("carros_parados")[0]
	J.ir_para(pk.porta() + pk.global_basis.x * 1.2, pk.rotation.y - PI / 2); J._giro = pk.rotation.y + PI / 2 + PI; await espera(0.6)
	Controles.apertar("interagir"); await espera(0.1); Controles.apertar("interagir", false); await espera(0.6)
	vale(J.carro == pk and P.hud.toque.dirigindo, "no carro, botoes de dirigir"); var t: ControlesDeToque = P.hud.toque
	var p0 := pk.global_position
	await toca(1, t.botoes.acelerar[0], true); await espera(2.5); await toca(2, t.botoes.direita[0], true); await foto("acelerando_virando"); await espera(1.5)
	vale(J.direcao.y < -0.9 and J.direcao.x > 0.9, "acelerar + virar juntos, forca cheia %s" % J.direcao)
	await toca(2, t.botoes.direita[0], false); await toca(1, t.botoes.acelerar[0], false); await toca(1, t.botoes.frear[0], true); await espera(2.5); vale(pk.vel < 0.5, "freio parou e deu re (%.1f)" % pk.vel); await toca(1, t.botoes.frear[0], false)
	vale(pk.global_position.distance_to(p0) > 10.0, "andou %.0f m" % pk.global_position.distance_to(p0))
	await toca(3, t.botoes.interagir[0], true); await toca(3, t.botoes.interagir[0], false); await espera(0.6); vale(J.carro == null and not t.dirigindo, "saiu pelo botao Sair"); await foto("a_pe_de_novo")
	P.hud.abrir_config(); await espera(0.3); await foto("pausa_volumes")
	var barras: Array = P.hud.painel.find_children("*", "HSlider", true, false); vale(barras.size() == Som.CANAIS.size() + 3, "%d barras: volumes + camera, tamanho, opacidade" % barras.size())
	barras[0].value = 0.3; barras[2].value = 0.0
	vale(absf(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("musica")) - linear_to_db(0.3)) < 0.1 and AudioServer.is_bus_mute(AudioServer.get_bus_index("ambiente")), "musica 30%, ambiente mudo")
	vale(Jogo.d.volumes.musica == 0.3, "volume guardado no jogo salvo"); P.hud.fechar()
	print("ERROS ", erros); get_tree().quit()
