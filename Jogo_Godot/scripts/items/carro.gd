class_name Carro
extends CharacterBody3D
## Carro da vila. Parado, dá para entrar e dirigir. Com uma volta (rota), anda
## sozinho devagar pelas ruas e para quando tem gente ou carro na frente.

const MEDIDAS := {  # comprimento, largura, altura (m)
	"Picape_Paredao": Vector3(4.6, 1.8, 2.1), "Picape": Vector3(4.6, 1.8, 1.8), "Moto": Vector3(2.1, 0.7, 1.25),
	"Popular": Vector3(3.8, 1.66, 1.5), "Perua": Vector3(4.3, 1.74, 1.95)}
const NOMES := {"Picape_Paredao": "a picape do paredão", "Picape": "a picape", "Popular": "o carro", "Perua": "a perua", "Moto": "a moto"}
const MAXIMA := 13.0      ## m/s, uns 47 km/h
const RE := 4.5
const ACELERA := 5.5
const FREIA := 12.0
const ENTRE_EIXOS := 2.6

var modelo := "Popular"
var mundo: Mundo
var jogador: Jogador
var rota := PackedVector2Array()   ## volta da rua (vazia = carro parado)
var cruzeiro := 5.0
var motorista: Jogador             ## quem está dirigindo agora
var alcance := 3.6
var meio := 1.0
var vel := 0.0
var e_moto := false             ## moto: o piloto aparece sentado e ela deita na curva
var _inclina := 0.0
## Onde o quadril do piloto fica, no jeito da moto (banco a 0,98 m, um pouco atrás do meio).
const BANCO_MOTO := Vector3(0.0, 1.03, -0.28)
var _alvo := 0
var _rodas: Array[Node3D] = []
var _frente: Array[Node3D] = []
var _giro_rodas := 0.0
var _andou := 0.0
var _som_motor: AudioStreamPlayer3D   ## 26/12: ronco que sobe quando acelera (guia/sons_motor.py)
var _acel := 0.0
var _paredao: AudioStreamPlayer3D


func _ready() -> void:
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	e_moto = modelo == "Moto"
	var cena := load("res://assets/carros/%s.glb" % modelo) as PackedScene
	var corpo := cena.instantiate()
	add_child(corpo)
	for g: GeometryInstance3D in corpo.find_children("*", "GeometryInstance3D", true, false):
		g.visibility_range_end = 90.0 if Jogo.leve else 140.0
		if "_Roda_" in g.name:
			_rodas.append(g)
			if g.position.z > 0.0:
				_frente.append(g)
	var m: Vector3 = MEDIDAS.get(modelo, Vector3(4, 1.7, 1.6))
	var forma := CollisionShape3D.new()
	var caixa := BoxShape3D.new()
	caixa.size = Vector3(m.y, m.z - 0.45, m.x)    # sobra embaixo para não raspar no chão
	forma.shape = caixa
	forma.position.y = 0.45 + (m.z - 0.45) / 2.0
	add_child(forma)
	_som_motor = AudioStreamPlayer3D.new()
	var w := load("res://audio/motor_%s.wav" % ("moto" if e_moto else "carro")) as AudioStreamWAV
	w.loop_mode = AudioStreamWAV.LOOP_FORWARD
	w.loop_begin = 0
	w.loop_end = int(w.get_length() * w.mix_rate)
	_som_motor.stream = w
	_som_motor.bus = "efeitos"
	_som_motor.position = Vector3(0, 0.8, 1.2)
	_som_motor.unit_size = 5.0
	_som_motor.max_distance = 45.0
	add_child(_som_motor)
	if rota.is_empty():
		add_to_group("interativo")
	else:
		_alvo = _mais_perto()
	if modelo == "Picape_Paredao":
		_paredao = AudioStreamPlayer3D.new()
		_paredao.bus = "musica"
		_paredao.stream = load("res://audio/radio/itaitu_1.ogg")
		(_paredao.stream as AudioStreamOggVorbis).loop = true
		_paredao.position = Vector3(0, 1.8, -1.0)
		_paredao.unit_size = 6.0
		_paredao.max_distance = 40.0
		_paredao.volume_db = -6.0
		add_child(_paredao)
	_assentar()


