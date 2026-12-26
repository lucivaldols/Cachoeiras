class_name TelaInicio
extends CanvasLayer
## Menus antes do jogo, com o cenário 3D de verdade ao fundo:
## principal (na cachoeira) → iniciar aventura (na vila) → personagem, garagem, configurações.

signal comecar(personagem: String, continuar: bool)

const FALAS := {
	"Guia": "Conhece cada curva da trilha.",
	"Turista": "Veio conhecer Itaitu pela primeira vez.",
	"Aventureira": "Não perde uma cachoeira.",
	"Brigadista": "Protege a mata do fogo.",
	"Ambientalista": "Estuda as águas e os bichos.",
}
const CARROS := [
	["Picape_Paredao", "Picape do paredão", "Som no talo para as festas da vila."],
	["Picape", "Picape", "Vai bem na estrada de terra."],
	["Popular", "Carro popular", "Leve e econômico para rodar na vila."],
	["Perua", "Perua", "Cabe a família inteira e a farofa."],
	["Moto", "Moto de trilha", "Sobe a serra e as estradas de terra."],
]
var VERSAO := str(ProjectSettings.get_setting("application/config/version", ""))   ## lida do project.godot, para não ficar velha

## Em frente à igreja, de costas para ela.
const IGREJA := Vector2(18.0, -2.0)   ## frente da igreja matriz (portas amarelas), para o menu
const LUGAR := Vector3(145.2, 0, 94.0)
const FRENTE := Vector3(-0.954, 0, 0.299)
## Vitrine da garagem: na rua de pedra ao lado da praça, com a rua livre atrás da câmera.
const VITRINE := Vector3(142.6, 0, 62.0)

# madeira, verde e ouro dos botões: normal, em cima, apertado, borda
const MADEIRA := [Color("8b5a2b"), Color("a06b36"), Color("6e4520"), Color("4e2f12")]
const VERDE := [Color("49ad37"), Color("5cc246"), Color("3a8f2b"), Color("f4d34a")]
const OURO := [Color("d79d24"), Color("e8b23a"), Color("b9831a"), Color("7a5310")]

var mundo: Mundo
var camera: Camera3D
var escolhido := 0
var pagina := "menu"
var _bonecos: Array[Boneco] = []
var _heroi: Boneco
var _amigo: Boneco
var _carro: Node3D
var _carro_i := 0
var _cena: Node3D
var _raiz: Control
var _paginas := {}
var _nome: Label
var _fala: Label
var _carro_nome: Label
var _carro_fala: Label
var _carro_usar: Button
var _ficha: Label
var _novo: Button
var _apagar := false
var _veio_do_inicio := false
var _cortina: ColorRect
var _foco := 0.0
var _tempo := 0.0
var _arrasto := 0.0
var _gesto := 3.0


func _ready() -> void:
	_cena = Node3D.new()
	mundo.add_child(_cena)
	for i in Jogo.PERSONAGENS.size():
		var b := Boneco.criar("personagens/" + Jogo.PERSONAGENS[i])
		_cena.add_child(b)
		b.rotation.y = atan2(FRENTE.x, FRENTE.z)
		b.tocar("Parado")
		_bonecos.append(b)
	camera = Camera3D.new()
	camera.fov = 50
	camera.far = 2600
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_cena.add_child(camera)
	camera.current = true
	escolhido = maxi(0, Jogo.PERSONAGENS.find(Jogo.d.personagem))
	_foco = escolhido
	for i in CARROS.size():
		if CARROS[i][0] == str(Jogo.d.get("carro", "")):
			_carro_i = i
	_vestir_heroi()
	_montar()
	_escolher(escolhido)
	ir("menu", false)


# ---------- 3D
func _vestir_heroi() -> void:
	for b: Boneco in [_heroi, _amigo]:
		if b:
			b.queue_free()
	_heroi = Boneco.criar("personagens/" + Jogo.PERSONAGENS[escolhido])
	_amigo = Boneco.criar("personagens/" + Jogo.PERSONAGENS[(escolhido + 1) % Jogo.PERSONAGENS.size()])
	for b: Boneco in [_heroi, _amigo]:
		_cena.add_child(b)
		b.tocar("Parado")


