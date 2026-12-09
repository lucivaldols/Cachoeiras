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
	var escala := size.x / (_tex.get_width() / _ppm) if inteiro else size.x / metros
	var canto := _o if inteiro else eu - size / escala / 2.0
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
		_ponto(tela.call(Vector2(guia.alvo.x, guia.alvo.z)), Tema.SOL, 9.0, true)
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