# ---------- como o jogador usa
func pode_interagir() -> bool:
	return motorista == null or motorista == jogador


func acao() -> String:
	return "Sair do carro" if motorista else "Dirigir " + str(NOMES.get(modelo, "o carro"))


func interagir(quem: Jogador) -> void:
	if motorista:
		motorista = null
		quem.sair_do_carro(self)
		Radio.no_carro = false
		Radio.ligar(false)      # o rádio é do carro: saiu, desliga
	else:
		motorista = quem
		quem.entrar_no_carro(self)
		Radio.no_carro = true
		if not Radio.ligado:
			Radio.ligar()
		Som.tocar("clique", -8.0)
		Som.tocar("partida", -6.0)
	_tocar_paredao()


## Lado do motorista, para descer do carro.
func porta() -> Vector3:
	var m: Vector3 = MEDIDAS.get(modelo, Vector3(4, 1.7, 1.6))
	return global_position + global_basis.x * (m.y / 2.0 + 0.9) + Vector3.UP * 0.3


## Ronco: só no veículo dirigido. Tom e volume sobem com a velocidade; o acelerador dá um empurrão a mais.
func _roncar(dt: float) -> void:
	if not motorista:
		if _som_motor.playing:
			_som_motor.stop()
		_acel = 0.0
		return
	if not _som_motor.playing:
		_som_motor.play()
	var r := clampf(absf(vel) / MAXIMA, 0.0, 1.0)
	var alvo := (0.85 + r * (1.5 if e_moto else 1.2) + _acel * 0.25)
	_som_motor.pitch_scale = lerpf(_som_motor.pitch_scale, alvo, 1.0 - exp(-4.0 * dt))
	_som_motor.volume_db = lerpf(_som_motor.volume_db, -14.0 + r * 6.0 + _acel * 4.0, 1.0 - exp(-6.0 * dt))


func _tocar_paredao() -> void:
	if not _paredao:
		return
	var tocar := motorista == null and not Radio.ligado
	if tocar and not _paredao.playing:
		_paredao.play()
	elif not tocar:
		_paredao.stop()


# ---------- movimento
func _physics_process(dt: float) -> void:
	if not mundo:
		return
	if motorista:
		_dirigir(dt)
	elif not rota.is_empty():
		_seguir_rota(dt)
	else:
		vel = move_toward(vel, 0.0, FREIA * dt)
		if absf(vel) > 0.05:
			_andar(dt, 0.0)
	_girar_rodas(dt)
	_roncar(dt)
	if _paredao and Engine.get_physics_frames() % 30 == 0:
		_tocar_paredao()


func _dirigir(dt: float) -> void:
	var c := motorista.direcao if not Jogo.painel_aberto else Vector2.ZERO
	var quer := -c.y
	_acel = maxf(quer, 0.0)
	if quer > 0.05:
		vel = move_toward(vel, MAXIMA * quer, (ACELERA if vel >= 0.0 else FREIA) * dt)
	elif quer < -0.05:
		vel = move_toward(vel, -RE * -quer, (FREIA if vel > 0.0 else ACELERA * 0.6) * dt)
	else:
		vel = move_toward(vel, 0.0, 2.5 * dt)
	var volante := -c.x * clampf(1.0 - absf(vel) / 30.0, 0.45, 1.0)
	_andar(dt, volante)
	_andou += absf(vel) * dt
	if _andou >= 10.0:          # conta para as missões de dirigir
		_andou -= 10.0
		if Jogo.ativas().any(func(m: Dictionary) -> bool: return m.tipo == "dirigir"):
			Jogo.evento("dirigir", "")