## Fim da trilha: o herói fica nela, de frente para a câmera, com a queda d'água atrás.
func _cachoeira() -> Dictionary:
	var c: Array = Jogo.mapa.caminho
	return {"queda": Vector2(c[-1][0], c[-1][1]), "heroi": Vector2(c[-9][0], c[-9][1])}


func _no_chao(p: Vector2) -> Vector3:
	return Vector3(p.x, mundo.altura(p.x, p.y), p.y)


func _arrumar(dt: float) -> void:
	var lado := FRENTE.cross(Vector3.UP)
	var y := Vector3.UP * mundo.altura(LUGAR.x, LUGAR.z)
	for b in _bonecos:
		b.visible = pagina == "personagem"
	_heroi.visible = pagina in ["menu", "inicio", "config"]
	_amigo.visible = pagina in ["menu", "config"]
	if _carro:
		_carro.visible = pagina == "garagem"
	match pagina:
		"menu", "config":
			# 26/12 (pedido dele): a paisagem do menu é a praça em frente à igreja (fachada das portas amarelas, x 17, olhando para leste)
			var dir := Vector2(1, 0)
			var lat := Vector2(-dir.y, dir.x)
			var h: Vector2 = IGREJA - dir * 13.0 + lat * 4.5      # mais para a direita: a árvore da praça fica à esquerda da fachada, como na foto do ponto 1
			_heroi.position = _no_chao(h)
			_heroi.rotation.y = atan2(-dir.x, -dir.y) + 0.35      # de frente para a câmera, meio de lado para a igreja
			_amigo.position = _no_chao(h + lat * 1.6 + dir * 1.4)
			_amigo.rotation.y = atan2(-dir.x, -dir.y) - 0.2
			var giro := sin(_tempo * 0.12) * 0.15
			var cam: Vector2 = h - dir.rotated(giro) * 8.0 + lat * 0.6
			camera.position = _no_chao(cam) + Vector3.UP * 1.9
			camera.look_at(_no_chao(IGREJA + dir * 4.0 + lat * 1.5) + Vector3.UP * 5.0)
		"inicio":
			var p := LUGAR + FRENTE * 2.5
			_heroi.position = Vector3(p.x, mundo.altura(p.x, p.z), p.z)
			_heroi.rotation.y = atan2(FRENTE.x, FRENTE.z)
			camera.position = LUGAR + y + FRENTE * 8.0 + lado * (1.6 + sin(_tempo * 0.2) * 0.3) + Vector3.UP * 1.7
			camera.look_at(LUGAR + y + FRENTE * 2.5 + lado * 1.4 + Vector3.UP * 1.1)
		"personagem":
			_foco = lerpf(_foco, escolhido, 1.0 - exp(-5.0 * dt))
			for i in _bonecos.size():
				var b := _bonecos[i]
				var q := LUGAR - lado * (i - 2) * 1.3 + FRENTE * 0.9 * clampf(1.0 - absf(_foco - i), 0.0, 1.0)
				b.position = Vector3(q.x, mundo.altura(q.x, q.z), q.z)
				if i != escolhido:
					b.tocar("Parado")
					b.rotation.y = lerp_angle(b.rotation.y, atan2(FRENTE.x, FRENTE.z), 1.0 - exp(-4.0 * dt))
			camera.position = LUGAR + y + FRENTE * 7.4 - lado * (_foco - 2.0) * 0.4 + Vector3.UP * 1.5
			camera.look_at(LUGAR + y - lado * (_foco - 2.0) * 0.6 + Vector3.UP * 1.0)
		"garagem":
			var v := Vector3(VITRINE.x, mundo.altura(VITRINE.x, VITRINE.z), VITRINE.z)
			_carro.position = v
			_carro.rotation.y += dt * 0.35 + _arrasto
			_arrasto = 0.0
			camera.position = v + Vector3(0.8, 3.3, 9.8)
			camera.look_at(v + Vector3(0, -0.5, 0))


