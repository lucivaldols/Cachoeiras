class_name MiniMapa
extends Control
## Mapa visto de cima. Pequeno: acompanha o jogador. Grande: mostra a região toda.

var jogador: Jogador
var guia: GuiaMissao
var metros := 130.0       ## largura mostrada no mapa pequeno
var inteiro := false
var _tex: Texture2D = preload("res://textures/minimapa.png")
var _ppm: float
var _o: Vector2


func _ready() -> void:
	clip_contents = true
	_o = Vector2(Jogo.mapa.origem[0], Jogo.mapa.origem[1])
	_ppm = _tex.get_width() / ((Jogo.mapa.celulas[0] - 1) * Jogo.mapa.passo)


func _process(_dt: float) -> void:
	if is_visible_in_tree():
		queue_redraw()


func _draw() -> void:
	if not jogador:
		return
	var p := jogador.get_global_transform_interpolated().origin
	var eu := Vector2(p.x, p.z)
	var mundo := Vector2(_tex.get_size()) / _ppm   # metros cobertos pela foto de cima
	var escala := minf(size.x / mundo.x, size.y / mundo.y) if inteiro else size.x / metros
	var canto := _o + (mundo - size / escala) / 2.0 if inteiro else eu - size / escala / 2.0   # inteiro: mapa todo, centrado
	draw_rect(Rect2(Vector2.ZERO, size), Color("5d8a45"))
	draw_texture_rect_region(_tex, Rect2(Vector2.ZERO, size), Rect2((canto - _o) * _ppm, size / escala * _ppm))
	var tela := func(q: Vector2) -> Vector2: return (q - canto) * escala
	var rota := guia.rota()
	for i in range(1, rota.size()):
		draw_dashed_line(tela.call(rota[i - 1]), tela.call(rota[i]), Tema.SOL, 4.0, 9.0)
	for n: Npc in get_tree().get_nodes_in_group("pessoas"):
		_ponto(tela.call(Vector2(n.global_position.x, n.global_position.z)), Color("4fc46a") if n.is_in_group("lojas") else Color("e8643c"), 6.0)
	for m: Mob in get_tree().get_nodes_in_group("perigo"):
		if m.acordado() and (m.chefe or m.distancia() < 30.0):
			_ponto(tela.call(Vector2(m.global_position.x, m.global_position.z)), Color("e0322b"), 8.0 if m.chefe and not m.servo_de else 4.0)
	if guia.tem_alvo:
		_alfinete(tela.call(Vector2(guia.alvo.x, guia.alvo.z)))
	var c: Vector2 = tela.call(eu)
	var f := jogador.visual.rotation.y
	var d := Vector2(sin(f), cos(f))
	var l := Vector2(-d.y, d.x)
	var seta := PackedVector2Array([c + d * 13, c - d * 9 + l * 9, c - d * 4, c - d * 9 - l * 9])
	draw_colored_polygon(seta, Color.WHITE)
	draw_polyline(seta + PackedVector2Array([seta[0]]), Color("14312f"), 2.5, true)
	draw_rect(Rect2(Vector2.ZERO, size), Tema.CREME, false, 5.0)


## Fora do mapa, o ponto importante fica preso na borda.
func _ponto(q: Vector2, cor: Color, r: float, prende := false) -> void:
	if prende:
		q = q.clamp(Vector2.ONE * 14, size - Vector2.ONE * 14)
	elif not Rect2(Vector2.ZERO, size).has_point(q):
		return
	draw_circle(q, r + 3, Color("14312f"))
	draw_circle(q, r, cor)


## 23/12: o ponto da missão é um alfinete amarelo que pulsa, com o nome da missão no mapa grande. Fora do mapa fica preso na borda.
func _alfinete(q: Vector2) -> void:
	var fora := not Rect2(Vector2.ZERO, size).grow(-18).has_point(q)
	q = q.clamp(Vector2(18, 34), size - Vector2(18, 8))
	var t := Time.get_ticks_msec() / 1000.0
	var onda := fmod(t, 1.2) / 1.2
	draw_arc(q, 8.0 + onda * 18.0, 0, TAU, 32, Color(Tema.SOL, 1.0 - onda), 3.0)
	var topo := q - Vector2(0, 26)
	draw_colored_polygon(PackedVector2Array([q, topo + Vector2(-9, 4), topo + Vector2(9, 4)]), Color("14312f"))
	draw_circle(topo, 12.0, Color("14312f"))
	draw_circle(topo, 9.0, Tema.SOL)
	draw_circle(topo, 3.5, Color("14312f"))
	if inteiro and guia.titulo != "":
		var f := ThemeDB.fallback_font
		var txt := guia.titulo + (" (longe, siga a seta)" if fora else "")
		var w := f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
		var x := clampf(topo.x - w / 2.0, 6.0, size.x - w - 6.0)
		var y := topo.y - 18.0 if topo.y > 40.0 else topo.y + 34.0
		draw_rect(Rect2(x - 5, y - 15, w + 10, 21), Color("14312fdd"))
		draw_string(f, Vector2(x, y), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Tema.CREME)
