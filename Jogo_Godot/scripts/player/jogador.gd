class_name Jogador
extends CharacterBody3D
## Corpo do jogador: anda, corre, pula, nada e sobe escada; câmera em 1ª ou 3ª pessoa.
## O corpo não gira: só o modelo gira. Assim a câmera fica livre.
## A leitura dos controles (_ler) é separada do movimento (_mover): no futuro, a rede entra no lugar de _ler.

signal alvo_mudou(alvo: Node3D)
signal ferido

const ANDA := 3.2
const CORRE := 7.2
const NADA := 2.6
const SOBE := 2.6
const PULO := 6.0
const GRAVIDADE := 16.0
const DEGRAU := 0.36      ## sobe sozinho meio-fio e degrau até esta altura
const FUNDO := 1.15       ## profundidade em que começa a nadar
const OLHOS := 1.62
const FOLEGO := 500.0     ## metros correndo sem parar
const DESCANSO := 15.0    ## segundos só andando depois que o fôlego acaba
const GRITO := {"mana": 30, "forca": 50, "raio": 8.0}
const ESCUDO := {"mana": 40, "tempo": 8.0}

@export var sensibilidade := 0.0028

var mundo: Mundo
var boneco: Boneco
var primeira_pessoa := false
var nadando := false
var na_escada := false
var alvo: Node3D          ## pessoa, bicho ou objeto que dá para usar agora
var direcao := Vector2.ZERO
var quer_correr := false
var quer_pular := false
var folego := FOLEGO
var cansado := 0.0        ## segundos que faltam para poder correr de novo
var escudo := 0.0         ## segundos de escudo
var _golpe := 0.0
var _imune := 0.0
var _bolha: MeshInstance3D
var _na_mao := ""
var _giro := 0.0          ## câmera: volta
var _cima := -0.22        ## câmera: inclinação
var _passo := 0.0
var _relogio := 0.0
var _altura_camera := 0.0
var _de := Vector3.ZERO    ## passagem entre a escada e o piso da torre
var _para := Vector3.ZERO
var _passagem := 0.0
var _empurra := 0.0
var carro: Carro           ## carro que está dirigindo
const QUADRIL := 0.733     ## altura do quadril do boneco em pé (osso "quadril")

@onready var visual: Node3D = $Visual
@onready var pivo: Node3D = $Pivo
@onready var braco: SpringArm3D = $Pivo/Braco
@onready var camera: Camera3D = $Pivo/Braco/Camera
@onready var raio: RayCast3D = $Raio


func _ready() -> void:
	braco.add_excluded_object(get_rid())
	Controles.olhar.connect(_olhar)
	pivo.top_level = true
	Jogo.mudou.connect(_pegar_na_mao)


func vestir(personagem: String) -> void:
	if boneco:
		boneco.queue_free()
	boneco = Boneco.criar("personagens/" + personagem)
	visual.add_child(boneco)
	boneco.tocar("Parado")
	_na_mao = ""
	_pegar_na_mao()


func _pegar_na_mao() -> void:
	var m: String = Jogo.loja[Jogo.d.usando.mao].modelo if Jogo.d.usando.has("mao") else ""
	if boneco and m != _na_mao:
		_na_mao = m
		boneco.segurar(m)


func ir_para(p: Vector3, giro := 0.0) -> void:
	global_position = p
	velocity = Vector3.ZERO
	_giro = giro + PI
	visual.rotation.y = giro
	_altura_camera = p.y
	reset_physics_interpolation()


func _olhar(d: Vector2) -> void:
	if not Jogo.jogando or Jogo.painel_aberto:
		return
	var s := sensibilidade * float(Jogo.cfg("sens"))
	_giro = wrapf(_giro - d.x * s, -PI, PI)
	_cima = clampf(_cima - d.y * s, -1.35, 1.35 if primeira_pessoa else 0.45)


