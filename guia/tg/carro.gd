extends Node3D
# carros: entra na picape, dirige, sai; carros da volta andam; radio: estacoes, pausa, volume, radio livre; missoes novas em fila
var P; var J; var n := 0; var erros := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func aperta(a, t := 0.1):
	Controles.apertar(a); await espera(t); Controles.apertar(a, false); await espera(0.2)
func _ready():
	Jogo.sem_salvar = true; Jogo.leve = "leve" in OS.get_cmdline_user_args(); P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; await espera(0.5)
	var carros := get_tree().get_nodes_in_group("carros"); vale(carros.size() == 6, "%d carros na vila" % carros.size())
	var voltas := carros.filter(func(c): return not c.rota.is_empty()); var antes := voltas.map(func(c): return c.global_position)
	for c in carros:
		J.ir_para(c.global_position + c.global_basis.x * 6 + Vector3.UP, c.rotation.y + PI / 2); P.mundo.atualizar_blocos(99); J._giro = atan2(-c.global_basis.x.x, -c.global_basis.x.z) + PI; J._cima = -0.3
		await espera(0.6); await foto("carro_" + c.modelo + ("_volta" if not c.rota.is_empty() else ""))
	for i in voltas.size(): vale(voltas[i].global_position.distance_to(antes[i]) > 8.0, "%s andou %.0f m na volta" % [voltas[i].modelo, voltas[i].global_position.distance_to(antes[i])])
	# entra na picape do paredao
	var pk: Carro = carros.filter(func(c): return c.modelo == "Picape_Paredao")[0]
	J.ir_para(pk.porta() + pk.global_basis.x * 1.2, pk.rotation.y - PI / 2); J._giro = pk.rotation.y + PI / 2 + PI; await espera(0.6)
	vale(J.alvo == pk, "mira a picape (alvo: %s)" % J.alvo); await foto("paredao_tocando")
	vale(pk._paredao and pk._paredao.playing, "paredao toca com o radio desligado")
	await aperta("interagir"); await espera(0.5)
	vale(J.carro == pk, "entrou na picape"); vale(Radio.ligado, "radio do carro ligou"); vale(not pk._paredao.playing, "paredao parou com o radio ligado")
	var p0 := pk.global_position; Controles.joystick = Vector2(0, -1); await espera(3.0); await foto("dirigindo"); Controles.joystick = Vector2(0.6, -1); await espera(2.0); Controles.joystick = Vector2.ZERO; await espera(2.0)
	vale(pk.global_position.distance_to(p0) > 15.0, "picape andou %.0f m" % pk.global_position.distance_to(p0)); vale(Jogo.d.vida == 100, "ninguem fere no carro")
	await foto("parou")
	await aperta("interagir"); await espera(0.5); vale(J.carro == null and J.visual.visible, "saiu do carro"); vale(Radio.ligado and Radio._tocador.playing, "radio continua tocando fora do carro"); vale(J.global_position.distance_to(pk.global_position) < 4.5, "desceu do lado da picape"); await foto("desceu")
	# radio
	Radio.estacao = 0; Radio.ligar(); P.hud.abrir_radio(); await espera(0.3); await foto("radio_itaitu")
	for i in 3: Radio.trocar_estacao(1); P.hud.abrir_radio(); await espera(0.4)
	vale(Radio.atual().id == "comunitaria" and Radio._tocador.playing, "comunitaria tocando"); await foto("radio_comunitaria")
	Radio.pausar(true); await espera(0.2); vale(Radio.pausado(), "pausa"); Radio.pausar(false)
	Radio.volume = 0.3; vale(absf(Radio._tocador.volume_db - (linear_to_db(0.3) - 5.0)) < 0.1, "volume")
	Radio.trocar_estacao(1); P.hud.abrir_radio(); await espera(0.2); await foto("radio_livre_abrindo"); await espera(6.0); P.hud.abrir_radio(); print("livre: ", Radio.atual().faixas.size(), " musicas; ", Radio.aviso_livre); await foto("radio_livre")
	if not Radio.atual().faixas.is_empty(): vale(Radio._tocador.playing, "toca musica do aparelho: " + Radio.programa())
	P.hud.fechar(); Radio.ligar(false); vale(not Radio._tocador.playing, "desligou")
	# missoes da vendedora em fila
	vale(Jogo.oferta_de("vendedora").id == "radio_vila", "vendedora oferece a primeira"); Jogo.aceitar("radio_vila"); vale(Jogo.oferta_de("vendedora").is_empty(), "segunda espera a primeira")
	Radio.estacao = 3; Radio.ligar(); await espera(0.3); vale(Jogo.estado("radio_vila") == "concluida", "missao do radio concluida")
	vale(Jogo.oferta_de("vendedora").id == "carona", "depois vem a carona"); Jogo.aceitar("carona"); Radio.ligar(false)
	J.ir_para(pk.porta() + pk.global_basis.x * 1.2, pk.rotation.y - PI / 2); J._giro = pk.rotation.y + PI / 2 + PI; await espera(0.6); await aperta("interagir")
	Controles.joystick = Vector2(0, -1); await espera(5.0); Controles.joystick = Vector2(0.4, -1); await espera(4); Controles.joystick = Vector2(0, 1); await espera(3); Controles.joystick = Vector2.ZERO
	print("carona: ", Jogo.feito("carona"), " de 30"); vale(Jogo.feito("carona") > 0, "dirigir conta na missao")
	await aperta("interagir"); await espera(0.3)
	print("ERROS ", erros); get_tree().quit()