func _mostrar_carro() -> void:
	var giro := _carro.rotation.y if _carro else 0.6
	if _carro:
		_carro.queue_free()
	_carro = (load("res://assets/carros/%s.glb" % CARROS[_carro_i][0]) as PackedScene).instantiate()
	_carro.rotation.y = giro
	_cena.add_child(_carro)
	_carro_nome.text = CARROS[_carro_i][1]
	_carro_fala.text = CARROS[_carro_i][2]
	var usando: bool = str(Jogo.d.get("carro", "")) == CARROS[_carro_i][0]
	_carro_usar.text = "ESTE É O SEU CARRO" if usando else "USAR ESTE CARRO"
	_carro_usar.disabled = usando


# ---------- interface
func _montar() -> void:
	_raiz = Control.new()
	_raiz.theme = Tema.criar()
	_raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	_raiz.mouse_filter = Control.MOUSE_FILTER_PASS
	add_child(_raiz)
	_paginas.menu = _pagina_menu()
	_paginas.inicio = _pagina_inicio()
	_paginas.personagem = _pagina_personagem()
	_paginas.garagem = _pagina_garagem()
	_paginas.config = _pagina_config()
	var cr := Tema.texto("Ruas: © colaboradores do OpenStreetMap (ODbL)  •  Construções: Microsoft (ODbL)  •  Relevo: Terrain Tiles", 12, Tema.CREME)
	cr.add_theme_constant_override("outline_size", 5)
	cr.add_theme_color_override("font_outline_color", Color("14312f"))
	cr.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	cr.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	cr.grow_vertical = Control.GROW_DIRECTION_BEGIN
	cr.offset_right = -14
	cr.offset_bottom = -6
	_raiz.add_child(cr)
	_cortina = ColorRect.new()
	_cortina.color = Color(0.02, 0.06, 0.05, 0.0)
	_cortina.set_anchors_preset(Control.PRESET_FULL_RECT)
	_cortina.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_raiz.add_child(_cortina)


func _pagina() -> Control:
	var p := Control.new()
	p.set_anchors_preset(Control.PRESET_FULL_RECT)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_raiz.add_child(p)
	return p


## Botão de madeira (ou verde/ouro) com estados: normal, em cima/foco (borda amarela), apertado (afunda) e desligado.
static func botao(s: String, icone: String, ao_clicar: Callable, cores: Array = MADEIRA, alto := 58, letra := 22) -> Button:
	var b := Tema.botao(s, ao_clicar)
	b.custom_minimum_size = Vector2(0, alto)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	if icone:
		b.icon = load("res://textures/menu/ic_%s.png" % icone)
		b.add_theme_constant_override("icon_max_width", int(alto * 0.5))
		b.add_theme_constant_override("h_separation", 14)
	var estilos := {"normal": cores[0], "hover": cores[1], "focus": cores[1], "pressed": cores[2], "hover_pressed": cores[2], "disabled": (cores[0] as Color).darkened(0.35)}
	for e: String in estilos:
		var c := Tema.caixa(estilos[e], 16, 14, cores[3])
		c.set_border_width_all(4)
		c.content_margin_left = 22
		c.shadow_color = Color(0, 0, 0, 0.35)
		c.shadow_size = 0 if e.contains("pressed") else 1
		c.shadow_offset = Vector2(0, 0 if e.contains("pressed") else 6)
		if e.contains("pressed"):
			c.content_margin_top = 18
			c.content_margin_bottom = 10
		if e == "focus":
			c.border_color = Color("ffe36b")
		b.add_theme_stylebox_override(e, c)
	for c: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(c, Color.WHITE)
	b.add_theme_color_override("font_disabled_color", Color(1, 1, 1, 0.55))
	b.add_theme_color_override("font_outline_color", (cores[3] as Color).darkened(0.5) if cores != VERDE else Color("1f5a17"))
	b.add_theme_constant_override("outline_size", 6)
	b.add_theme_font_size_override("font_size", letra)
	return b


static func _tabua(cor := Color("7a4a1f"), borda := Color("4e2f12"), canto := 18) -> StyleBoxFlat:
	var c := Tema.caixa(cor, canto, 16, borda)
	c.set_border_width_all(5)
	c.shadow_color = Color(0, 0, 0, 0.35)
	c.shadow_offset = Vector2(0, 6)
	c.shadow_size = 2
	return c