func _unhandled_input(e: InputEvent) -> void:
	if not Jogo.jogando or Jogo.painel_aberto:
		return
	if e.is_action_pressed("camera"):
		trocar_camera()
	elif e.is_action_pressed("pular"):
		quer_pular = true
	elif carro and e.is_action_pressed("interagir"):
		get_viewport().set_input_as_handled()
		carro.interagir(self)
	elif carro:
		return               # dirigindo: sem ataque nem poderes
	elif e.is_action_pressed("interagir") and is_instance_valid(alvo):
		get_viewport().set_input_as_handled()
		alvo.interagir(self)
	elif e.is_action_pressed("atacar") or (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED):
		atacar()
	elif e.is_action_pressed("poder"):
		gritar()
	elif e.is_action_pressed("escudo"):
		defender()
	elif e.is_action_pressed("fruta"):
		consumir("vida")
	elif e.is_action_pressed("bebida"):
		consumir("mana")
	elif e.is_action_pressed("kit"):
		consumir("cura")


func trocar_camera() -> void:
	primeira_pessoa = not primeira_pessoa
	_cima = 0.0 if primeira_pessoa else -0.22


func _process(dt: float) -> void:
	var p := get_global_transform_interpolated().origin
	_altura_camera = lerpf(_altura_camera, p.y, 1.0 - exp(-14.0 * dt)) if absf(_altura_camera - p.y) < 1.5 else p.y
	var alto := OLHOS if not nadando else 1.35
	if not carro:
		pivo.global_position = Vector3(p.x, _altura_camera + alto, p.z)
	pivo.rotation = Vector3(_cima, _giro, 0)
	if carro:
		p = carro.get_global_transform_interpolated().origin
		alto = 1.9
		if direcao.x == 0.0 and absf(carro.vel) > 1.0:   # câmera volta para trás do carro
			_giro = lerp_angle(_giro, carro.rotation.y + PI, 1.0 - exp(-2.5 * dt))
		pivo.global_position = Vector3(p.x, p.y + alto, p.z)
	braco.spring_length = lerpf(braco.spring_length, 0.0 if primeira_pessoa else ((5.0 if carro.e_moto else 7.5) if carro else 4.2), 1.0 - exp(-10.0 * dt))
	visual.visible = (carro == null or carro.e_moto) and braco.get_hit_length() > 0.75
	if carro and carro.e_moto:   # o piloto vai sentado na moto, deitando com ela
		visual.global_transform = carro.get_global_transform_interpolated() * Transform3D(Basis(), Carro.BANCO_MOTO - Vector3(0, QUADRIL, 0))


func _physics_process(dt: float) -> void:
	if not mundo:
		return
	_ler()
	if cansado > 0.0:
		quer_correr = false
	_golpe = maxf(0.0, _golpe - dt)
	_imune = maxf(0.0, _imune - dt)
	escudo = maxf(0.0, escudo - dt)
	if _bolha:
		_bolha.visible = escudo > 0.0 and (escudo > 1.5 or fmod(escudo, 0.3) > 0.12) and not primeira_pessoa
	if carro:
		global_position = carro.global_position + Vector3.UP * 0.5
		velocity = Vector3.ZERO
		_relogio -= dt
		if _relogio <= 0.0:
			_relogio = 0.1
			_procurar_alvo()
		return
	var antes := global_position
	_mover(dt)
	_cansar(dt, Vector2(global_position.x - antes.x, global_position.z - antes.z).length())
	_animar()
	_relogio -= dt
	if _relogio <= 0.0:
		_relogio = 0.1
		_procurar_alvo()


func _ler() -> void:
	if not Jogo.jogando or Jogo.painel_aberto:
		direcao = Vector2.ZERO
		quer_correr = false
		quer_pular = false
		return
	var m := Controles.mover()
	direcao = m.clamp(-Vector2.ONE, Vector2.ONE) if carro else m.limit_length(1.0)   # no carro: virar não tira força do acelerador
	quer_correr = Controles.correndo()


## Correr gasta o fôlego pela distância andada; sem correr, ele volta aos poucos.
func _cansar(dt: float, andou: float) -> void:
	if cansado > 0.0:
		cansado = maxf(0.0, cansado - dt)
		folego = FOLEGO * (1.0 - cansado / DESCANSO)
	elif quer_correr and andou > 0.01:
		folego -= minf(andou, CORRE * 1.3 * dt) # levado para outro lugar não conta
		if folego <= 0.0:
			folego = 0.0
			cansado = DESCANSO
			Jogo.aviso.emit("Ufa! 500 metros correndo. Descanse andando por 15 s.")
	else:
		folego = minf(FOLEGO, folego + FOLEGO / DESCANSO * dt)


