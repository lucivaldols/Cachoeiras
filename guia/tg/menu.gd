extends Node3D
# menus: cada tela abre, tem fundo 3D e botoes; garagem escolhe carro; novo jogo comeca com o carro perto da praca
var P; var T; var erros := 0; var n := 0
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func espera(s): await get_tree().create_timer(s).timeout
func foto(nome):
	for i in 4: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://menu_%02d_%s.png" % [n, nome])
func aperta(nome):
	var b: Button = T.find_child(nome, true, false)
	vale(b != null and b.is_visible_in_tree() and not b.disabled, "botao %s visivel e ativo" % nome)
	if b: b.pressed.emit()
	await espera(0.9)
func _ready():
	Jogo.sem_salvar = true; Jogo.d.carro = ""
	P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	T = P.inicio; await espera(2.5)
	vale(T.pagina == "menu" and T.camera.current, "abre no menu principal com a camera do menu")
	vale(T._heroi.visible and T._amigo.visible, "heroi e amigo na cachoeira")
	await foto("principal")
	await aperta("Jogar"); vale(T.pagina == "inicio", "JOGAR abre iniciar aventura"); await espera(1.0); await foto("iniciar")
	T.ir("personagem"); await espera(1.2); T._animar("Correr"); await espera(0.5); await foto("personagem")
	T._escolher(2); await aperta("Escolher"); vale(Jogo.d.personagem == "Aventureira" and T.pagina == "inicio", "escolher personagem volta ao inicio com a Aventureira")
	T.ir("garagem"); await espera(1.2); await foto("garagem")
	T._trocar_carro(1); await espera(0.3); await aperta("UsarCarro"); vale(Jogo.d.carro == "Picape", "garagem: usar a picape")
	T.ir("config"); await espera(1.2); await foto("config")
	var s: HSlider = T.find_child("Volume_voz", true, false); vale(s != null, "configuracoes tem volume das vozes")
	T.ir("inicio"); await espera(1.0)
	await aperta("NovoJogo")
	await espera(1.5)
	vale(Jogo.jogando and P.inicio == null, "NOVO JOGO comeca a aventura")
	vale(Jogo.d.carro == "Picape" and Jogo.d.personagem == "Aventureira", "jogo novo guarda carro e personagem")
	var meu = P.find_child("MeuCarro", true, false)
	vale(meu != null and meu.modelo == "Picape", "a picape esta parada perto da praca")
	print("ERROS: ", erros); get_tree().quit()
