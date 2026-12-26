class_name Hud
extends CanvasLayer
## Tela durante o jogo: progresso, missão, mapa, avisos, conversa, álbum e pausa.

signal voltar_ao_inicio

## Barra de baixo: [comando, tipo na loja, figura quando acabou, tecla]
const RAPIDOS := [["fruta", "vida", "umbu", "1"], ["bebida", "mana", "agua", "2"], ["kit", "cura", "kit", "3"]]
const CASA := 78.0
const MEIO := 124.0 ## os avisos ficam no vão entre as barras e o mapa

var jogador: Jogador
var guia: GuiaMissao
var toque: ControlesDeToque
var painel: Control: ## tela aberta; os avisos esperam ela fechar
	set(v):
		painel = v
		_avisos.visible = v == null
		_avisos.process_mode = Node.PROCESS_MODE_INHERIT if v == null else Node.PROCESS_MODE_DISABLED
var _raiz: Control
var _rosto: TextureRect
var _nivel: Label
var _barra: ProgressBar
var _moedas: Label
var _titulo: Label
var _objetivo: Label
var _longe: Label
var _dica: PanelContainer
var _dica_texto: Label
var _avisos: VBoxContainer
var _mapa: MiniMapa
var _vida: ProgressBar
var _mana: ProgressBar
var _folego: ProgressBar
var _rapidos: Array[Dictionary] = []
var _menu: Button
var _opcoes: VBoxContainer
var _chefe: VBoxContainer
var _chefe_nome: Label
var _chefe_barra: ProgressBar
var _vermelho: ColorRect
var _relogio := 0.0
var _no_ar: Label          ## o que o rádio está tocando


func _ready() -> void:
	_raiz = Control.new()
	_raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	_raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_raiz.theme = Tema.criar()
	add_child(_raiz)
	_margem_segura()
	get_viewport().size_changed.connect(_margem_segura)
	_vermelho = ColorRect.new()
	_vermelho.color = Color(0.85, 0.08, 0.04, 0.0)
	_vermelho.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_vermelho.set_anchors_preset(Control.PRESET_FULL_RECT)
	_raiz.add_child(_vermelho)
	toque = ControlesDeToque.new()
	_raiz.add_child(toque)
	_montar_progresso()
	_montar_mapa()
	_montar_rapidos()
	_montar_chefe()
	_montar_dica()
	_avisos = Tema.coluna(8)
	_avisos.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_avisos.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_avisos.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_avisos.offset_top = 24
	_avisos.offset_left += MEIO
	_avisos.offset_right += MEIO
	_raiz.add_child(_avisos)
	Jogo.mudou.connect(_atualizar)
	Jogo.aviso.connect(avisar)
	Jogo.missao_concluida.connect(_festa)
	Jogo.lugar_visitado.connect(_lugar)
	Jogo.especie_registrada.connect(_cartao_especie)
	Jogo.desmaiou.connect(_desmaio)
	jogador.alvo_mudou.connect(_alvo)
	jogador.ferido.connect(_piscar)
	_atualizar()
	_alvo(null)


## No celular, afasta os botões do furo da câmera e dos cantos redondos.
func _margem_segura() -> void:
	if not OS.has_feature("mobile"):
		return
	var tela := Vector2(DisplayServer.window_get_size())
	var livre := Rect2(DisplayServer.get_display_safe_area())
	if tela.x <= 0.0 or livre.size.x <= 0.0:
		return
	var k := get_viewport().get_visible_rect().size.x / tela.x
	_raiz.offset_left = maxf(0.0, livre.position.x) * k
	_raiz.offset_right = -maxf(0.0, tela.x - livre.end.x) * k


# ---------- peças fixas
func _montar_progresso() -> void:
	var c := Tema.coluna(8)
	c.position = Vector2(20, 18)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_raiz.add_child(c)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Tema.caixa(Tema.FUNDO, 18, 10))
	p.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(p)
	var l := Tema.linha(12)
	p.add_child(l)
	_rosto = Tema.imagem("res://textures/album/rosto_%s.png" % Jogo.d.personagem, 62)
	l.add_child(_rosto)
	var v := Tema.coluna(4)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	l.add_child(v)
	_nivel = Tema.texto("", 18, Tema.CREME, true)
	v.add_child(_nivel)
	_barra = _barrinha(150, 7, Tema.SOL)
	v.add_child(_barra)
	_moedas = Tema.texto("", 17, Tema.SOL, true)
	v.add_child(_moedas)
	var g := Tema.coluna(5)
	g.alignment = BoxContainer.ALIGNMENT_CENTER
	l.add_child(g)
	_vida = _medidor(g, "Vida", Color("e5483a"))
	_mana = _medidor(g, "Mana", Color("3b9be8"))
	_folego = _medidor(g, "Fôlego", Color("5fbf5a"))
	var m := PanelContainer.new()
	m.custom_minimum_size = Vector2(300, 0)
	m.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	m.add_theme_stylebox_override("panel", Tema.caixa(Tema.FUNDO, 18, 12))
	c.add_child(m)
	var w := Tema.coluna(2)
	m.add_child(w)
	_titulo = Tema.texto("", 17, Tema.SOL, true)
	_objetivo = Tema.paragrafo("", 18)
	_longe = Tema.texto("", 16, Tema.APAGADO)
	for x: Label in [_titulo, _objetivo, _longe]:
		w.add_child(x)


func _barrinha(largura: float, alto: float, cor: Color) -> ProgressBar:
	var b := ProgressBar.new()
	b.custom_minimum_size = Vector2(largura, alto)
	b.show_percentage = false
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_theme_stylebox_override("background", Tema.caixa(Color("0b1f1e"), 5, 0))
	b.add_theme_stylebox_override("fill", Tema.caixa(cor, 5, 0))
	return b