# ---------- ataque e defesa
func _perigos(ate: float) -> Array[Mob]:
	var r: Array[Mob] = []
	for m: Mob in get_tree().get_nodes_in_group("perigo"):
		if m.acordado() and m.distancia() < ate:
			r.append(m)
	r.sort_custom(func(a: Mob, b: Mob) -> bool: return a.distancia() < b.distancia())
	return r


func atacar() -> void:
	if _golpe > 0.0 or nadando or (na_escada and not is_on_floor()):
		return
	_golpe = 0.65
	boneco.golpear()
	Som.tocar("golpe" if Jogo.d.usando.has("mao") else "palmas", -8.0, 0.08)
	var perto := _perigos(Jogo.alcance_do_ataque() + 0.6)   # golpe em área: pega todos em volta
	if not perto:
		return
	var d := perto[0].global_position - global_position
	visual.rotation.y = atan2(d.x, d.z)
	await get_tree().create_timer(0.2).timeout
	if not is_instance_valid(self) or not is_inside_tree():
		return
	Efeito.onda(get_parent(), global_position, Jogo.alcance_do_ataque() + 0.6, Color("ffd23f"))
	for bicho in perto:
		if is_instance_valid(bicho):
			bicho.assustar(Jogo.ataque())


## Poder de ataque: um grito que assusta todos em volta.
func gritar() -> void:
	if _golpe > 0.0:
		return
	var perto := _perigos(GRITO.raio)
	if not perto:
		Jogo.aviso.emit("Nenhum bicho bravo por perto.")
		return
	if not Jogo.gastar_mana(GRITO.mana):
		Jogo.aviso.emit("Falta mana para o grito. Beba água.")
		return
	_golpe = 0.8
	Som.tocar("grito", -6.0)
	Efeito.onda(get_parent(), global_position, GRITO.raio, Color("5fd0ff"))
	for m in perto:
		m.assustar(GRITO.forca, 1.6)


## Poder de defesa: nada machuca enquanto a bolha durar.
func defender() -> void:
	if escudo > 0.0:
		return
	if not Jogo.gastar_mana(ESCUDO.mana):
		Jogo.aviso.emit("Falta mana para o escudo. Beba água.")
		return
	escudo = ESCUDO.tempo
	Som.tocar("escudo", -10.0)
	if not _bolha:
		_bolha = Efeito.bolha()
		add_child(_bolha)


func consumir(tipo: String) -> void:
	var id := Jogo.melhor(tipo)
	if not id:
		Jogo.aviso.emit("Acabou: %s. Compre na loja." % {"vida": "fruta", "mana": "água", "cura": "kit de socorro"}[tipo])
	elif Jogo.usar(id):
		Som.tocar({"vida": "comer", "mana": "beber", "cura": "equipar"}[tipo], -8.0)
		Efeito.numero(get_parent(), global_position + Vector3.UP * 2.2, "+%d" % int(Jogo.loja[id].valor), Color("5fd0ff") if tipo == "mana" else Color("7fe07a"))


## Dano em porcentagem da vida. A defesa do equipamento desconta.
func ferir(dano: int, de: Vector3) -> void:
	if carro or _imune > 0.0 or not Jogo.jogando or Jogo.painel_aberto:
		return
	_imune = 0.7
	var alto := global_position + Vector3.UP * 2.2
	if escudo > 0.0:
		Som.tocar("acerto", -10.0)
		Efeito.numero(get_parent(), alto, "Defendeu!", Color("8ff0c0"))
		return
	var n := maxi(1, roundi(dano * (100 - Jogo.defesa()) / 100.0))
	Som.tocar("dano", -4.0, 0.06)
	Efeito.numero(get_parent(), alto, "-%d" % n, Color("ff6a55"))
	var fora := global_position - de
	fora.y = 0.0
	velocity += fora.normalized() * 6.0
	ferido.emit()
	Jogo.sofrer(n)


