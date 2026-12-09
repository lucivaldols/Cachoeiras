class_name Tema
## Cores e peças prontas da interface.

const FUNDO := Color("14312fee")
const CREME := Color("fff6df")
const SOL := Color("f7bf3a")
const FOLHA := Color("3f9a58")
const APAGADO := Color("a9c2b6")


static func caixa(cor: Color, canto := 16, margem := 14, borda := Color.TRANSPARENT) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = cor
	s.set_corner_radius_all(canto)
	s.set_content_margin_all(margem)
	if borda.a > 0.0:
		s.border_color = borda
		s.set_border_width_all(3)
	return s


static func criar() -> Theme:
	var t := Theme.new()
	t.default_font = preload("res://fonts/nunito-700.woff2")
	t.default_font_size = 20
	t.set_color("font_color", "Label", CREME)
	t.set_stylebox("panel", "PanelContainer", caixa(FUNDO))
	var forte: Font = preload("res://fonts/nunito-900.woff2")
	t.set_font("font", "Button", forte)
	t.set_font_size("font_size", "Button", 20)
	for c: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		t.set_color(c, "Button", Color("20302a"))
	t.set_color("font_disabled_color", "Button", Color("20302a88"))
	t.set_stylebox("normal", "Button", caixa(CREME, 14, 12))
	t.set_stylebox("hover", "Button", caixa(Color("ffe6a3"), 14, 12))
	t.set_stylebox("pressed", "Button", caixa(SOL, 14, 12))
	t.set_stylebox("disabled", "Button", caixa(Color("fff6df66"), 14, 12))
	var foco := caixa(Color.TRANSPARENT, 14, 12, SOL)
	foco.draw_center = false
	t.set_stylebox("focus", "Button", foco)
	return t


static func texto(s: String, tamanho := 20, cor := CREME, forte := false) -> Label:
	var l := Label.new()
	l.text = s
	l.add_theme_font_size_override("font_size", tamanho)
	l.add_theme_color_override("font_color", cor)
	if forte:
		l.add_theme_font_override("font", preload("res://fonts/nunito-900.woff2"))
	return l


static func paragrafo(s: String, tamanho := 20, cor := CREME) -> Label:
	var l := texto(s, tamanho, cor)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


static func botao(s: String, ao_clicar: Callable, principal := false) -> Button:
	var b := Button.new()
	b.text = s
	b.custom_minimum_size = Vector2(0, 52)
	if principal:
		b.add_theme_stylebox_override("normal", caixa(SOL, 14, 12))
	b.pressed.connect(func() -> void:
		Som.tocar("clique", -12.0)
		ao_clicar.call())
	return b


static func imagem(caminho: String, lado: float) -> TextureRect:
	var i := TextureRect.new()
	i.texture = load(caminho)
	i.custom_minimum_size = Vector2(lado, lado)
	i.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	i.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	return i


static func linha(espaco := 10) -> HBoxContainer:
	var c := HBoxContainer.new()
	c.add_theme_constant_override("separation", espaco)
	return c


static func coluna(espaco := 8) -> VBoxContainer:
	var c := VBoxContainer.new()
	c.add_theme_constant_override("separation", espaco)
	return c
