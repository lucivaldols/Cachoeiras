class_name Animal
extends Node3D
## Bicho simples. O "jeito" vem de data/animais.json:
## anda, foge, voa, nada, paira ou parado. Os de "perigo" ficam em mob.gd.

const VISTA := 60.0   ## além disso, some e para de pensar
const MIUDOS: Array[String] = ["Abelha", "Borboleta", "Joaninha", "Carrapato"]
const RAIO := 5.0     ## quanto se afasta do seu lugar

var especie := ""
var dados: Dictionary
var alcance := 3.6
var meio := 0.4
var mundo: Mundo
var jogador: Jogador
var boneco: Boneco
var _casa := Vector3.ZERO
var _destino := Vector3.ZERO
var _espera := 0.0
var _fugindo := 0.0
var _voando := 0.0
var _alto := 0.0
var _fase := randf() * TAU


func _ready() -> void:
	add_to_group("interativo")
	alcance = dados.alcance
	boneco = Boneco.criar("animais/" + especie)
	add_child(boneco)
	if especie in MIUDOS: # de longe nem dá para ver
		for g: GeometryInstance3D in boneco.find_children("*", "GeometryInstance3D", true, false):
			g.visibility_range_end = 20.0 if Jogo.leve else 35.0
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_casa = global_position
	_casa.y = _chao(_casa.x, _casa.z)
	global_position = _casa
	_destino = _casa
	_espera = randf() * 4.0
	boneco.rotation.y = randf() * TAU
	boneco.tocar("Voar" if dados.jeito == "paira" else "Nadar" if dados.jeito == "nada" else "Parado")


func pode_interagir() -> bool:
	return visible and not especie in Jogo.d.album


func acao() -> String:
	return "Registrar: " + str(dados.nome)


func interagir(_quem: Jogador) -> void:
	Som.tocar("foto", -6.0)
	Jogo.registrar(especie)


func _chao(x: float, z: float) -> float:
	if dados.jeito == "nada":
		return mundo.nivel_agua(x, z) - 0.75
	return mundo.altura(x, z)


## O bicho de terra não entra na água nem sobe barranco; o peixe não sai do fundo.
func _serve(p: Vector3) -> bool:
	var nivel := mundo.nivel_agua(p.x, p.z)
	var h := mundo.altura(p.x, p.z)
	if dados.jeito == "nada":
		return nivel > -900.0 and h < nivel - 1.2
	return h > nivel + 0.05 and absf(h - global_position.y) < 2.0 and not mundo.tem_calcamento(p.x, p.z)


func _sortear(centro: Vector3, raio: float) -> void:
	for i in 6:
		var a := randf() * TAU
		var p := centro + Vector3(cos(a), 0, sin(a)) * randf_range(raio * 0.3, raio)
		if _serve(p):
			_destino = p
			return


func _physics_process(dt: float) -> void:
	var ate := jogador.global_position - global_position
	var longe := ate.length()
	if visible != (longe < VISTA):
		visible = longe < VISTA
		boneco.process_mode = Node.PROCESS_MODE_INHERIT if visible else Node.PROCESS_MODE_DISABLED
	if not visible:
		return
	var v: float = dados.vel
	match dados.jeito:
		"paira":
			_fase += dt
			var p := _casa + Vector3(sin(_fase * 0.5) * 1.6, 1.0 + sin(_fase * 1.7) * 0.25, cos(_fase * 0.37) * 1.6)
			_virar(p - global_position, dt)
			global_position = global_position.lerp(p, 1.0 - exp(-2.0 * dt))
		"parado":
			boneco.tocar("Parado")
		"voa":
			_passaro(dt, longe)
		_:
			var correndo := Vector2(jogador.velocity.x, jogador.velocity.z).length() > 4.6
			if dados.jeito == "foge" and longe < (9.0 if correndo else 2.2) and _fugindo <= 0.0:
				_fugindo = 2.5
				_sortear(global_position - Vector3(ate.x, 0, ate.z).normalized() * 8.0, 2.0)
			_fugindo -= dt
			_andar(dt, v * (3.2 if _fugindo > 0.0 else 1.0))


func _virar(rumo: Vector3, dt: float) -> void:
	if Vector2(rumo.x, rumo.z).length() > 0.02:
		boneco.rotation.y = lerp_angle(boneco.rotation.y, atan2(rumo.x, rumo.z), 1.0 - exp(-6.0 * dt))


func _andar(dt: float, v: float) -> void:
	var falta := _destino - global_position
	falta.y = 0.0
	if falta.length() < 0.15:
		_espera -= dt
		if dados.jeito != "nada":
			boneco.tocar("Parado")
		if _espera <= 0.0:
			_espera = randf_range(2.0, 6.0) if dados.jeito != "nada" else 0.3
			_sortear(_casa, RAIO)
		return
	var p := global_position + falta.normalized() * minf(v * dt, falta.length())
	if not _serve(p):
		_destino = global_position
		return
	p.y = lerpf(global_position.y, _chao(p.x, p.z), 1.0 - exp(-12.0 * dt))
	_virar(falta, dt)
	global_position = p
	boneco.tocar("Nadar" if dados.jeito == "nada" else "Andar", clampf(v / float(dados.vel), 1.0, 2.2))


## Fica no chão; de tempos em tempos, ou com susto, dá uma volta no ar e pousa no mesmo lugar.
func _passaro(dt: float, longe: float) -> void:
	if _voando <= 0.0:
		boneco.tocar("Parado")
		_espera -= dt
		var susto := longe < 5.0 and Vector2(jogador.velocity.x, jogador.velocity.z).length() > 4.6
		if susto or _espera < -14.0:
			_voando = 9.0
			_espera = randf() * 8.0
		return
	_voando -= dt
	var t := 1.0 - _voando / 9.0
	var a := _fase + t * TAU * 2.0
	var raio := 6.0 * sin(t * PI)
	_alto = 4.5 * sin(t * PI)
	var p := _casa + Vector3(cos(a) * raio, 0, sin(a) * raio)
	p.y = maxf(mundo.altura(p.x, p.z), _casa.y) + _alto
	if _voando <= 0.0:
		p = _casa
	_virar(p - global_position, dt)
	global_position = p
	boneco.tocar("Voar", 1.3)
