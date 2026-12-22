class_name MapaAmbiental
extends Control
## O mapa do Painel Ambiental. Cada quadrado é uma célula real de 30 m; nada é suavizado.

signal tocou(ponto: Vector2) ## ponto do jogo (x, z)

var painel: PainelAmbiental
var _toque := Vector2(INF, INF)


func _ready() -> void:
	clip_contents = true
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	gui_input.connect(func(e: InputEvent) -> void:
		var ok: bool = (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT) or (e is InputEventScreenTouch and e.pressed)
		if ok:
			_toque = _mundo(e.position)
			tocou.emit(_toque)
			queue_redraw())


func _tamanho() -> Vector2:
	var t := painel.t
	return Vector2(t.nx * t.passo, t.nz * t.passo)


func _tela(x: float, z: float) -> Vector2:
	return (Vector2(x, z) - painel.t.origem) / _tamanho() * size


func _mundo(p: Vector2) -> Vector2:
	return painel.t.origem + p / size * _tamanho()


func _draw() -> void:
	var t := painel.t
	var c: Dictionary = painel.camadas
	draw_rect(Rect2(Vector2.ZERO, size), Color("1d3b37"))
	if c.cobertura:
		draw_texture_rect(t.textura_cobertura(painel.ano), Rect2(Vector2.ZERO, size), false)
	if c.fogo:
		var f := t.textura_fogo(painel.ano)
		if f:
			draw_texture_rect(f, Rect2(Vector2.ZERO, size), false)
	if c.curvas:
		var fonte := ThemeDB.fallback_font
		for l: Dictionary in t.info.curvas:
			var p: Array = l.p
			var pts := PackedVector2Array()
			for i in range(0, p.size(), 2):
				pts.append(_tela(p[i], p[i + 1]))
			var mestra: bool = l.mestra
			draw_polyline(pts, Color(0.1, 0.08, 0.05, 0.85 if mestra else 0.45), 1.6 if mestra else 0.8, true)
			if mestra and pts.size() > 8:
				var meio := pts[pts.size() / 2]
				draw_string_outline(fonte, meio + Vector2(-14, 5), "%d m" % int(l.cota), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, 4, Color(1, 1, 1, 0.85))
				draw_string(fonte, meio + Vector2(-14, 5), "%d m" % int(l.cota), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color("20302a"))
	if c.agua:
		var trilha := PackedVector2Array()
		for q: Array in Jogo.mapa.caminho:
			trilha.append(_tela(q[0], q[1]))
		if trilha.size() > 1:
			draw_polyline(trilha, Color("fff6df"), 2.0, true)
		var rio := PackedVector2Array()
		for q: Array in Jogo.mapa.riacho:
			rio.append(_tela(q[0], q[2]))
		if rio.size() > 1:
			draw_polyline(rio, Color("2f7fff"), 3.0, true)
		for nome: String in ["nascente", "cachoeira"]:
			var q: Array = Jogo.mapa.pontos.get(nome, [])
			if q.size() == 3:
				var s := _tela(q[0], q[2])
				draw_circle(s, 6, Color("2f7fff"))
				draw_string_outline(ThemeDB.fallback_font, s + Vector2(9, 5), nome.capitalize(), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, 4, Color(0, 0, 0, 0.7))
				draw_string(ThemeDB.fallback_font, s + Vector2(9, 5), nome.capitalize(), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color.WHITE)
	if painel.jogador and is_instance_valid(painel.jogador):
		var j := painel.jogador.global_position
		var s := _tela(j.x, j.z)
		draw_circle(s, 9, Color("20302a"))
		draw_circle(s, 6, Tema.SOL)
	if _toque.x != INF:
		var s := _tela(_toque.x, _toque.y)
		var lado := painel.t.passo / _tamanho().x * size.x * 5.0   # destaca a célula de 30 m tocada
		draw_rect(Rect2(s - Vector2(lado, lado) / 2, Vector2(lado, lado)), Color.WHITE, false, 2.0)
	draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, 0.25), false, 2.0)