## Barra com o nome dentro e o valor à direita.
func _medidor(pai: Control, nome: String, cor: Color) -> ProgressBar:
	var b := _barrinha(190, 22, cor)
	pai.add_child(b)
	for k in 2:
		var t := Tema.texto(nome if k == 0 else "", 14, Color.WHITE, true)
		t.add_theme_color_override("font_outline_color", Color("0b1f1e"))
		t.add_theme_constant_override("outline_size", 5)
		t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		t.offset_left = 8
		t.offset_right = -8
		t.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if k == 0 else HORIZONTAL_ALIGNMENT_RIGHT
		t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		b.add_child(t)
	return b


func _medir(b: ProgressBar, valor: float, cheio: float, texto: String) -> void:
	b.max_value = cheio
	b.value = valor
	(b.get_child(1) as Label).text = texto


func _montar_rapidos() -> void:
	for i in 3:
		var p := Panel.new()
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.add_theme_stylebox_override("panel", Tema.caixa(Tema.FUNDO, 14, 0))
		p.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
		p.offset_left = (i - 1) * CASA - 34
		p.offset_right = (i - 1) * CASA + 34
		p.offset_top = -86
		p.offset_bottom = -18
		_raiz.add_child(p)
		var f := Tema.imagem("res://textures/album/item_%s.png" % RAPIDOS[i][2], 56)
		f.position = Vector2(6, 6)
		f.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.add_child(f)
		var n := Tema.texto("", 19, Color.WHITE, true)
		n.add_theme_color_override("font_outline_color", Color("0b1f1e"))
		n.add_theme_constant_override("outline_size", 7)
		n.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		n.offset_right = -7
		n.offset_bottom = -2
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		n.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
		p.add_child(n)
		var t := Tema.texto(RAPIDOS[i][3], 14, Tema.SOL, true)
		t.add_theme_color_override("font_outline_color", Color("0b1f1e"))
		t.add_theme_constant_override("outline_size", 6)
		t.position = Vector2(8, 3)
		p.add_child(t)
		_rapidos.append({"figura": f, "n": n, "tecla": t, "painel": p})


func _montar_chefe() -> void:
	_chefe = Tema.coluna(2)
	_chefe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_chefe.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_chefe.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_chefe.offset_top = 14
	_chefe.offset_left += MEIO
	_chefe.offset_right += MEIO
	_chefe.visible = false
	_raiz.add_child(_chefe)
	_chefe_nome = Tema.texto("", 24, Color("ffb08a"), true)
	_chefe_nome.add_theme_color_override("font_outline_color", Color("0b1f1e"))
	_chefe_nome.add_theme_constant_override("outline_size", 8)
	_chefe_nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_chefe.add_child(_chefe_nome)
	_chefe_barra = _barrinha(380, 18, Color("e5483a"))
	_chefe.add_child(_chefe_barra)


func _ver_chefe() -> void:
	var perto: Mob = null
	for m: Mob in get_tree().get_nodes_in_group("chefes"):
		if m.acordado() and m.distancia() < 24.0:
			perto = m
	_chefe.visible = perto != null and painel == null
	_avisos.offset_top = 78 if _chefe.visible else 24
	if perto:
		_chefe_nome.text = perto.dados.nome
		_chefe_barra.max_value = perto.p.vida
		_chefe_barra.value = perto.coragem


func _piscar() -> void:
	_vermelho.color.a = 0.24
	var t := create_tween()
	t.tween_property(_vermelho, "color:a", 0.0, 0.45)


func _montar_mapa() -> void:
	var c := Tema.coluna(8)
	c.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	c.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	c.offset_right = -20
	c.offset_top = 18
	_raiz.add_child(c)
	_mapa = MiniMapa.new()
	_mapa.jogador = jogador
	_mapa.guia = guia
	_mapa.custom_minimum_size = Vector2(190, 190)
	_mapa.size_flags_horizontal = Control.SIZE_SHRINK_END
	_mapa.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	_mapa.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed:
			abrir_mapa())
	c.add_child(_mapa)
	# um botão só; ao tocar, abre a lista com Mochila, Álbum, Rádio e Pausa
	_menu = _botao_topo("Menu  +", func() -> void: _abrir_menu(not _opcoes.visible))
	c.add_child(_menu)
	_opcoes = Tema.coluna(6)
	_opcoes.visible = false
	c.add_child(_opcoes)
	var itens: Array = [["Mochila", abrir_mochila], ["Álbum", abrir_album], ["Rádio", abrir_radio], ["Pausa e ajustes", abrir_pausa]]
	if Territorio.dados():   # só aparece se os dados reais vieram no pacote
		itens.insert(2, ["Painel ambiental", abrir_painel_ambiental])
	for b: Array in itens:
		var acao: Callable = b[1]
		_opcoes.add_child(_botao_topo(b[0], func() -> void:
			_abrir_menu(false)
			acao.call()))
	_no_ar = Tema.texto("", 14, Tema.CREME, true)
	_no_ar.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_no_ar.custom_minimum_size.x = 190
	_no_ar.autowrap_mode = TextServer.AUTOWRAP_OFF
	_no_ar.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_no_ar.add_theme_constant_override("outline_size", 6)
	_no_ar.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	c.add_child(_no_ar)
	Radio.mudou.connect(_ver_radio)
	_ver_radio()