func _seguir_rota(dt: float) -> void:
	var p := Vector2(global_position.x, global_position.z)
	var alvo := rota[_alvo]
	if p.distance_to(alvo) < 3.0:
		_alvo = (_alvo + 1) % rota.size()
		alvo = rota[_alvo]
	var frente := Vector2(global_basis.z.x, global_basis.z.z)
	var para := (alvo - p).normalized()
	var volante := clampf(frente.angle_to(para) * -2.0, -1.0, 1.0)
	var quer := cruzeiro * (1.0 - 0.5 * absf(volante))
	if _tem_alguem_na_frente():
		quer = 0.0
	vel = move_toward(vel, quer, (3.0 if quer > vel else FREIA) * dt)
	_andar(dt, volante)


func _tem_alguem_na_frente() -> bool:
	var f := global_basis.z
	for n: Node3D in [jogador, jogador.carro if jogador else null] + get_tree().get_nodes_in_group("carros"):
		if n == null or n == self or not is_instance_valid(n) or not n.is_inside_tree():
			continue
		var d := n.global_position - global_position
		d.y = 0.0
		var a := d.dot(f)
		if a > 0.0 and a < 8.0 and absf(d.dot(global_basis.x)) < 2.2:
			return true
	for n: Node3D in get_tree().get_nodes_in_group("passantes"):   # quem está na calçada não para o carro; só quem pisa na frente
		var d := n.global_position - global_position
		var a := d.dot(f)
		if a > 0.0 and a < 7.0 and absf(d.dot(global_basis.x)) < 1.25:
			return true
	for n: Node3D in get_tree().get_nodes_in_group("pessoas"):
		var d := n.global_position - global_position
		if d.dot(f) > 0.0 and d.length() < 6.0:
			return true
	return false


func _andar(dt: float, volante: float) -> void:
	if absf(vel) > 0.01:
		rotation.y += volante * 0.6 * vel / (1.45 if e_moto else ENTRE_EIXOS) * dt
	if e_moto:   # deita para dentro da curva, mais quanto mais rápido
		_inclina = lerpf(_inclina, -volante * clampf(absf(vel) / MAXIMA, 0.0, 1.0) * 0.45, 1.0 - exp(-6.0 * dt))
	velocity = global_basis.z * vel
	velocity.y = 0.0
	move_and_slide()
	if get_slide_collision_count() > 0 and motorista:   # bateu: perde a velocidade
		vel *= 0.4
	_assentar()


## Cola no chão e inclina com o relevo.
func _assentar() -> void:
	var m: Vector3 = MEDIDAS.get(modelo, Vector3(4, 1.7, 1.6))
	var p := global_position
	var f := global_basis.z * (m.x * 0.38)
	var l := global_basis.x * (m.y * 0.4)
	var hf := mundo.altura(p.x + f.x, p.z + f.z)
	var ht := mundo.altura(p.x - f.x, p.z - f.z)
	var he := mundo.altura(p.x + l.x, p.z + l.z)
	var hd := mundo.altura(p.x - l.x, p.z - l.z)
	global_position.y = (hf + ht + he + hd) / 4.0
	var y := rotation.y
	rotation = Vector3(-atan2(hf - ht, m.x * 0.76), y, _inclina if e_moto else atan2(he - hd, m.y * 0.8))


func _girar_rodas(dt: float) -> void:
	_giro_rodas += vel * dt / 0.4
	var esterco := 0.0
	if motorista:
		esterco = -motorista.direcao.x * 0.45
	for r: Node3D in _rodas:
		r.rotation = Vector3(_giro_rodas, esterco if r in _frente else 0.0, 0.0)


func _mais_perto() -> int:
	var p := Vector2(global_position.x, global_position.z)
	var melhor := 0
	for i in rota.size():
		if rota[i].distance_squared_to(p) < rota[melhor].distance_squared_to(p):
			melhor = i
	return (melhor + 2) % rota.size()
