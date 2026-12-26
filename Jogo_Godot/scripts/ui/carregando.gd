class_name TelaCarregando
extends CanvasLayer
## Capa do jogo enquanto a vila carrega. A barra verde enche até `alvo` (0 a 1) com movimento suave.
## A capa tem o trilho vazio no lugar da barra; aqui só se desenha o verde e a porcentagem por cima.

const CAPA := preload("res://textures/capa_carregando.jpg")
const FUNDO := preload("res://textures/capa_fundo.jpg")
const TAM := Vector2(1672, 941)                       ## tamanho da imagem da capa
const TRILHO := Rect2(368, 742, 937, 46)              ## parte de dentro da barra, em pixels da capa

var alvo := 0.0
var mostrado := 0.0
var _capa: TextureRect
var _barra: Control
var _pct: Label
var _brilho := 0.0


func _init() -> void:
	layer = 20
	var fundo := TextureRect.new()                    # laterais em telas mais largas que a capa
	fundo.texture = FUNDO
	fundo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	fundo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	fundo.modulate = Color(0.55, 0.55, 0.55)
	fundo.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(fundo)
	_capa = TextureRect.new()
	_capa.texture = CAPA
	_capa.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_capa.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_capa.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_capa)
	_barra = Control.new()
	_barra.set_anchors_preset(Control.PRESET_FULL_RECT)
	_barra.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_barra.draw.connect(_desenhar)
	add_child(_barra)
	_pct = Tema.texto("0%", 24, Color.WHITE, true)
	_pct.add_theme_color_override("font_outline_color", Color("2a1406"))
	_pct.add_theme_constant_override("outline_size", 8)
	_pct.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_pct.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(_pct)


## Onde a capa aparece na tela (mantém a proporção, centralizada).
func _area_capa() -> Rect2:
	var tela := _capa.size
	var e := minf(tela.x / TAM.x, tela.y / TAM.y)
	var t := TAM * e
	return Rect2((tela - t) * 0.5, t)


func _trilho_tela() -> Rect2:
	var a := _area_capa()
	var e := a.size.x / TAM.x
	return Rect2(a.position + TRILHO.position * e, TRILHO.size * e)


func _process(dt: float) -> void:
	# anda rápido quando está longe do alvo e devagar perto dele; nunca volta
	mostrado = minf(alvo, mostrado + maxf(0.25, (alvo - mostrado) * 3.0) * dt)
	_brilho = fmod(_brilho + dt * 0.6, 1.0)
	var r := _trilho_tela()
	_pct.add_theme_font_size_override("font_size", maxi(12, int(r.size.y * 0.62)))
	_pct.position = r.position + Vector2(r.size.x * 0.03, 0)
	_pct.size = Vector2(r.size.x * 0.94, r.size.y)
	_pct.text = "%d%%" % int(round(mostrado * 100.0))
	_barra.queue_redraw()


func _desenhar() -> void:
	var r := _trilho_tela()
	var w := r.size.x * mostrado
	if w < 2.0:
		return
	var raio := int(r.size.y * 0.5)
	var verde := StyleBoxFlat.new()
	verde.bg_color = Color("1fc21a")
	verde.set_corner_radius_all(raio)
	verde.border_color = Color("0b7a0c")
	verde.set_border_width_all(maxi(1, int(r.size.y * 0.06)))
	_barra.draw_style_box(verde, Rect2(r.position, Vector2(maxf(w, r.size.y), r.size.y)))
	var claro := StyleBoxFlat.new()                   # faixa clara em cima, como na arte
	claro.bg_color = Color(0.75, 1.0, 0.6, 0.55)
	claro.set_corner_radius_all(int(raio * 0.6))
	var m := r.size.y * 0.14
	_barra.draw_style_box(claro, Rect2(r.position + Vector2(raio * 0.6, m), Vector2(maxf(0.0, w - raio * 1.2), r.size.y * 0.24)))
	# brilho que corre dentro da parte cheia
	var bx := r.position.x + fmod(_brilho * (w + r.size.y * 2.0), w + r.size.y * 2.0) - r.size.y
	if bx > r.position.x and bx < r.position.x + w - r.size.y * 0.6:
		_barra.draw_rect(Rect2(bx, r.position.y + m, r.size.y * 0.5, r.size.y - m * 2.0), Color(1, 1, 1, 0.18))


## Enche até o fim, some devagar e se apaga.
func fechar() -> void:
	alvo = 1.0
	while mostrado < 0.999 and is_inside_tree():
		await get_tree().process_frame
	var t := create_tween()
	for n: Node in get_children():
		t.parallel().tween_property(n, "modulate:a", 0.0, 0.35)
	await t.finished
	queue_free()