static func _letreiro(s: String, tamanho: int, cor: Color, contorno: Color) -> Label:
	var l := Tema.texto(s, tamanho, cor, true)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_constant_override("outline_size", maxi(8, tamanho / 4))
	l.add_theme_color_override("font_outline_color", contorno)
	l.add_theme_constant_override("line_spacing", -10)
	return l


## Logo: serra com cachoeira em cima de uma tábua, o lugar e a faixa do lema.
func _logo(grande := true) -> VBoxContainer:
	var v := Tema.coluna(-14)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	var topo := Tema.imagem("res://textures/menu/logo_topo.png", 0)
	topo.custom_minimum_size = Vector2(0, 118 if grande else 80)
	v.add_child(topo)
	var t := PanelContainer.new()
	t.add_theme_stylebox_override("panel", _tabua())
	var tv := Tema.coluna(-8)
	t.add_child(tv)
	tv.add_child(_letreiro("CAÇA ÀS", 44 if grande else 32, Tema.CREME, Color("3a210b")))
	tv.add_child(_letreiro("CACHOEIRAS", 56 if grande else 40, Color("ffcb3c"), Color("5a2e08")))
	v.add_child(t)
	var lugar := PanelContainer.new()
	lugar.add_theme_stylebox_override("panel", _tabua(Color("6b3f19"), Color("3f240c"), 12))
	lugar.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var lh := Tema.linha(8)
	lugar.add_child(lh)
	if grande:
		lh.add_child(Tema.imagem("res://textures/menu/ic_pino.png", 26))
	lh.add_child(_letreiro("Itaitu - Bahia" if grande else "INICIAR AVENTURA", 24 if grande else 19, Tema.CREME, Color("3a210b")))
	v.add_child(lugar)
	if grande:
		var e := Control.new()
		e.custom_minimum_size.y = 22
		v.add_child(e)
		var fx := PanelContainer.new()
		var c := Tema.caixa(Color("f3e6c4"), 6, 8, Color("a7865a"))
		c.content_margin_left = 22
		c.content_margin_right = 22
		fx.add_theme_stylebox_override("panel", c)
		fx.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		fx.add_child(Tema.texto("EXPLORE • DESCUBRA • PRESERVE", 18, Color("5a3a18"), true))
		v.add_child(fx)
	return v


func _coluna_esquerda(p: Control, largura := 400.0) -> VBoxContainer:
	var v := Tema.coluna(12)
	v.set_anchors_preset(Control.PRESET_LEFT_WIDE)
	v.offset_left = 48
	v.offset_right = 48 + largura
	v.offset_top = 12
	v.offset_bottom = -66
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	p.add_child(v)
	return v


func _painel_baixo(p: Control) -> VBoxContainer:
	var pn := PanelContainer.new()
	pn.add_theme_stylebox_override("panel", _tabua(Color("7a4a1fe6"), Color("4e2f12"), 18))
	pn.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	pn.grow_horizontal = Control.GROW_DIRECTION_BOTH
	pn.grow_vertical = Control.GROW_DIRECTION_BEGIN
	pn.offset_bottom = -30
	pn.custom_minimum_size.x = 720
	p.add_child(pn)
	var v := Tema.coluna(10)
	pn.add_child(v)
	return v


