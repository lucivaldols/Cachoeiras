class_name TelaInicio
extends CanvasLayer
## Tela inicial: os cinco personagens na praça, para escolher com quem jogar.

signal comecar(personagem: String, continuar: bool)

const FALAS := {
	"Guia": "Conhece cada curva da trilha.",
	"Turista": "Veio conhecer Itaitu pela primeira vez.",
	"Aventureira": "Não perde uma cachoeira.",
	"Brigadista": "Protege a mata do fogo.",
	"Ambientalista": "Estuda as águas e os bichos.",
}

## Em frente à igreja, de costas para ela.
const LUGAR := Vector3(145.2, 0, 94.0)
const FRENTE := Vector3(-0.954, 0, 0.299)

var mundo: Mundo
var camera: Camera3D
var escolhido := 0
var _bonecos: Array[Boneco] = []
var _cena: Node3D
var _nome: Label
var _fala: Label
var _foco := 0.0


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
	_montar()
	_escolher(escolhido)
	_arrumar()


func _montar() -> void:
	var r := Control.new()
	r.theme = Tema.criar()
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_PASS
	add_child(r)
	var t := Tema.texto("Caça às Cachoeiras", 60, Tema.CREME, true)
	t.add_theme_constant_override("outline_size", 18)
	t.add_theme_color_override("font_outline_color", Color("14312f"))
	t.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	t.grow_horizontal = Control.GROW_DIRECTION_BOTH
	t.offset_top = 22
	r.add_child(t)
	var p := PanelContainer.new()
	p.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	p.grow_horizontal = Control.GROW_DIRECTION_BOTH
	p.grow_vertical = Control.GROW_DIRECTION_BEGIN
	p.offset_bottom = -44
	p.custom_minimum_size.x = 640
	r.add_child(p)
	var v := Tema.coluna(10)
	p.add_child(v)
	var l := Tema.linha(14)
	v.add_child(l)
	l.add_child(_seta("<", -1))
	var meio := Tema.coluna(0)
	meio.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(meio)
	_nome = Tema.texto("", 30, Tema.SOL, true)
	_nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	meio.add_child(_nome)
	_fala = Tema.paragrafo("", 18)
	_fala.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	meio.add_child(_fala)
	l.add_child(_seta(">", 1))
	var b := Tema.linha(12)
	v.add_child(b)
	var novo := Tema.botao("Começar a aventura" if not Jogo.tem_salvo() else "Começar do zero", func() -> void: comecar.emit(Jogo.PERSONAGENS[escolhido], false), not Jogo.tem_salvo())
	novo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if Jogo.tem_salvo():
		var c := Tema.botao("Continuar", func() -> void: comecar.emit(Jogo.PERSONAGENS[escolhido], true), true)
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_child(c)
	b.add_child(novo)
	if Jogo.tem_salvo():
		var dica := Tema.texto("Todos os personagens dividem as mesmas missões: troque e continue de onde parou.", 15, Tema.CREME)
		dica.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		dica.add_theme_constant_override("outline_size", 6)
		dica.add_theme_color_override("font_outline_color", Color("14312f"))
		v.add_child(dica)
	var cr := Tema.texto("Ruas: © colaboradores do OpenStreetMap (ODbL)  •  Construções: Microsoft (ODbL)  •  Relevo: Terrain Tiles", 13, Tema.CREME)
	cr.add_theme_constant_override("outline_size", 6)
	cr.add_theme_color_override("font_outline_color", Color("14312f"))
	cr.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	cr.grow_horizontal = Control.GROW_DIRECTION_BOTH
	cr.grow_vertical = Control.GROW_DIRECTION_BEGIN
	cr.offset_bottom = -12
	r.add_child(cr)


func _seta(s: String, d: int) -> Button:
	var b := Tema.botao(s, func() -> void: _escolher(wrapi(escolhido + d, 0, _bonecos.size())))
	b.custom_minimum_size = Vector2(64, 64)
	b.focus_mode = Control.FOCUS_NONE
	return b


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("esquerda"):
		_escolher(wrapi(escolhido - 1, 0, _bonecos.size()))
	elif e.is_action_pressed("direita"):
		_escolher(wrapi(escolhido + 1, 0, _bonecos.size()))


func _escolher(i: int) -> void:
	escolhido = i
	_nome.text = Jogo.PERSONAGENS[i]
	_fala.text = FALAS[Jogo.PERSONAGENS[i]]
	_bonecos[i].soltar()
	_bonecos[i].gesto("Acenar")


func _process(dt: float) -> void:
	_foco = lerpf(_foco, escolhido, 1.0 - exp(-5.0 * dt))
	_arrumar()


func _arrumar() -> void:
	var lado := FRENTE.cross(Vector3.UP) # da esquerda para a direita de quem olha
	for i in _bonecos.size():
		var b := _bonecos[i]
		b.tocar("Parado")
		var q := LUGAR - lado * (i - 2) * 1.3 + FRENTE * 0.9 * clampf(1.0 - absf(_foco - i), 0.0, 1.0)
		b.position = Vector3(q.x, mundo.altura(q.x, q.z), q.z)
	var y := Vector3.UP * mundo.altura(LUGAR.x, LUGAR.z)
	camera.position = LUGAR + y + FRENTE * 7.4 - lado * (_foco - 2.0) * 0.4 + Vector3.UP * 1.5
	camera.look_at(LUGAR + y - lado * (_foco - 2.0) * 0.6 + Vector3.UP * 1.0)


func fechar() -> void:
	_cena.queue_free()
	queue_free()
