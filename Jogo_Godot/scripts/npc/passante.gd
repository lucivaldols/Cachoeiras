class_name Passante
extends AnimatableBody3D
## Morador andando na calçada: vai e volta pela rua, para quando tem alguém na frente e cumprimenta quem chega perto.

const FALAS := [
	"Bom dia! Já foi na cachoeira hoje?",
	"Leve o seu lixo de volta, viu? A serra agradece.",
	"Cuidado com escorpião debaixo das pedras!",
	"A água da nascente é de todo mundo. Cuide dela.",
	"Viu fogo no mato? Liga 193 e sai de perto.",
	"Ouviu a Rádio Comunitária hoje? Tem aviso novo.",
	"Devagar com o carro, que tem criança na rua.",
	"Na trilha, olhe onde pisa e não tire planta do lugar.",
]

var modelo := "Turista"
var rota: PackedVector2Array
var _olho := randf() * 0.2   ## relógio da olhada para a parede
var mundo: Mundo
var jogador: Jogador
var avisar: Callable
var vel := 1.2
var alcance := 2.6
var meio := 1.0
var boneco: Boneco
var _i := 0
var _passo := 1          ## 1 = indo, -1 = voltando
var _parado := 0.0
var _acenou := false
var _travado := 0.0      ## segundos esperando alguém sair da frente


func _ready() -> void:
	collision_layer = 4      # o carro e o jogador batem nele, a câmera não
	collision_mask = 0
	sync_to_physics = false
	add_to_group("interativo")
	add_to_group("passantes")
	boneco = Boneco.criar("personagens/" + modelo)
	add_child(boneco)
	var c := CollisionShape3D.new()
	var f := CapsuleShape3D.new()
	f.radius = 0.3
	f.height = 1.75
	c.shape = f
	c.position.y = 0.88
	add_child(c)
	_i = clampi(_i, 0, rota.size() - 1)
	_pousar(rota[_i])


func comecar_em(i: int, sentido: int) -> void:
	_i = i
	_passo = sentido


func pode_interagir() -> bool:
	return boneco.visible


func acao() -> String:
	return "Cumprimentar"


func interagir(_quem: Node) -> void:
	_parado = 3.0
	_olhar(jogador.global_position - global_position, 1.0)
	boneco.gesto("Acenar")
	if avisar.is_valid():
		avisar.call(FALAS[randi() % FALAS.size()])


func _physics_process(dt: float) -> void:
	if not jogador or rota.size() < 2:
		return
	var longe := global_position.distance_to(jogador.global_position)
	var ver := longe < 70.0
	if boneco.visible != ver:
		boneco.visible = ver
		boneco.process_mode = Node.PROCESS_MODE_INHERIT if ver else Node.PROCESS_MODE_DISABLED
	if longe > 140.0:      # longe demais: nem anda, para não gastar o celular
		return
	if longe < 6.0 and not _acenou and jogador.carro == null:
		_acenou = true
		_parado = maxf(_parado, 1.6)
		_olhar(jogador.global_position - global_position, 1.0)
		boneco.gesto("Acenar")
	elif longe > 20.0:
		_acenou = false
	if _parado > 0.0 or _alguem_na_frente():
		if _parado <= 0.0:
			_travado += dt
			if _travado > 2.5:     # ninguém sai da frente: dá meia-volta
				_travado = 0.0
				_passo = -_passo
				_i = clampi(_i + _passo, 0, rota.size() - 1)
				boneco.rotation.y += PI
		_parado = maxf(_parado - dt, 0.0)
		boneco.tocar("Parado")
		return
	_travado = 0.0
	var alvo := rota[_i]
	var aqui := Vector2(global_position.x, global_position.z)
	var falta := alvo - aqui
	if falta.length() < 0.25:
		_i += _passo
		if _i < 0 or _i >= rota.size():    # fim da calçada: vira e volta
			_passo = -_passo
			_i = clampi(_i + 2 * _passo, 0, rota.size() - 1)
			_parado = randf_range(0.5, 2.5)
		return
	_olho -= dt
	if _olho <= 0.0:        # 26/12 (pedido dele): olha 0,8 m à frente na altura do peito; parede na frente = meia-volta (não atravessa casa)
		_olho = 0.2
		if _parede_na_frente(Vector3(falta.x, 0, falta.y).normalized()):
			_passo = -_passo
			_i = clampi(_i + _passo, 0, rota.size() - 1)
			_parado = randf_range(0.3, 1.2)
			return
	var anda := falta.limit_length(vel * dt)
	_pousar(aqui + anda)
	_olhar(Vector3(falta.x, 0, falta.y), dt * 6.0)
	boneco.tocar("Andar", vel / 1.9)


func _pousar(p: Vector2) -> void:
	global_position = Vector3(p.x, mundo.altura(p.x, p.y), p.y)


func _olhar(d: Vector3, t: float) -> void:
	if Vector2(d.x, d.z).length() > 0.01:
		boneco.rotation.y = lerp_angle(boneco.rotation.y, atan2(d.x, d.z), clampf(t, 0.0, 1.0))


func _parede_na_frente(f: Vector3) -> bool:
	var o := global_position + Vector3.UP * 1.0
	var q := PhysicsRayQueryParameters3D.create(o, o + f * 0.8)
	q.exclude = [get_rid()]
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	return not r.is_empty() and not (r.collider is Jogador) and r.collider.get_parent() != null and not r.collider.is_in_group("passantes") and not r.collider.is_in_group("pessoas")


func _alguem_na_frente() -> bool:
	var f := Vector3(sin(boneco.rotation.y), 0, cos(boneco.rotation.y))
	var outros: Array = [jogador] + get_tree().get_nodes_in_group("passantes") + get_tree().get_nodes_in_group("pessoas")
	for n: Node3D in outros:
		if n == self:
			continue
		var d := n.global_position - global_position
		d.y = 0.0
		if d.dot(f) > 0.2 and d.length() < 1.3:
			return true
	return false
