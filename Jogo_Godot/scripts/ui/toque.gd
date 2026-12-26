class_name ControlesDeToque
extends Control
## Joystick e botões para celular. Cuida de cada dedo separado: dá para andar, olhar e pular ao mesmo tempo.

const RAIO0 := 78.0
var RAIO := RAIO0      ## muda com o tamanho escolhido nas Configurações
var _base := Vector2.ZERO   ## lugar do joystick parado (o flutuante volta para cá)
const PEDAIS := ["esquerda", "direita", "acelerar", "frear"]   ## no carro: volante e pedais separados

var botoes := {}          ## ação -> [centro, raio, texto]
var tem_alvo := false
var cansado := 0.0:       ## segundos de descanso, mostrados no botão de correr
	set(v):
		if ceili(v) != ceili(cansado):
			queue_redraw()
		cansado = v
var _dedo_joy := -1
var _centro := Vector2.ZERO
var _ponta := Vector2.ZERO
var _dedos_olhar := {}
var _dedos_botao := {}
var dirigindo := false:
	set(v):
		if v != dirigindo:
			dirigindo = v
			soltar_tudo()
			_arrumar()


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	resized.connect(_arrumar)
	Jogo.config_mudou.connect(_arrumar)
	_arrumar()


func _arrumar() -> void:
	var k := float(Jogo.cfg("tam"))
	RAIO = RAIO0 * k
	_base = Vector2(150, size.y - 150) + Vector2(-1, 1) * (k - 1.0) * 40.0
	_centro = _base
	_ponta = _centro
	if dirigindo:   # volante na esquerda, pedais na direita, como num carro de verdade
		botoes = {
			"esquerda": [Vector2(110, size.y - 125), 66.0, "<"],
			"direita": [Vector2(275, size.y - 125), 66.0, ">"],
			"acelerar": [size - Vector2(115, 135), 80.0, "Acelerar"],
			"frear": [size - Vector2(300, 95), 62.0, "Freio/Ré"],
			"interagir": [size - Vector2(270, 255), 50.0, "Sair"],
			"camera": [size - Vector2(66, 340), 34.0, "Câmera"],
		}
		queue_redraw()
		return
	botoes = {
		"pular": [size - Vector2(95, 105), 58.0, "Pular"],
		"correr": [size - Vector2(225, 80), 46.0, "Correr"],
		"interagir": [size - Vector2(215, 195), 52.0, "Usar"],
		"atacar": [size - Vector2(90, 232), 54.0, "Atacar"],
		"poder": [size - Vector2(330, 175), 42.0, "Grito"],
		"escudo": [size - Vector2(335, 72), 42.0, "Escudo"],
		"camera": [size - Vector2(66, 340), 34.0, "Câmera"],
	}
	# os três da barra de baixo são desenhados pelo Hud; aqui só recebem o dedo
	for acao: String in botoes:       # tamanho: o raio cresce e o botão se afasta do canto na mesma medida
		var b: Array = botoes[acao]
		b[0] = size - (size - b[0]) * k
		b[1] = b[1] * k
	for i in 3:
		botoes[Hud.RAPIDOS[i][0]] = [Vector2(size.x / 2 + (i - 1) * Hud.CASA, size.y - 52), 34.0, ""]
	queue_redraw()


func soltar_tudo() -> void:
	_dedo_joy = -1
	_centro = _base
	_ponta = _centro
	_dedos_olhar.clear()
	for acao: String in _dedos_botao.values():
		if acao != "correr" and acao not in PEDAIS:
			Controles.apertar(acao, false)
	_dedos_botao.clear()
	Controles.joystick = Vector2.ZERO
	queue_redraw()