func _mover(dt: float) -> void:
	var rumo := Vector3(direcao.x, 0, direcao.y).rotated(Vector3.UP, _giro)
	var nivel := mundo.nivel_agua(global_position.x, global_position.z)
	var fundura := nivel - global_position.y
	nadando = fundura > (FUNDO - 0.35 if nadando else FUNDO) and not (is_on_floor() and fundura < FUNDO)
	if _passar(dt, rumo):
		return
	var escada := _escada()
	na_escada = escada != null and not nadando
	var rapidez := CORRE if quer_correr else ANDA
	if nadando:
		rapidez = NADA * (1.5 if quer_correr else 1.0)
	elif fundura > 0.4:
		rapidez *= 0.6
	if not carro and not quer_correr:   # joystick analógico: pouco empurrão = passo lento, todo = andar normal
		rapidez *= clampf(direcao.length() * 1.25, 0.35, 1.0)
	if boneco and boneco.atacando():
		rapidez *= 0.4
	var chao := Vector3(velocity.x, 0, velocity.z).lerp(rumo * rapidez, 1.0 - exp(-(12.0 if is_on_floor() or nadando else 4.0) * dt))
	velocity.x = chao.x
	velocity.z = chao.z
	if na_escada and rumo.length() > 0.1:
		var frente := rumo.dot(-escada.global_basis.z)
		if frente > 0.2:
			velocity = -escada.global_basis.z * 0.9
			velocity.y = SOBE
		elif not is_on_floor():
			velocity = escada.global_basis.z * 0.4
			velocity.y = -SOBE
	elif na_escada and not is_on_floor():
		velocity = Vector3.ZERO
	elif nadando:
		velocity.y = lerpf(velocity.y, (nivel - 1.0 - global_position.y) * 4.0, 1.0 - exp(-6.0 * dt))
		if quer_pular and fundura > 0.7:
			velocity.y = 3.4
	elif is_on_floor():
		velocity.y = 0.0
		if quer_pular:
			velocity.y = PULO
			Som.tocar("pulo", -12.0, 0.06)
	else:
		velocity.y = maxf(velocity.y - GRAVIDADE * dt, -30.0)
	quer_pular = false
	var antes := is_on_floor()
	if antes and velocity.y <= 0.0:
		_subir_degrau(dt)
	move_and_slide()
	if global_position.y < mundo.altura(global_position.x, global_position.z) - 3.0:
		ir_para(Vector3(global_position.x, mundo.altura(global_position.x, global_position.z) + 0.5, global_position.z), visual.rotation.y)
	if boneco and boneco.atacando():
		pass # continua virado para o bicho
	elif rumo.length() > 0.1:
		visual.rotation.y = lerp_angle(visual.rotation.y, atan2(rumo.x, rumo.z), 1.0 - exp(-12.0 * dt))
	elif primeira_pessoa:
		visual.rotation.y = _giro + PI
	_som_de_passo(dt, fundura)


func _subir_degrau(dt: float) -> void:
	var anda := Vector3(velocity.x, 0, velocity.z) * dt
	if anda.length() < 0.005 or not test_move(global_transform, anda):
		return
	anda += anda.normalized() * 0.06
	var alto := global_transform.translated(Vector3.UP * DEGRAU)
	if test_move(global_transform, Vector3.UP * DEGRAU) or test_move(alto, anda):
		return
	var c := KinematicCollision3D.new()
	if test_move(alto.translated(anda), Vector3.DOWN * DEGRAU, c) and c.get_angle() < floor_max_angle:
		global_position.y += DEGRAU - c.get_travel().length() + 0.01


## No alto da escada, passa sozinho pela cancela estreita: da escada para o piso e do piso para a escada.
func _passar(dt: float, rumo: Vector3) -> bool:
	if _passagem > 0.0:
		_passagem = maxf(0.0, _passagem - dt)
		velocity = Vector3.ZERO
		quer_pular = false
		var t := 1.0 - _passagem / 0.45
		global_position = _de.lerp(_para, t) + Vector3.UP * sin(t * PI) * 0.15
		return true
	var quer := false
	for e: Area3D in get_tree().get_nodes_in_group("escada"):
		var alto: Vector3 = e.get_meta("piso")
		if global_position.distance_to(alto) > 6.0:
			continue
		var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(alto, alto + Vector3.DOWN * 4.0, 1))
		if not r:
			continue
		var piso: Vector3 = r.position
		var frente := rumo.dot(-e.global_basis.z)
		var fora := (global_position - piso).dot(e.global_basis.z)
		if frente > 0.3 and fora > 1.0 and e.overlaps_body(self) and global_position.y > piso.y - 0.25:
			_para = piso + Vector3.UP * 0.03
			quer = true
		elif frente < -0.5 and fora < 1.6 and fora > -0.5 and absf(global_position.y - piso.y) < 0.4 and Vector2(velocity.x, velocity.z).length() < 1.2:
			_para = e.get_meta("degrau")
			_para.y = piso.y - 0.8
			quer = true
	_empurra = _empurra + dt if quer else 0.0
	if _empurra > 0.12:
		_empurra = 0.0
		_de = global_position
		_passagem = 0.45
	return false


