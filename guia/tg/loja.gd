extends Node3D
# Loja e mochila cabem na tela: abre em 4 tamanhos e confere se o painel inteiro e o "Voltar ao jogo" ficam dentro.
var P
var erros := 0
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; Jogo.leve = true
	P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await espera(1.0)
	Anuncios._ligado = true   # mostra o botão do vídeo como no celular
	P.hud.abrir_mapa(); await espera(0.6); await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("user://mapa_alfinete.png"); P.hud.fechar()
	for tam in [Vector2i(1280, 720), Vector2i(2400, 1080), Vector2i(960, 540), Vector2i(1600, 900)]:
		get_window().size = tam; await espera(0.5)
		for qual in ["loja", "mochila"]:
			if qual == "loja": P.hud.abrir_loja()
			else: P.hud.abrir_mochila()
			await espera(0.5)
			var tela := Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size)
			var b = null; var painel = null
			for n in P.hud.find_children("*", "Button", true, false):
				if n.is_visible_in_tree() and "Voltar" in n.text: b = n
				if qual == "loja" and n.is_visible_in_tree() and ("vídeo" in n.text or "Vídeos" in n.text) and not tela.grow(1).encloses(n.get_global_rect()): erros += 1; print("ERRO botão do vídeo fora da tela ", n.get_global_rect())
			for n in P.hud.find_children("*", "PanelContainer", true, false):
				if n.is_visible_in_tree() and (painel == null or n.size.y > painel.size.y): painel = n
			var ok: bool = b != null and painel != null and tela.grow(1).encloses(b.get_global_rect()) and tela.grow(1).encloses(painel.get_global_rect())
			print(("ok   " if ok else "ERRO ") + "%s %s: painel %s, Voltar %s" % [qual, tam, painel.get_global_rect() if painel else "?", b.get_global_rect() if b else "?"])
			if not ok: erros += 1
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("user://%s_%dx%d.png" % [qual, tam.x, tam.y])
			P.hud.fechar(); await espera(0.2)
	print("ERROS: ", erros)
	get_tree().quit()