func _input(e: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if e is InputEventScreenTouch or e is InputEventScreenDrag:
		e = make_input_local(e)
	if e is InputEventScreenTouch:
		if e.pressed:
			_apertou(e.index, e.position)
		else:
			_soltou(e.index)
		queue_redraw()
	elif e is InputEventScreenDrag:
		if e.index == _dedo_joy:
			_mover_joystick(e.position)
		elif _dedos_olhar.has(e.index):
			Controles.olhar.emit(e.relative * 1.9)


func _apertou(dedo: int, p: Vector2) -> void:
	for acao: String in botoes:
		if acao == "interagir" and not tem_alvo:
			continue
		if p.distance_to(botoes[acao][0]) < botoes[acao][1] + 8.0:
			_dedos_botao[dedo] = acao
			if acao in PEDAIS:
				_pedais()
			elif acao == "correr":
				Controles.correr_toque = not Controles.correr_toque
			else:
				Controles.apertar(acao)
			get_viewport().set_input_as_handled()
			return
	var flutua: bool = Jogo.cfg("flutuante") and p.x < size.x * 0.42 and p.y > size.y * 0.35
	if not dirigindo and _dedo_joy < 0 and (p.distance_to(_centro) < RAIO * 1.9 or flutua):
		_dedo_joy = dedo
		if flutua and p.distance_to(_base) >= RAIO * 1.9:   # joystick flutuante: nasce embaixo do polegar
			_centro = Vector2(clampf(p.x, RAIO + 20, size.x * 0.42), clampf(p.y, size.y * 0.35, size.y - RAIO - 20))
		_mover_joystick(p)
	elif p.y > 120.0:
		_dedos_olhar[dedo] = true


func _soltou(dedo: int) -> void:
	if dedo == _dedo_joy:
		_dedo_joy = -1
		_centro = _base
		_ponta = _centro
		Controles.joystick = Vector2.ZERO
	_dedos_olhar.erase(dedo)
	if _dedos_botao.has(dedo):
		var acao: String = _dedos_botao[dedo]
		_dedos_botao.erase(dedo)
		if acao in PEDAIS:
			_pedais()
		elif acao != "correr":
			Controles.apertar(acao, false)


func _pedais() -> void:
	var segura: Array = _dedos_botao.values()
	var x := float("direita" in segura) - float("esquerda" in segura)
	var y := 1.0 if "frear" in segura else -1.0 if "acelerar" in segura else 0.0
	Controles.joystick = Vector2(x, y)


func _mover_joystick(p: Vector2) -> void:
	var v := ((p - _centro) / RAIO).limit_length(1.0)
	_ponta = _centro + v * RAIO
	Controles.joystick = v if v.length() > 0.15 else Vector2.ZERO
	queue_redraw()


func _draw() -> void:
	var op := float(Jogo.cfg("opac"))     ## opacidade escolhida: 0,55 é o padrão de antes
	var ko := op / 0.55
	if not dirigindo:
		draw_circle(_centro, RAIO + 14, Color(0.08, 0.19, 0.18, minf(0.4 * ko, 0.9)))
		draw_arc(_centro, RAIO + 14, 0, TAU, 48, Color(1, 0.96, 0.87, minf(0.6 * ko, 1.0)), 3.0, true)
		draw_circle(_ponta, 36 * RAIO / RAIO0, Color(1, 0.96, 0.87, minf(0.85 * ko, 1.0)))
	var fonte: Font = preload("res://fonts/nunito-900.woff2")
	for acao: String in botoes:
		var b: Array = botoes[acao]
		if b[2] == "" or (acao == "interagir" and not tem_alvo):
			continue
		var aceso: bool = acao in _dedos_botao.values() or (acao == "correr" and Controles.correr_toque and cansado <= 0.0) or acao == "interagir"
		draw_circle(b[0], b[1], Color(Tema.SOL, 0.9) if aceso else Color(0.08, 0.19, 0.18, op))
		draw_arc(b[0], b[1], 0, TAU, 40, Color(1, 0.96, 0.87, minf(0.75 * ko, 1.0)), 3.0, true)
		if acao == "esquerda" or acao == "direita":   # seta desenhada, sem depender da fonte
			var lado := -1.0 if acao == "esquerda" else 1.0
			var c: Vector2 = b[0]
			draw_colored_polygon(PackedVector2Array([c + Vector2(28 * lado, 0), c + Vector2(-18 * lado, -30), c + Vector2(-18 * lado, 30)]), Color("20302a") if aceso else Tema.CREME)
			continue
		var texto: String = "%d s" % ceili(cansado) if acao == "correr" and cansado > 0.0 else b[2]
		var w := fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
		draw_string(fonte, b[0] + Vector2(-w / 2, 6), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Color("20302a") if aceso else Tema.CREME)