func _botao_topo(texto: String, acao: Callable) -> Button:
	var x := Tema.botao(texto, acao)
	x.custom_minimum_size = Vector2(190, 46)
	x.focus_mode = Control.FOCUS_NONE
	x.add_theme_font_size_override("font_size", 16)
	for s: String in ["normal", "hover", "pressed"]:
		x.add_theme_stylebox_override(s, Tema.caixa({"normal": Tema.CREME, "hover": Color("ffe6a3"), "pressed": Tema.SOL}[s], 13, 5))
	return x


func _abrir_menu(sim: bool) -> void:
	_opcoes.visible = sim
	_menu.text = "Menu  -" if sim else "Menu  +"
	_ver_radio()


func _montar_dica() -> void:
	_dica = PanelContainer.new()
	_dica.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dica.add_theme_stylebox_override("panel", Tema.caixa(Tema.FUNDO, 22, 12, Tema.SOL))
	_dica.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_dica.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_dica.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_dica.offset_bottom = -100
	_raiz.add_child(_dica)
	_dica_texto = Tema.texto("", 21, Tema.CREME, true)
	_dica.add_child(_dica_texto)


func _alvo(a: Node3D) -> void:
	_dica.visible = a != null and painel == null
	toque.tem_alvo = a != null
	toque.queue_redraw()
	if a:
		_dica_texto.text = a.acao() if Controles.toque else "E   " + str(a.acao())


func _atualizar() -> void:
	_rosto.texture = load("res://textures/album/rosto_%s.png" % Jogo.d.personagem)
	_nivel.text = "Nível %d" % Jogo.nivel()
	_barra.max_value = Jogo.XP_POR_NIVEL
	_barra.value = Jogo.d.xp % Jogo.XP_POR_NIVEL
	_moedas.text = "%d moedas" % Jogo.d.moedas
	_medir(_vida, Jogo.d.vida, Jogo.VIDA_MAX, str(Jogo.d.vida))
	_medir(_mana, Jogo.d.mana, Jogo.mana_max(), str(Jogo.d.mana))
	for i in 3:
		var total := 0
		for id: String in Jogo.loja:
			if Jogo.loja[id].tipo == RAPIDOS[i][1]:
				total += Jogo.tem(id)
		var usa := Jogo.melhor(RAPIDOS[i][1])
		_rapidos[i].n.text = str(total)
		_rapidos[i].figura.texture = load("res://textures/album/item_%s.png" % (usa if usa else RAPIDOS[i][2]))
		_rapidos[i].figura.modulate = Color.WHITE if total else Color(1, 1, 1, 0.3)


func _process(dt: float) -> void:
	toque.visible = Controles.toque and Jogo.jogando and painel == null and not _opcoes.visible
	toque.dirigindo = jogador.carro != null
	for r: Dictionary in _rapidos:
		r.painel.visible = jogador.carro == null
	_relogio -= dt
	if _relogio > 0.0:
		return
	_relogio = 0.25
	_medir(_folego, jogador.folego, Jogador.FOLEGO, "descanse %d s" % ceili(jogador.cansado) if jogador.cansado > 0.0 else "%d m" % int(jogador.folego))
	_folego.modulate = Color("ffb27a") if jogador.cansado > 0.0 else Color.WHITE
	toque.cansado = jogador.cansado
	for r: Dictionary in _rapidos:
		r.tecla.visible = not Controles.toque
	_ver_chefe()
	_ver_radio()
	_titulo.text = guia.titulo
	_objetivo.text = guia.objetivo
	_longe.visible = guia.tem_alvo
	var d := guia.distancia()
	_longe.text = "a %d metros" % d if d > 5 else "bem perto de você"


func _unhandled_input(e: InputEvent) -> void:
	if not Jogo.jogando:
		return
	if e.is_action_pressed("pausa"):
		if painel:
			fechar()
		else:
			abrir_pausa()
	elif e.is_action_pressed("radio"):
		if painel:
			fechar()
		else:
			abrir_radio()
	elif e.is_action_pressed("album") or e.is_action_pressed("mapa") or e.is_action_pressed("mochila"):
		if painel:
			fechar()
		elif e.is_action_pressed("album"):
			abrir_album()
		elif e.is_action_pressed("mochila"):
			abrir_mochila()
		else:
			abrir_mapa()
	elif e is InputEventMouseButton and e.pressed and painel == null and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Controles.prender_mouse(true)
	else:
		return
	get_viewport().set_input_as_handled()


# ---------- painéis
func _abrir(conteudo: Control, largura: float, embaixo := false) -> void:
	fechar(false)
	var fundo := ColorRect.new()
	fundo.color = Color(0, 0.05, 0.05, 0.0 if embaixo else 0.45)
	fundo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_raiz.add_child(fundo)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Tema.caixa(Color("14312ff8"), 22, 22))
	p.custom_minimum_size.x = largura
	p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	p.add_child(conteudo)
	var v := Tema.coluna(0)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.offset_bottom = -26 if embaixo else 0
	v.alignment = BoxContainer.ALIGNMENT_END if embaixo else BoxContainer.ALIGNMENT_CENTER
	v.add_child(p)
	fundo.add_child(v)
	painel = fundo
	Jogo.painel_aberto = true
	_dica.visible = false
	toque.soltar_tudo()
	Controles.prender_mouse(false)


func fechar(prender := true) -> void:
	if painel:
		Som.calar()
		painel.queue_free()
		painel = null
	Jogo.painel_aberto = false
	if prender and Jogo.jogando:
		Controles.prender_mouse(true)


func _focar(b: Button) -> void:
	if not Controles.toque:
		b.grab_focus.call_deferred()


func conversar(npc: Npc) -> void:
	var oferta := Jogo.oferta_de(npc.id)
	var ativa := Jogo.ativa_de(npc.id)
	var fala: String = ativa.andamento if ativa else oferta.oferta if oferta else npc.dados.oi
	_falar(npc, fala, oferta)