func _pagina_menu() -> Control:
	var p := _pagina()
	var v := _coluna_esquerda(p)
	v.add_child(_logo())
	var jogar := botao("JOGAR", "jogar", func() -> void: ir("inicio"), VERDE, 74, 34)
	jogar.name = "Jogar"
	v.add_child(jogar)
	v.add_child(botao("PERSONALIZAR PERSONAGEM", "pincel", func() -> void: ir("personagem"), MADEIRA, 54, 19))
	v.add_child(botao("GARAGEM", "carro", func() -> void: ir("garagem"), MADEIRA, 54, 20))
	v.add_child(botao("CONFIGURAÇÕES", "config", func() -> void: ir("config"), MADEIRA, 54, 20))
	var ver := PanelContainer.new()
	ver.add_theme_stylebox_override("panel", _tabua(Color("6b3f19cc"), Color("3f240c"), 10))
	ver.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	ver.grow_vertical = Control.GROW_DIRECTION_BEGIN
	ver.offset_left = 48
	ver.offset_bottom = -8
	ver.add_child(Tema.texto("VERSÃO ALPHA %s • PC / MOBILE" % VERSAO, 13, Tema.CREME, true))
	p.add_child(ver)
	# canto de cima: moedas do jogo salvo e atalho para as configurações
	var h := Tema.linha(12)
	h.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	h.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	h.offset_right = -24
	h.offset_top = 20
	p.add_child(h)
	var m := PanelContainer.new()
	m.add_theme_stylebox_override("panel", _tabua(Color("7a4a1f"), Color("4e2f12"), 14))
	var mh := Tema.linha(8)
	m.add_child(mh)
	mh.add_child(Tema.imagem("res://textures/menu/ic_moeda.png", 30))
	mh.add_child(_letreiro(str(int(Jogo.d.moedas)) if Jogo.tem_salvo() else "0", 22, Color.WHITE, Color("3a210b")))
	h.add_child(m)
	var cfg := botao("", "config", func() -> void: ir("config"), MADEIRA, 58)
	cfg.custom_minimum_size.x = 58
	cfg.alignment = HORIZONTAL_ALIGNMENT_CENTER
	cfg.focus_mode = Control.FOCUS_NONE
	h.add_child(cfg)
	return p


func _pagina_inicio() -> Control:
	var p := _pagina()
	var v := _coluna_esquerda(p, 380)
	v.add_child(_logo(false))
	var placa := PanelContainer.new()
	placa.add_theme_stylebox_override("panel", _tabua(Color("7a4a1fe6"), Color("4e2f12"), 18))
	v.add_child(placa)
	var b := Tema.coluna(12)
	placa.add_child(b)
	_novo = botao("NOVO JOGO", "novo", _novo_jogo, VERDE, 64, 26)
	_novo.name = "NovoJogo"
	b.add_child(_novo)
	var c := botao("CONTINUAR", "continuar", func() -> void: comecar.emit(Jogo.PERSONAGENS[escolhido], true), OURO, 64, 26)
	c.name = "Continuar"
	c.disabled = not Jogo.tem_salvo()
	b.add_child(c)
	b.add_child(botao("ESCOLHER PERSONAGEM", "pessoa", func() -> void: ir("personagem"), MADEIRA, 58, 20))
	var s := botao("SERVIDOR (MULTIPLAYER)\nem breve", "pessoas", func() -> void: pass, MADEIRA, 58, 17)
	s.disabled = true
	b.add_child(s)
	var volta := botao("VOLTAR", "voltar", func() -> void: ir("menu"), MADEIRA, 54, 22)
	volta.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	volta.grow_vertical = Control.GROW_DIRECTION_BEGIN
	volta.offset_left = 448
	volta.offset_right = 640
	volta.offset_bottom = -28
	p.add_child(volta)
	var f := PanelContainer.new()
	f.add_theme_stylebox_override("panel", _tabua(Color("7a4a1fe6"), Color("4e2f12"), 14))
	f.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	f.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	f.grow_vertical = Control.GROW_DIRECTION_BEGIN
	f.offset_right = -24
	f.offset_bottom = -30
	_ficha = Tema.texto("", 17, Tema.CREME, true)
	f.add_child(_ficha)
	p.add_child(f)
	return p


func _novo_jogo() -> void:
	if Jogo.tem_salvo() and not _apagar:      # primeiro toque avisa; o segundo apaga
		_apagar = true
		_novo.text = "TOQUE DE NOVO: APAGA O PROGRESSO"
		_novo.add_theme_font_size_override("font_size", 16)
		return
	comecar.emit(Jogo.PERSONAGENS[escolhido], false)