func _escada() -> Area3D:
	for e: Area3D in get_tree().get_nodes_in_group("escada"):
		if e.overlaps_body(self):
			return e
	return null


func _animar() -> void:
	if not boneco:
		return
	var v := Vector2(velocity.x, velocity.z).length()
	if v > 0.5 or not is_on_floor():
		boneco.soltar()
	if nadando:
		boneco.tocar("Nadar", clampf(v / NADA, 0.45, 1.4), 0.3)
	elif na_escada and not is_on_floor():
		boneco.tocar("Andar", 1.0 if absf(velocity.y) > 0.1 else 0.0)
	elif not is_on_floor() and absf(velocity.y) > 1.5:
		boneco.tocar("Pular", 1.0, 0.1)
	elif v > 4.6:
		boneco.tocar("Correr", v / CORRE * 1.15)
	elif v > 0.3:
		boneco.tocar("Andar", clampf(v / 1.9, 0.5, 2.0))
	else:
		boneco.tocar("Parado")


func _som_de_passo(dt: float, fundura: float) -> void:
	var v := Vector2(velocity.x, velocity.z).length()
	if not (is_on_floor() or nadando) or v < 0.6:
		return
	_passo += v * dt
	if _passo > (1.0 if v < 4.6 else 1.75):
		_passo = 0.0
		if nadando or fundura > 0.1:
			Som.tocar("agua", -14.0, 0.12)
		else:
			Som.tocar("passo_pedra" if mundo.tem_calcamento(global_position.x, global_position.z) else "passo_terra", -19.0, 0.12)


## Escolhe o alvo mais perto que não esteja atrás de parede.
func _procurar_alvo() -> void:
	var melhor: Node3D = null
	var menor := INF
	if carro:
		melhor = carro
	elif Jogo.jogando and not Jogo.painel_aberto:
		var olhos := global_position + Vector3.UP * 1.3
		var frente := -pivo.global_basis.z
		for n: Node3D in get_tree().get_nodes_in_group("interativo"):
			if not n.pode_interagir():
				continue
			var meio: Vector3 = n.global_position + Vector3.UP * n.meio
			var d := olhos.distance_to(meio)
			if d > n.alcance:
				continue
			var nota := d - 1.5 * frente.dot((meio - olhos).normalized())
			if nota >= menor:
				continue
			raio.global_position = olhos
			raio.target_position = raio.to_local(meio)
			raio.force_raycast_update()
			if raio.is_colliding() and raio.get_collision_point().distance_to(meio) > 0.5:
				continue
			melhor = n
			menor = nota
	if melhor != alvo:
		alvo = melhor
		alvo_mudou.emit(alvo)


func entrar_no_carro(c: Carro) -> void:
	carro = c
	braco.add_excluded_object(c.get_rid())
	collision_layer = 0
	collision_mask = 0
	visual.visible = c.e_moto
	if c.e_moto and boneco:
		boneco.pilotar()
	primeira_pessoa = false
	_giro = c.rotation.y + PI
	_cima = -0.25
	alvo = null
	alvo_mudou.emit(null)
	_procurar_alvo()


func sair_do_carro(c: Carro) -> void:
	carro = null
	braco.remove_excluded_object(c.get_rid())
	collision_layer = 2
	collision_mask = 5
	visual.visible = true
	visual.transform = Transform3D.IDENTITY
	if boneco:
		boneco.tocar("Parado")
	var p := c.porta()
	ir_para(Vector3(p.x, mundo.altura(p.x, p.z) + 0.2, p.z), c.rotation.y)
	alvo = null
	alvo_mudou.emit(null)
	_procurar_alvo()