func _falar(npc: Npc, fala: String, oferta: Dictionary) -> void:
	var l := Tema.linha(20)
	var rosto := Tema.imagem("res://textures/album/rosto_%s.png" % npc.modelo, 130)
	rosto.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	l.add_child(rosto)
	var v := Tema.coluna(12)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(v)
	v.add_child(Tema.texto(npc.dados.nome, 24, Tema.SOL, true))
	v.add_child(Tema.paragrafo(fala, 21))
	var opcoes := HFlowContainer.new()
	opcoes.add_theme_constant_override("h_separation", 10)
	opcoes.add_theme_constant_override("v_separation", 10)
	v.add_child(opcoes)
	var primeiro: Button
	if npc.dados.get("loja", false):
		var ver := Tema.botao("Ver a loja", abrir_loja, not oferta)
		opcoes.add_child(ver)
		primeiro = ver
	if oferta:
		primeiro = Tema.botao("Aceitar a missão", func() -> void:
			fechar()
			npc.boneco.gesto("Joinha")
			Som.tocar("missao", -6.0)
			Jogo.aceitar(oferta.id), true)
		opcoes.add_child(primeiro)
	for c: Array in npc.dados.conversas:
		if c[1] != fala:
			opcoes.add_child(Tema.botao(c[0], func() -> void: _falar(npc, c[1], oferta)))
	var tchau := Tema.botao("Agora não" if oferta else "Até logo", fechar)
	opcoes.add_child(tchau)
	_abrir(l, 860, true)
	Som.falar(npc.id, fala)   # 26/12: depois do _abrir; antes, o fechar() da janela anterior calava a resposta das perguntas
	_focar(primeiro if primeiro else tchau)


## Categorias da loja: alimentação (comer e beber), equipamentos (mão, cinto, kit) e roupas (pés e pernas).
const CATEGORIAS := {"Alimentação": ["vida", "mana"], "Equipamentos": ["cura", "mao", "cinto"], "Roupas": ["pes", "pernas"]}
var _categoria := ""


static func categoria_de(i: Dictionary) -> String:
	var chave: String = i.get("lugar", i.tipo) if i.tipo == "equipa" else i.tipo
	for c: String in CATEGORIAS:
		if chave in CATEGORIAS[c]:
			return c
	return "Equipamentos"


func abrir_loja() -> void:
	_categoria = ""
	_abrir_itens(true, "umbu")


func abrir_mochila() -> void:
	_categoria = ""
	_abrir_itens(false, "")


## Loja e mochila são a mesma tela: figuras em cima, explicação e botão embaixo.
func _abrir_itens(na_loja: bool, escolhido: String) -> void:
	var ids := Jogo.loja.keys().filter(func(id: String) -> bool: return (na_loja or Jogo.tem(id) > 0) and (_categoria == "" or categoria_de(Jogo.loja[id]) == _categoria))
	if not escolhido in ids:
		escolhido = ids[0] if ids else ""
	var v := Tema.coluna(12)
	v.add_child(_cabecalho("Loja" if na_loja else "Mochila", "%d moedas" % Jogo.d.moedas))
	var abas := Tema.linha(8)
	for c: String in [""] + CATEGORIAS.keys():
		var aba := Tema.botao(c if c else "Tudo", func() -> void:
			_categoria = c
			Som.tocar("clique", -12.0)
			_abrir_itens(na_loja, ""), c == _categoria)
		aba.custom_minimum_size = Vector2(150, 48)
		abas.add_child(aba)
	v.add_child(abas)
	v.add_child(Tema.texto("Ataque %d   •   Defesa %d%%   •   Vida %d de %d   •   Mana %d de %d" % [Jogo.ataque(), Jogo.defesa(), Jogo.d.vida, Jogo.VIDA_MAX, Jogo.d.mana, Jogo.mana_max()], 17, Tema.APAGADO))
	# 23/12: a grade rola dentro de uma caixa do tamanho que sobra da tela (antes a loja passava da tela no celular)
	var tela := get_viewport().get_visible_rect().size
	var g := GridContainer.new()
	g.columns = clampi(int((min(tela.x - 80.0, 800.0) - 44.0) / 150.0), 2, 5)
	g.add_theme_constant_override("h_separation", 10)
	g.add_theme_constant_override("v_separation", 10)
	var rolo := ScrollContainer.new()
	rolo.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var linhas := ceili(float(max(ids.size(), 1)) / g.columns)
	rolo.custom_minimum_size = Vector2(g.columns * 151.0, clampf(tela.y - 400.0, 150.0, linhas * 148.0))
	rolo.add_child(g)
	v.add_child(rolo)
	for id: String in ids:
		g.add_child(_cartao(id, na_loja, id == escolhido))
	var l := Tema.linha(14)
	v.add_child(l)
	var texto := Tema.paragrafo("A mochila está vazia. Passe na loja.", 19)
	texto.custom_minimum_size.y = 80
	l.add_child(texto)
	var fim := Tema.botao("Voltar ao jogo", fechar)
	if escolhido:
		var i: Dictionary = Jogo.loja[escolhido]
		texto.text = "%s: %s" % [i.nome, i.texto]
		var b: Button
		if na_loja:
			var falta := Jogo.falta_para(escolhido)
			b = Tema.botao(falta if falta else "Comprar por %d" % int(i.preco), func() -> void:
				if Jogo.comprar(escolhido):
					Som.tocar("comprar", -12.0)
				_abrir_itens(true, escolhido), true)
			b.disabled = falta != ""
		elif i.tipo == "equipa":
			b = Tema.botao("Tirar" if Jogo.d.usando.get(i.lugar, "") == escolhido else "Equipar", func() -> void:
				Jogo.equipar(escolhido)
				Som.tocar("equipar", -8.0)
				_abrir_itens(false, escolhido), true)
		else:
			var cheio: bool = Jogo.d.mana >= Jogo.mana_max() if i.tipo == "mana" else Jogo.d.vida >= Jogo.VIDA_MAX
			b = Tema.botao(("Mana cheia" if i.tipo == "mana" else "Vida cheia") if cheio else "Usar", func() -> void:
				if Jogo.usar(escolhido):
					Som.tocar({"vida": "comer", "mana": "beber", "cura": "equipar"}[i.tipo], -8.0)
				_abrir_itens(false, escolhido), true)
			b.disabled = cheio
		b.custom_minimum_size.x = 210
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		l.add_child(b)
	if na_loja and Anuncios.ligado():   # vídeo e "Voltar" na mesma linha: um embaixo do outro a loja passa da tela
		var baixo := Tema.linha(12)
		var video := _botao_video(escolhido)
		video.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		fim.custom_minimum_size.x = 230
		baixo.add_child(video)
		baixo.add_child(fim)
		v.add_child(baixo)
	else:
		v.add_child(fim)
	_abrir(v, min(800.0, get_viewport().get_visible_rect().size.x - 40.0))
	_focar(fim)


