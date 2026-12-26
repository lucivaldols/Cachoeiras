extends Node3D
# 0.10: joystick flutuante e andar + olhar juntos, tamanho/opacidade/sensibilidade, menu novo, loja por categoria, compra, salvar/restaurar config, prêmio do álbum
var P; var J; var H; var n := 0; var erros := 0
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
func arrasta(dedo, p, rel):
	var e := InputEventScreenDrag.new(); e.index = dedo; e.position = p; e.relative = rel; Input.parse_input_event(e); await get_tree().process_frame
func botao(raiz: Node, texto: String) -> Button:
	for b in raiz.find_children("*", "Button", true, false):
		if b.text.begins_with(texto) and b.is_visible_in_tree(): return b
	return null
func _ready():
	Jogo.sem_salvar = true; Jogo.leve = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); J = P.jogador; H = P.hud; Controles.toque = true; await espera(1.0)
	var T: ControlesDeToque = H.toque; var tam: Vector2 = T.size
	vale(Jogo.cfg("flutuante") == true and is_equal_approx(Jogo.cfg("sens"), 1.0), "config padrão: joystick flutuante, sensibilidade 100%")
	# joystick flutuante: toque longe do canto ainda pega o joystick e o centro vai para o dedo
	var p0 := Vector2(tam.x * 0.3, tam.y * 0.5)
	await toca(0, p0, true); vale(T._dedo_joy == 0 and T._centro.distance_to(p0) < 2.0, "joystick nasceu embaixo do dedo em %s" % p0)
	await arrasta(0, p0 + Vector2(0, -70), Vector2(0, -70)); vale(Controles.joystick.y < -0.5, "arrastou: joystick para frente %.2f" % Controles.joystick.y)
	# segundo dedo olha ao mesmo tempo
	var g0: float = J._giro; var pos0: Vector3 = J.global_position
	await toca(1, Vector2(tam.x * 0.7, tam.y * 0.4), true)
	for i in 10: await arrasta(1, Vector2(tam.x * 0.7 + i * 12, tam.y * 0.4), Vector2(12, 0))
	await espera(1.0)
	vale(absf(J._giro - g0) > 0.05, "olhou com o segundo dedo enquanto anda (giro %.2f)" % (J._giro - g0))
	vale(J.global_position.distance_to(pos0) > 1.0, "andou %.1f m com o joystick" % J.global_position.distance_to(pos0))
	await toca(1, Vector2.ZERO, false); await toca(0, Vector2.ZERO, false)
	vale(Controles.joystick == Vector2.ZERO and T._centro == T._base, "soltou: joystick parado e de volta ao canto")
	# analógico: pouco empurrão anda devagar
	Controles.joystick = Vector2(0, -0.3); await espera(1.0); var v1 := Vector2(J.velocity.x, J.velocity.z).length()
	Controles.joystick = Vector2(0, -1.0); await espera(1.0); var v2 := Vector2(J.velocity.x, J.velocity.z).length(); Controles.joystick = Vector2.ZERO
	vale(v1 < v2 * 0.6 and v1 > 0.3, "analógico: devagar %.2f m/s, todo %.2f m/s" % [v1, v2])
	# sensibilidade
	J._giro = 0.0; J._olhar(Vector2(100, 0)); var a1: float = absf(J._giro)
	Jogo.ajustar("sens", 2.0); J._giro = 0.0; J._olhar(Vector2(100, 0)); var a2: float = absf(J._giro)
	vale(absf(a2 - 2.0 * a1) < 0.001, "sensibilidade 200%% gira o dobro (%.3f -> %.3f)" % [a1, a2])
	# tamanho e opacidade
	var r1: float = T.botoes.pular[1]; Jogo.ajustar("tam", 1.3); await get_tree().process_frame
	vale(absf(T.botoes.pular[1] - r1 * 1.3) < 0.1 and T.botoes.pular[0].x > 0 and T.botoes.pular[0].y < tam.y, "botão Pular 30%% maior e dentro da tela")
	Jogo.ajustar("opac", 0.3); await foto("botoes_grandes_transparentes")
	# menu principal
	H.abrir_pausa(); await espera(0.4); await foto("menu")
	for t in ["Continuar aventura", "Mapa", "Missões", "Mochila", "Loja", "Álbum de fotos", "Personalizar", "Configurações", "Salvar progresso"]:
		vale(botao(H.painel, t) != null, "menu tem %s" % t)
	botao(H.painel, "Configurações").pressed.emit(); await espera(0.4); await foto("configuracoes")
	vale(botao(H.painel, "Joystick") != null and H.painel.find_children("*", "HSlider", true, false).size() >= 6, "configurações: volumes, câmera, tamanho, opacidade e joystick")
	botao(H.painel, "Voltar ao menu").pressed.emit(); await espera(0.3)
	botao(H.painel, "Missões").pressed.emit(); await espera(0.4); await foto("missoes")
	vale(botao(H.painel, "Voltar ao menu") != null, "tela de missões abre")
	# loja: categoria, saldo e compra
	Jogo.d.moedas = 50; H.abrir_loja(); await espera(0.3)
	botao(H.painel, "Roupas").pressed.emit(); await espera(0.3); await foto("loja_roupas")
	var cartas = H.painel.find_children("*", "Button", true, false).filter(func(b): return b.icon != null)
	vale(cartas.size() == 2, "aba Roupas mostra bota e perneira (%d)" % cartas.size())
	vale(not Jogo.comprar("bota"), "sem saldo: bota (100) não compra com 50")
	Jogo.d.moedas = 150; vale(Jogo.comprar("bota") and Jogo.d.moedas == 50 and Jogo.tem("bota") == 1 and Jogo.d.usando.get("pes") == "bota", "comprou a bota: saldo 50, na mochila e calçada")
	botao(H.painel, "Alimentação").pressed.emit(); await espera(0.3)
	cartas = H.painel.find_children("*", "Button", true, false).filter(func(b): return b.icon != null)
	vale(cartas.size() >= 6, "aba Alimentação tem %d comidas e bebidas" % cartas.size())
	H.fechar()
	# salvar e restaurar a configuração
	var copia = JSON.parse_string(JSON.stringify(Jogo.d)); Jogo.d.config.tam = 1.0
	vale(Jogo.restaurar(copia) and is_equal_approx(Jogo.cfg("tam"), 1.3) and Jogo.tem("bota") == 1, "salvo volta com tamanho 130% e a bota")
	copia.config = {"tam": 9.0}; Jogo.restaurar(copia)
	vale(is_equal_approx(Jogo.cfg("tam"), 1.4) and Jogo.cfg("flutuante") == true, "config estragada fica dentro do limite e completa")
	# educação ambiental: prêmio a cada 5 espécies
	var es: Array = Jogo.animais.keys(); Jogo.d.album = es.slice(0, 4); var m0: int = Jogo.d.moedas
	Jogo.registrar(es[4]); vale(Jogo.d.moedas == m0 + 35, "5ª espécie: +10 da foto +25 de guardião")
	print("ERROS: ", erros); get_tree().quit()
