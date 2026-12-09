extends Node
## Junta teclado, mouse, controle e toque num lugar só.
## O jogador só pergunta "para onde?" e "pulou?"; não sabe de onde veio o comando.

signal olhar(giro: Vector2) ## em pixels de mouse ou de dedo

const TECLAS := {
	"frente": [KEY_W, KEY_UP], "tras": [KEY_S, KEY_DOWN],
	"esquerda": [KEY_A, KEY_LEFT], "direita": [KEY_D, KEY_RIGHT],
	"pular": [KEY_SPACE], "correr": [KEY_SHIFT], "interagir": [KEY_E, KEY_ENTER],
	"camera": [KEY_V], "album": [KEY_TAB], "mapa": [KEY_M], "pausa": [KEY_ESCAPE, KEY_P],
	"atacar": [KEY_F], "poder": [KEY_Q], "escudo": [KEY_R], "mochila": [KEY_B], "fruta": [KEY_1], "bebida": [KEY_2], "kit": [KEY_3], "radio": [KEY_N],
}
const BOTOES := {"pular": JOY_BUTTON_A, "correr": JOY_BUTTON_B, "interagir": JOY_BUTTON_X, "camera": JOY_BUTTON_Y, "album": JOY_BUTTON_BACK, "pausa": JOY_BUTTON_START,
	"atacar": JOY_BUTTON_RIGHT_SHOULDER, "escudo": JOY_BUTTON_LEFT_SHOULDER, "poder": JOY_BUTTON_RIGHT_STICK,
	"fruta": JOY_BUTTON_DPAD_LEFT, "bebida": JOY_BUTTON_DPAD_UP, "kit": JOY_BUTTON_DPAD_RIGHT, "mochila": JOY_BUTTON_DPAD_DOWN}
const EIXOS := {"esquerda": [JOY_AXIS_LEFT_X, -1.0], "direita": [JOY_AXIS_LEFT_X, 1.0], "frente": [JOY_AXIS_LEFT_Y, -1.0], "tras": [JOY_AXIS_LEFT_Y, 1.0]}

var toque := false:            ## mostra os botões na tela
	set(v):
		toque = v
		if not OS.has_feature("mobile"):
			Input.emulate_touch_from_mouse = v # no computador, o mouse faz o papel do dedo
var joystick := Vector2.ZERO   ## x direita, y para baixo (como no teclado)
var correr_toque := false


func _enter_tree() -> void:
	toque = DisplayServer.is_touchscreen_available() and OS.has_feature("mobile")
	for acao: String in TECLAS:
		InputMap.add_action(acao, 0.25)
		for t: Key in TECLAS[acao]:
			var e := InputEventKey.new()
			e.physical_keycode = t
			InputMap.action_add_event(acao, e)
	for acao: String in BOTOES:
		var e := InputEventJoypadButton.new()
		e.button_index = BOTOES[acao]
		InputMap.action_add_event(acao, e)
	for acao: String in EIXOS:
		var e := InputEventJoypadMotion.new()
		e.axis = EIXOS[acao][0]
		e.axis_value = EIXOS[acao][1]
		InputMap.action_add_event(acao, e)


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		olhar.emit(e.relative)


func _process(dt: float) -> void:
	var v := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
	if v.length() > 0.2:
		olhar.emit(v * 900.0 * dt)


func mover() -> Vector2:
	var v := Input.get_vector("esquerda", "direita", "frente", "tras")
	return joystick if joystick.length() > v.length() else v


func correndo() -> bool:
	return correr_toque or Input.is_action_pressed("correr")


## Aperta uma ação como se fosse tecla (usado pelos botões da tela).
func apertar(acao: String, sim := true) -> void:
	var e := InputEventAction.new()
	e.action = acao
	e.pressed = sim
	Input.parse_input_event(e)


func prender_mouse(sim: bool) -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if sim and not toque else Input.MOUSE_MODE_VISIBLE