## Vídeo opcional na loja: a pessoa escolhe assistir e ganha moedas.
func _botao_video(escolhido: String) -> Button:
	var motivo := Anuncios.motivo()
	var b := Tema.botao(motivo if motivo else "▶ Ver um vídeo e ganhar %d moedas" % Anuncios.MOEDAS, func() -> void:
		Anuncios.mostrar(func() -> void:
			Jogo.ganhar_moedas(Anuncios.MOEDAS)
			Jogo.aviso.emit("+%d moedas pelo vídeo" % Anuncios.MOEDAS)
			_abrir_itens.call_deferred(true, escolhido)))
	b.disabled = motivo != ""
	return b


func _cartao(id: String, na_loja: bool, escolhido: bool) -> Button:
	var i: Dictionary = Jogo.loja[id]
	var usando: bool = i.tipo == "equipa" and Jogo.d.usando.get(i.lugar, "") == id
	var b := Button.new()
	b.custom_minimum_size = Vector2(142, 138)
	b.icon = load("res://textures/album/item_%s.png" % id)
	b.expand_icon = true
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
	b.text = "%s\n%s" % [i.nome, "%d moedas" % int(i.preco) if na_loja else "equipado" if usando else "guardado" if i.tipo == "equipa" else "tem %d" % Jogo.tem(id)]
	b.add_theme_font_size_override("font_size", 15)
	var borda := Tema.SOL if escolhido else Color.TRANSPARENT
	b.add_theme_stylebox_override("normal", Tema.caixa(Color("ffe6a3") if escolhido else Tema.CREME, 12, 7, borda))
	b.add_theme_stylebox_override("hover", Tema.caixa(Color("ffe6a3"), 12, 7, borda))
	b.add_theme_stylebox_override("pressed", Tema.caixa(Tema.SOL, 12, 7))
	b.pressed.connect(func() -> void:
		Som.tocar("clique", -12.0)
		_abrir_itens(na_loja, id))
	return b


func _desmaio() -> void:
	Som.tocar("desmaio", -6.0)
	for a in _avisos.get_children():
		_tirar(a)
	voltar_para_praca()
	jogador.cansado = 0.0
	jogador.folego = Jogador.FOLEGO
	var v := Tema.coluna(14)
	v.add_child(Tema.texto("Você desmaiou", 30, Tema.SOL, true))
	v.add_child(Tema.paragrafo("O resgate trouxe você de volta para a praça. Sua vida está cheia, e você não perdeu nada.\n\nDica: passe na loja, leve frutas e equipe bota e perneira.", 20))
	var b := Tema.botao("Continuar", fechar, true)
	v.add_child(b)
	_abrir.call_deferred(v, 620)
	_focar(b)


func abrir_album() -> void:
	var v := Tema.coluna(12)
	v.add_child(_cabecalho("Álbum da serra", "%d de %d espécies" % [Jogo.d.album.size(), Jogo.animais.size()]))
	var g := GridContainer.new()
	g.columns = 8
	g.add_theme_constant_override("h_separation", 8)
	g.add_theme_constant_override("v_separation", 8)
	v.add_child(g)
	var fato := Tema.paragrafo("Toque numa espécie registrada para ler sobre ela.", 19)
	fato.custom_minimum_size.y = 84
	for id: String in Jogo.animais:
		var a: Dictionary = Jogo.animais[id]
		var tem: bool = id in Jogo.d.album
		var b := Button.new()
		b.custom_minimum_size = Vector2(112, 132)
		b.disabled = not tem
		if tem:
			b.icon = load("res://textures/album/%s.png" % id)
		b.expand_icon = true
		b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		b.text = str(a.nome) if tem else "?"
		b.clip_text = true
		b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		b.add_theme_font_size_override("font_size", 13 if tem else 44)
		for s: String in ["normal", "hover", "pressed", "disabled"]:
			b.add_theme_stylebox_override(s, Tema.caixa({"normal": Tema.CREME, "hover": Color("ffe6a3"), "pressed": Tema.SOL, "disabled": Color("fff6df55")}[s], 12, 6))
		b.pressed.connect(func() -> void: fato.text = "%s (%s): %s" % [a.nome, a.grupo, a.fato])
		g.add_child(b)
	v.add_child(fato)
	var fim := Tema.botao("Voltar ao jogo", fechar, true)
	v.add_child(fim)
	_abrir(v, 1010)
	_focar(fim)