func _pagina_personagem() -> Control:
	var p := _pagina()
	var v := _painel_baixo(p)
	var l := Tema.linha(14)
	v.add_child(l)
	l.add_child(_seta("<", -1))
	var meio := Tema.coluna(0)
	meio.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(meio)
	_nome = _letreiro("", 32, Color("ffcb3c"), Color("3a210b"))
	meio.add_child(_nome)
	_fala = Tema.paragrafo("", 18)
	_fala.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	meio.add_child(_fala)
	l.add_child(_seta(">", 1))
	var anim := Tema.linha(10)
	anim.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(anim)
	for a: String in ["Andar", "Correr", "Pular", "Acenar"]:
		var ba := botao(a.to_upper(), "", _animar.bind(a), MADEIRA, 46, 17)
		ba.alignment = HORIZONTAL_ALIGNMENT_CENTER
		ba.custom_minimum_size.x = 124
		anim.add_child(ba)
	var dica := Tema.texto("Arraste para girar o personagem", 15, Tema.CREME)
	dica.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(dica)
	var bl := Tema.linha(12)
	v.add_child(bl)
	bl.add_child(botao("VOLTAR", "voltar", func() -> void: ir("inicio" if _veio_do_inicio else "menu"), MADEIRA, 56, 22))
	var ok := botao("ESCOLHER", "pessoa", _confirmar_personagem, VERDE, 56, 24)
	ok.name = "Escolher"
	ok.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bl.add_child(ok)
	return p


func _animar(nome: String) -> void:
	var b := _bonecos[escolhido]
	b.soltar()
	if nome in Boneco.UMA_VEZ:
		b.gesto(nome)
	else:
		b.tocar(nome)


func _confirmar_personagem() -> void:
	Jogo.d.personagem = Jogo.PERSONAGENS[escolhido]
	_vestir_heroi()
	_atualizar_ficha()
	ir("inicio" if _veio_do_inicio else "menu")


func _pagina_garagem() -> Control:
	var p := _pagina()
	var v := _painel_baixo(p)
	v.add_child(_letreiro("GARAGEM", 24, Tema.CREME, Color("3a210b")))
	var l := Tema.linha(14)
	v.add_child(l)
	var ant := botao("<", "", func() -> void: _trocar_carro(-1), MADEIRA, 64, 26)
	ant.custom_minimum_size.x = 64
	ant.alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_child(ant)
	var meio := Tema.coluna(0)
	meio.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(meio)
	_carro_nome = _letreiro("", 30, Color("ffcb3c"), Color("3a210b"))
	meio.add_child(_carro_nome)
	_carro_fala = Tema.paragrafo("", 18)
	_carro_fala.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	meio.add_child(_carro_fala)
	var prox := botao(">", "", func() -> void: _trocar_carro(1), MADEIRA, 64, 26)
	prox.custom_minimum_size.x = 64
	prox.alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_child(prox)
	var dica := Tema.texto("O carro escolhido fica parado perto da praça quando a aventura começa.", 15, Tema.CREME)
	dica.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(dica)
	var bl := Tema.linha(12)
	v.add_child(bl)
	bl.add_child(botao("VOLTAR", "voltar", func() -> void: ir("menu"), MADEIRA, 56, 22))
	_carro_usar = botao("USAR ESTE CARRO", "carro", _usar_carro, VERDE, 56, 22)
	_carro_usar.name = "UsarCarro"
	_carro_usar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bl.add_child(_carro_usar)
	return p


func _usar_carro() -> void:
	Jogo.d.carro = CARROS[_carro_i][0]
	Jogo.salvar()
	_mostrar_carro()


func _trocar_carro(d: int) -> void:
	_carro_i = wrapi(_carro_i + d, 0, CARROS.size())
	_mostrar_carro()


func _pagina_config() -> Control:
	var p := _pagina()
	var pn := PanelContainer.new()
	pn.add_theme_stylebox_override("panel", _tabua(Color("7a4a1fe6"), Color("4e2f12"), 18))
	pn.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	pn.grow_horizontal = Control.GROW_DIRECTION_BOTH
	pn.grow_vertical = Control.GROW_DIRECTION_BOTH
	pn.custom_minimum_size.x = 560
	p.add_child(pn)
	var v := Tema.coluna(14)
	pn.add_child(v)
	v.add_child(_letreiro("CONFIGURAÇÕES", 28, Tema.CREME, Color("3a210b")))
	for c: String in Som.CANAIS:
		var l := Tema.linha(14)
		v.add_child(l)
		var t := Tema.texto(Som.CANAIS[c], 20, Tema.CREME, true)
		t.custom_minimum_size.x = 130
		l.add_child(t)
		var s := HSlider.new()
		s.name = "Volume_" + c
		s.min_value = 0.0
		s.max_value = 1.0
		s.step = 0.05
		s.value = float(Jogo.d.volumes.get(c, 1.0))
		s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		s.custom_minimum_size.y = 40
		s.value_changed.connect(_volume.bind(c))
		l.add_child(s)
	var ok := botao("PRONTO", "voltar", func() -> void:
		Jogo.salvar()
		ir("menu"), VERDE, 56, 22)
	v.add_child(ok)
	return p


