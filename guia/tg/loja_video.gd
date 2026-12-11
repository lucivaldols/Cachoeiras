extends Node3D
# loja com o botão do vídeo (como no celular): "Voltar ao jogo" precisa caber na tela e fechar a loja,
# também depois de ganhar as moedas do vídeo
var P; var erros := 0; var n := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func voltar() -> Button:
	for b: Button in P.hud.painel.find_children("*", "Button", true, false):
		if b.text == "Voltar ao jogo": return b
	return null
func confere(nome):
	for i in 3: await get_tree().process_frame
	var tela := get_viewport().get_visible_rect()
	var b := voltar()
	vale(b != null, nome + ": tem Voltar ao jogo")
	if b:
		var r := b.get_global_rect()
		vale(tela.encloses(r), nome + ": Voltar ao jogo dentro da tela (botao %s, tela %s)" % [r, tela.size])
	await foto(nome)
func _ready():
	Jogo.sem_salvar = true
	P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await get_tree().create_timer(1.0).timeout
	Anuncios._ligado = true   # no PC o AdMob não liga; assim o botão do vídeo aparece como no celular
	for alt in [720, 600]:     # 720 = tela do jogo; 600 = celular mais quadrado
		get_window().size = Vector2i(1280, alt); await get_tree().process_frame
		P.hud.abrir_loja(); await confere("loja_%d" % alt)
		# como se o vídeo tivesse terminado: moedas + loja reaberta
		Jogo.ganhar_moedas(Anuncios.MOEDAS); P.hud._abrir_itens(true, "umbu"); await confere("depois_video_%d" % alt)
		var b := voltar(); if b: b.pressed.emit()
		await get_tree().process_frame
		vale(P.hud.painel == null and not Jogo.painel_aberto, "Voltar ao jogo fecha a loja (%d)" % alt)
	print("ERROS ", erros); get_tree().quit()