# ---------- rádio
func _ver_radio() -> void:
	if not is_instance_valid(_no_ar):
		return
	_no_ar.visible = Radio.ligado and not _opcoes.visible
	var e := Radio.atual()
	_no_ar.text = "%s %s • %s" % ["||" if Radio.pausado() else "♪", e.nome, Radio.programa()]
	_no_ar.add_theme_color_override("font_color", e.cor)


func abrir_radio() -> void:
	var v := Tema.coluna(14)
	var e := Radio.atual()
	v.add_child(_cabecalho("Rádio" + (" do carro" if jogador.carro else ""), "ligado" if Radio.ligado else "desligado"))
	var caixa := PanelContainer.new()
	caixa.add_theme_stylebox_override("panel", Tema.caixa(Color("0b1f1d"), 16, 18, e.cor))
	var dentro := Tema.coluna(4)
	var nome := Tema.texto(e.nome, 34, e.cor, true)
	nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	dentro.add_child(nome)
	var lema := Tema.texto(e.lema, 18, Tema.APAGADO)
	lema.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	dentro.add_child(lema)
	var agora := Tema.paragrafo(("Tocando: " if Radio.ligado else "") + Radio.programa(), 20)
	agora.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	dentro.add_child(agora)
	var pontos := Tema.texto(" ".join(Radio.estacoes.map(func(x: Dictionary) -> String: return "●" if x == e else "○")), 18, e.cor)
	pontos.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	dentro.add_child(pontos)
	caixa.add_child(dentro)
	v.add_child(caixa)
	var l := Tema.linha(10)
	var ligar_texto := "Ligar" if not Radio.ligado else ("Continuar" if Radio.pausado() else "Pausar")
	var principal := Tema.botao(ligar_texto, func() -> void:
		if not Radio.ligado:
			Radio.ligar()
		else:
			Radio.pausar(not Radio.pausado())
		abrir_radio(), true)
	for b: Array in [["< Estação", func() -> void: Radio.trocar_estacao(-1); abrir_radio()],
			["< Faixa", func() -> void: Radio.anterior(); abrir_radio()], [null], 
			["Faixa >", func() -> void: Radio.proxima(); abrir_radio()],
			["Estação >", func() -> void: Radio.trocar_estacao(1); abrir_radio()]]:
		var x: Button = principal if b[0] == null else Tema.botao(b[0], b[1])
		x.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.add_child(x)
	v.add_child(l)
	var vl := Tema.linha(12)
	vl.add_child(Tema.texto("Volume", 20))
	var vol := HSlider.new()
	vol.min_value = 0.0
	vol.max_value = 1.0
	vol.step = 0.05
	vol.value = Radio.volume
	vol.custom_minimum_size = Vector2(360, 40)
	vol.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vol.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	vol.value_changed.connect(func(x: float) -> void:
		Radio.volume = x
		Jogo.d.radio_volume = x)
	vl.add_child(vol)
	v.add_child(vl)
	if e.id == "livre":
		v.add_child(Tema.paragrafo("Toca as músicas mp3, ogg ou wav que estão nas pastas Música e Download do aparelho. %d encontradas." % e.faixas.size(), 17, Tema.APAGADO))
		v.add_child(Tema.botao("Procurar músicas de novo", func() -> void:
			Radio.procurar_musicas()
			abrir_radio()))
	var fim := Tema.linha(10)
	if Radio.ligado:
		var d := Tema.botao("Desligar", func() -> void:
			Radio.ligar(false)
			abrir_radio())
		d.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		fim.add_child(d)
	var volta := Tema.botao("Voltar ao jogo", fechar, true)
	volta.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fim.add_child(volta)
	v.add_child(fim)
	_abrir(v, 860)
	_focar(principal)


func _cabecalho(a: String, b: String) -> Control:
	var l := Tema.linha()
	var t := Tema.texto(a, 30, Tema.SOL, true)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(t)
	l.add_child(Tema.texto(b, 20, Tema.CREME, true))
	return l


func abrir_mapa() -> void:
	var v := Tema.coluna(12)
	v.add_child(_cabecalho("Itaitu", guia.objetivo))
	var m := MiniMapa.new()
	m.jogador = jogador
	m.guia = guia
	m.inteiro = true
	m.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var b := Tema.botao("Voltar ao jogo", fechar, true)
	if Jogo.mapa.get("mundo_glb", false):
		# mapa real é comprido (norte-sul): fica à esquerda, na altura da tela; título e botões à direita, sempre visíveis
		var alto := clampf(get_viewport().get_visible_rect().size.y - 150.0, 300.0, 760.0)
		m.custom_minimum_size = Vector2(alto * 0.5, alto)
		var fila := Tema.linha(18)
		fila.add_child(m)
		v.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		v.custom_minimum_size.x = 300
		fila.add_child(v)
		v.add_child(b)
		if Territorio.dados():
			v.add_child(Tema.botao("Painel ambiental", abrir_painel_ambiental))
		_abrir(fila, alto * 0.5 + 340)
		return
	m.custom_minimum_size = Vector2(590, 510)
	v.add_child(m)
	if Territorio.dados():
		var l := Tema.linha(10)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var p := Tema.botao("Painel ambiental", abrir_painel_ambiental)
		p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.add_child(p)
		l.add_child(b)
		v.add_child(l)
	else:
		v.add_child(b)
	_abrir(v, 640)
	_focar(b)