func _volume(x: float, canal: String) -> void:
	Jogo.d.volumes[canal] = x
	Som.volume(canal, x)


func _seta(s: String, d: int) -> Button:
	var b := botao(s, "", func() -> void: _escolher(wrapi(escolhido + d, 0, _bonecos.size())), MADEIRA, 64, 26)
	b.custom_minimum_size = Vector2(64, 64)
	b.alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.focus_mode = Control.FOCUS_NONE
	return b


func _atualizar_ficha() -> void:
	var nivel := ("Nível %d" % Jogo.nivel()) if Jogo.tem_salvo() else "Nova aventura"
	_ficha.text = "%s  •  %s\nItaitu • Jacobina - Bahia" % [Jogo.PERSONAGENS[escolhido], nivel]


## Troca de tela; uma cortina rápida cobre a câmera quando ela muda de lugar (dá tempo de o cenário carregar).
func ir(nome: String, cortina := true) -> void:
	if nome == "personagem":
		_veio_do_inicio = pagina == "inicio"
	if nome == "garagem":
		_mostrar_carro()
	if nome == "inicio":
		_apagar = false
		_novo.text = "NOVO JOGO"
		_novo.add_theme_font_size_override("font_size", 26)
		_atualizar_ficha()
	var longe := (nome in ["menu", "config"]) != (pagina in ["menu", "config"])
	if cortina and longe:
		var t := create_tween()
		t.tween_property(_cortina, "color:a", 1.0, 0.18)
		await t.finished
	pagina = nome
	for k: String in _paginas:
		_paginas[k].visible = k == nome
	_arrumar(0.0)
	if (longe or not cortina) and mundo.alvo:
		mundo.atualizar_blocos(99)
	if cortina and longe:
		var t2 := create_tween()
		t2.tween_property(_cortina, "color:a", 0.0, 0.35)
	for b: Button in _paginas[nome].find_children("*", "Button", true, false):
		if not b.disabled and b.focus_mode != Control.FOCUS_NONE:
			b.grab_focus()
			break


func _unhandled_input(e: InputEvent) -> void:
	if pagina == "personagem":
		if e.is_action_pressed("esquerda"):
			_escolher(wrapi(escolhido - 1, 0, _bonecos.size()))
		elif e.is_action_pressed("direita"):
			_escolher(wrapi(escolhido + 1, 0, _bonecos.size()))
	var dx := 0.0
	if e is InputEventScreenDrag:
		dx = (e as InputEventScreenDrag).relative.x
	elif e is InputEventMouseMotion and (e as InputEventMouseMotion).button_mask & MOUSE_BUTTON_MASK_LEFT:
		dx = (e as InputEventMouseMotion).relative.x
	if dx != 0.0:
		if pagina == "personagem":
			_bonecos[escolhido].rotation.y += dx * 0.012
		elif pagina == "garagem":
			_arrasto += dx * 0.012
	if e.is_action_pressed("ui_cancel") and pagina != "menu":
		ir("inicio" if pagina == "personagem" and _veio_do_inicio else "menu")


func _escolher(i: int) -> void:
	escolhido = i
	_nome.text = Jogo.PERSONAGENS[i]
	_fala.text = FALAS[Jogo.PERSONAGENS[i]]
	_bonecos[i].soltar()
	_bonecos[i].gesto("Acenar")


func _process(dt: float) -> void:
	_tempo += dt
	_gesto -= dt
	if _gesto <= 0.0 and pagina in ["menu", "inicio"]:
		_gesto = 7.0
		_heroi.soltar()
		_heroi.gesto("Joinha" if pagina == "menu" else "Acenar")
	_arrumar(dt)


func fechar() -> void:
	_cena.queue_free()
	queue_free()