## Painel Ambiental de Itaitu: dados reais do MapBiomas (cobertura e fogo, 1985 a hoje) e curvas de nível.
func abrir_painel_ambiental(ano := 0) -> void:
	var t := Territorio.dados()
	if t == null:
		return
	var v := Tema.coluna(10)
	v.add_child(_cabecalho("Painel Ambiental de Itaitu", "%d a %d" % [t.anos[0], t.anos[-1]]))
	var painel_amb := PainelAmbiental.new(t, jogador, ano)
	painel_amb.name = "PainelAmbiental"
	painel_amb.acao.connect(Jogo.painel)
	Jogo.painel("ano:%d" % painel_amb.ano)   # o ano em que o painel abriu também conta
	v.add_child(painel_amb)
	var baixo := Tema.linha(12)
	var nota := Tema.paragrafo("%s\nFontes: %s. %s." % [t.info.aviso, t.info.credito_mapbiomas, t.info.credito_dem], 11, Tema.APAGADO)
	baixo.add_child(nota)
	var b := Tema.botao("Voltar ao jogo", fechar, true)
	b.custom_minimum_size.x = 220
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	baixo.add_child(b)
	v.add_child(baixo)
	_abrir(v, 1150)
	_focar(b)


## Menu principal do jogo (pausa): atalhos para tudo, em botões grandes para o dedo.
func abrir_pausa() -> void:
	var v := Tema.coluna(12)
	v.add_child(_cabecalho("Menu", "Nível %d   •   %d moedas" % [Jogo.nivel(), Jogo.d.moedas]))
	var b := Tema.botao("Continuar aventura", fechar, true)
	v.add_child(b)
	var g := GridContainer.new()
	g.columns = 3
	g.add_theme_constant_override("h_separation", 10)
	g.add_theme_constant_override("v_separation", 10)
	for par: Array in [["Mapa", abrir_mapa], ["Missões", abrir_missoes], ["Mochila", abrir_mochila], ["Loja", abrir_loja],
			["Álbum de fotos", abrir_album], ["Personalizar", abrir_mochila], ["Configurações", abrir_config], ["Salvar progresso", func() -> void:
				Jogo.salvar()
				avisar("Progresso salvo no celular")
				fechar()], ["Voltar para a praça", func() -> void:
				fechar()
				voltar_para_praca()]]:
		var x := Tema.botao(par[0], par[1])
		x.custom_minimum_size = Vector2(200, 62)
		x.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		g.add_child(x)
	v.add_child(g)
	v.add_child(Tema.botao("Salvar e ir para o início", func() -> void:
		fechar(false)
		voltar_ao_inicio.emit()))
	if not OS.has_feature("mobile"):
		v.add_child(Tema.paragrafo("Andar: W A S D ou setas   •   Correr: Shift   •   Pular: Espaço\nUsar: E   •   Câmera: V   •   Mochila: B   •   Álbum: Tab   •   Mapa: M   •   Rádio: N\nAtacar: clique ou F   •   Grito: Q   •   Escudo: R   •   Fruta, água e kit: 1, 2, 3", 16, Tema.APAGADO))
	_abrir(v, 700)
	_focar(b)


## Barra deslizante com rótulo e valor; devolve a linha pronta.
func _deslizar(rotulo: String, de: float, ate: float, passo: float, valor: float, formato: Callable, mudou: Callable) -> HBoxContainer:
	var l := Tema.linha(14)
	var t := Tema.texto(rotulo, 20)
	t.custom_minimum_size.x = 190
	l.add_child(t)
	var s := HSlider.new()
	s.min_value = de
	s.max_value = ate
	s.step = passo
	s.value = valor
	s.custom_minimum_size = Vector2(300, 40)
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var n := Tema.texto(formato.call(valor), 18, Tema.APAGADO)
	n.custom_minimum_size.x = 70
	s.value_changed.connect(func(x: float) -> void:
		mudou.call(x)
		n.text = formato.call(x))
	l.add_child(s)
	l.add_child(n)
	return l


## Configurações: som, volumes, câmera e controles de toque (tamanho, opacidade, joystick flutuante). Fica salvo no progresso.
func abrir_config() -> void:
	var v := Tema.coluna(10)
	v.add_child(_cabecalho("Configurações", "fica salvo no celular"))
	var pct := func(x: float) -> String: return "%d%%" % roundi(x * 100)
	v.add_child(Tema.botao("Som: " + ("ligado" if Jogo.d.som else "desligado"), func() -> void:
		Jogo.d.som = not Jogo.d.som
		Som.ligar(Jogo.d.som)
		abrir_config()))
	for c: String in Som.CANAIS:     # música (rádio e paredão), efeitos e ambiente
		v.add_child(_deslizar(Som.CANAIS[c], 0.0, 1.0, 0.05, float(Jogo.d.volumes.get(c, 1.0)), pct, func(x: float) -> void:
			Jogo.d.volumes[c] = x
			Som.volume(c, x)
			if c == "efeitos":
				Som.tocar("clique", -8.0)))
	v.add_child(_deslizar("Câmera (sensib.)", 0.3, 2.5, 0.1, float(Jogo.cfg("sens")), pct, func(x: float) -> void: Jogo.ajustar("sens", x)))
	v.add_child(_deslizar("Tamanho dos botões", 0.7, 1.4, 0.05, float(Jogo.cfg("tam")), pct, func(x: float) -> void: Jogo.ajustar("tam", x)))
	v.add_child(_deslizar("Opacidade", 0.2, 1.0, 0.05, float(Jogo.cfg("opac")), pct, func(x: float) -> void: Jogo.ajustar("opac", x)))
	v.add_child(Tema.botao("Joystick: " + ("aparece onde o dedo toca" if Jogo.cfg("flutuante") else "fixo no canto"), func() -> void:
		Jogo.ajustar("flutuante", not Jogo.cfg("flutuante"))
		abrir_config()))
	if not OS.has_feature("mobile"):
		v.add_child(Tema.botao("Botões na tela: " + ("sim" if Controles.toque else "não"), func() -> void:
			Controles.toque = not Controles.toque
			abrir_config()))
	v.add_child(Tema.botao("Padrão dos controles", func() -> void:
		for k: String in Jogo.CONFIG:
			Jogo.ajustar(k, Jogo.CONFIG[k])
		abrir_config()))
	var volta := Tema.botao("Voltar ao menu", func() -> void:
		Jogo.salvar()
		abrir_pausa(), true)
	v.add_child(volta)
	_abrir(v, 760)
	_focar(volta)


## Missões em andamento, com o objetivo e quanto falta; embaixo, quantas já foram cumpridas.
func abrir_missoes() -> void:
	var v := Tema.coluna(10)
	var feitas := Jogo.missoes.filter(func(m: Dictionary) -> bool: return Jogo.estado(m.id) == "concluida").size()
	v.add_child(_cabecalho("Missões", "%d de %d cumpridas" % [feitas, Jogo.missoes.size()]))
	var lista := Jogo.ativas()
	if lista.is_empty():
		v.add_child(Tema.paragrafo("Nenhuma missão em andamento. Converse com os moradores da vila (o ! em cima da cabeça) para receber uma.", 19))
	var rolar := ScrollContainer.new()
	rolar.custom_minimum_size = Vector2(0, mini(lista.size(), 4) * 92)
	rolar.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var c := Tema.coluna(8)
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rolar.add_child(c)
	for m: Dictionary in lista:
		c.add_child(Tema.texto("%s   (%d de %d)   +%d moedas" % [m.titulo, Jogo.feito(m.id), int(m.get("total", 1)), int(m.get("moedas", 0))], 20, Tema.SOL, true))
		c.add_child(Tema.paragrafo(str(m.get("objetivo", "")), 17, Tema.APAGADO))
	if lista:
		v.add_child(rolar)
	var volta := Tema.botao("Voltar ao menu", abrir_pausa, true)
	v.add_child(volta)
	_abrir(v, 760)
	_focar(volta)


func voltar_para_praca() -> void:
	var p: Array = Jogo.mapa.inicio
	jogador.ir_para(Vector3(p[0], p[1] + 0.3, p[2]), 0.3)


# ---------- avisos
func avisar(texto: String) -> void:
	for a in _avisos.get_children():
		if a.get_meta("texto") == texto:
			return
	_mostrar(Tema.texto(texto, 20, Tema.CREME, true), 3.5, texto)


func _tirar(a: Node) -> void:
	_avisos.remove_child(a)
	a.queue_free()


## No máximo dois: uma ficha e um texto. O novo toma o lugar do antigo do mesmo tipo.
func _mostrar(conteudo: Control, segundos: float, texto := "") -> void:
	for a in _avisos.get_children():
		if (a.get_meta("texto") == "") == (texto == ""):
			_tirar(a)
	var p := PanelContainer.new()
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	p.add_child(conteudo)
	p.set_meta("texto", texto)
	_avisos.add_child(p)
	p.modulate.a = 0.0
	var t := p.create_tween()
	t.tween_property(p, "modulate:a", 1.0, 0.2)
	t.tween_interval(segundos)
	t.tween_property(p, "modulate:a", 0.0, 0.4)
	t.tween_callback(p.queue_free)


func _ficha(imagem: String, alto: String, meio: String, baixo: String, segundos := 8.0) -> void:
	var l := Tema.linha(16)
	l.add_child(Tema.imagem("res://textures/album/%s.png" % imagem, 96))
	var v := Tema.coluna(4)
	v.custom_minimum_size.x = 400
	v.add_child(Tema.texto(alto, 22, Tema.SOL, true))
	v.add_child(Tema.paragrafo(meio, 18))
	if baixo:
		v.add_child(Tema.texto(baixo, 17, Tema.APAGADO))
	l.add_child(v)
	_mostrar(l, segundos)


var _ultimo_lugar := -100.0


func _lugar(titulo: String, fato: String) -> void:
	Som.tocar("acerto", -8.0)
	if fato == "":       # ponto sem curiosidade: nada de ficha muda; o fim da missão (com voz) entra na hora
		return
	_ultimo_lugar = Time.get_ticks_msec() / 1000.0
	_ficha("Medalha", titulo, fato, "", maxf(8.0, Som.falar("eu_" + Jogo.d.personagem, fato) + 1.0))


func _festa(m: Dictionary) -> void:
	# Se acabou de mostrar o fato do último lugar, deixa ler antes da medalha.
	if Time.get_ticks_msec() / 1000.0 - _ultimo_lugar < 0.5:
		await get_tree().create_timer(4.0).timeout
		var espera := 0.0
		while Som.falando() and espera < 12.0:     # deixa a curiosidade terminar de ser contada
			await get_tree().create_timer(0.25).timeout
			espera += 0.25
	Som.tocar("vitoria", -5.0)
	if jogador.boneco and not jogador.nadando:
		jogador.boneco.gesto("Joinha")
	_ficha("Fogo" if m.alvo == "fogo" else {"escorpiao": "Escorpiao", "javali": "Javali"}.get(m.alvo, "Medalha"), "Missão cumprida: " + str(m.titulo), m.fim, "+%d moedas   +%d de experiência" % [int(m.moedas), int(m.xp)], maxf(8.0, Som.falar(m.dono, m.fim) + 1.0))


func _cartao_especie(id: String) -> void:
	var a: Dictionary = Jogo.animais[id]
	_ficha(id, "Nova espécie: " + str(a.nome), a.fato, "", maxf(8.0, Som.falar("eu_" + Jogo.d.personagem, a.fato) + 1.0))
