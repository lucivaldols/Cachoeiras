class_name Boneco
extends Node3D
## Modelo animado (pessoa ou bicho) com troca suave de animação.

const UMA_VEZ: Array[String] = ["Acenar", "Joinha", "Pular", "Bote", "Ferroar"]

var anim: AnimationPlayer
var atual := ""
var _mao: BoneAttachment3D
var _preso := 0.0 ## segundos em que uma animação de uma vez só não é trocada


static func criar(caminho: String) -> Boneco:
	var b := Boneco.new()
	var m: Node3D = (load("res://assets/%s.glb" % caminho) as PackedScene).instantiate()
	b.add_child(m)
	_colorir(m)
	if Jogo.leve:
		for g: GeometryInstance3D in m.find_children("*", "GeometryInstance3D", true, false):
			g.visibility_range_end = 45.0
	var achados := m.find_children("*", "AnimationPlayer", true, false)
	if achados:
		b.anim = achados[0]
		for a in b.anim.get_animation_list():
			b.anim.get_animation(a).loop_mode = Animation.LOOP_NONE if String(a) in UMA_VEZ else Animation.LOOP_LINEAR
	return b


## Nos bichos, a cor da pele está pintada na própria malha.
static func _colorir(no: Node3D) -> void:
	for m: MeshInstance3D in no.find_children("*", "MeshInstance3D", true, false):
		for s in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(s) as BaseMaterial3D
			if mat and not mat.albedo_texture and (m.mesh as ArrayMesh).surface_get_format(s) & Mesh.ARRAY_FORMAT_COLOR:
				mat.vertex_color_use_as_albedo = true


func tem(nome: String) -> bool:
	return anim != null and anim.has_animation(nome)


func tocar(nome: String, velocidade := 1.0, mistura := 0.2) -> void:
	if _preso > 0.0 or not tem(nome):
		return
	anim.speed_scale = velocidade
	if atual != nome:
		atual = nome
		anim.play(nome, mistura)


## Gesto: toca uma vez e segura até acabar.
func gesto(nome: String) -> void:
	if not tem(nome) or _preso > 0.0:
		return
	atual = nome
	anim.speed_scale = 1.0
	anim.play(nome, 0.2)
	_preso = anim.get_animation(nome).length


func soltar() -> void:
	if atual != "Atacar":
		_preso = 0.0


func atacando() -> bool:
	return atual == "Atacar" and _preso > 0.0


## Golpe de braço, montado sobre os ossos: ergue, desce com força e volta.
func golpear() -> void:
	if not tem("Atacar") and not _criar_golpe():
		return
	atual = "Atacar"
	anim.stop(true)
	anim.speed_scale = 1.0
	anim.play("Atacar", 0.05)
	_preso = anim.get_animation("Atacar").length


## Pose de quem pilota a moto: senta, pernas para a pedaleira, mãos no guidão. Montada sobre os ossos.
func pilotar() -> void:
	if not tem("Pilotar") and not _criar_pilotar():
		return
	_preso = 0.0
	tocar("Pilotar", 1.0, 0.25)


func _criar_pilotar() -> bool:
	if not anim:
		return false
	var e: Skeleton3D = find_children("*", "Skeleton3D", true, false)[0]
	# direção de cada osso, com o boneco olhando para +Z (L fica em +X); pai antes do filho
	var alvo := [
		["coluna", Vector3(0, 1, 0.32)], ["peito", Vector3(0, 1, 0.12)],
		["coxa.L", Vector3(0.22, -0.18, 1)], ["canela.L", Vector3(0.06, -1, -0.12)],
		["coxa.R", Vector3(-0.22, -0.18, 1)], ["canela.R", Vector3(-0.06, -1, -0.12)],
		["braco.L", Vector3(0.38, -0.55, 1)], ["antebraco.L", Vector3(0.12, -0.2, 1)],
		["braco.R", Vector3(-0.38, -0.55, 1)], ["antebraco.R", Vector3(-0.12, -0.2, 1)],
	]
	var a := Animation.new()
	a.length = 1.0
	var raiz := anim.get_node(anim.root_node)
	var posado := {}   # osso -> base global já posada
	for par: Array in alvo:
		var osso := e.find_bone(par[0])
		if osso < 0:
			continue
		var pai := _global_posado(e, e.get_bone_parent(osso), posado)
		var b := _apontar(e, osso, pai, par[1])
		posado[osso] = pai * b
		var t := a.add_track(Animation.TYPE_ROTATION_3D)
		a.track_set_path(t, NodePath(str(raiz.get_path_to(e)) + ":" + e.get_bone_name(osso)))
		a.rotation_track_insert_key(t, 0.0, b.get_rotation_quaternion())
	a.loop_mode = Animation.LOOP_LINEAR
	anim.get_animation_library("").add_animation("Pilotar", a)
	return true


## Base global de um osso, usando a pose já montada dos pais (ou o repouso).
func _global_posado(e: Skeleton3D, osso: int, posado: Dictionary) -> Basis:
	if osso < 0:
		return Basis()
	if posado.has(osso):
		return posado[osso]
	return _global_posado(e, e.get_bone_parent(osso), posado) * e.get_bone_rest(osso).basis.orthonormalized()


func _criar_golpe() -> bool:
	var e: Skeleton3D = find_children("*", "Skeleton3D", true, false)[0]
	var braco := e.find_bone("braco.R")
	var ante := e.find_bone("antebraco.R")
	if not anim or braco < 0 or ante < 0:
		return false
	var a := Animation.new()
	a.length = 0.5
	var raiz := anim.get_node(anim.root_node)
	# [tempo, direção do braço, direção do antebraço]; o boneco olha para +Z
	var poses := [
		[0.0, Vector3(-0.35, -1, 0.1), Vector3(-0.1, -1, 0.4)],
		[0.12, Vector3(-0.35, 0.9, 0.2), Vector3(-0.1, 1, -0.35)],
		[0.24, Vector3(-0.1, -0.15, 1), Vector3(0.1, -0.3, 1)],
		[0.34, Vector3(-0.15, -0.6, 0.8), Vector3(0.1, -0.6, 0.8)],
		[0.5, Vector3(-0.35, -1, 0.1), Vector3(-0.1, -1, 0.4)],
	]
	var pai := e.get_bone_global_rest(e.get_bone_parent(braco)).basis.orthonormalized()
	for k in 2:
		var osso: int = [braco, ante][k]
		var t := a.add_track(Animation.TYPE_ROTATION_3D)
		a.track_set_path(t, NodePath(str(raiz.get_path_to(e)) + ":" + e.get_bone_name(osso)))
		for p: Array in poses:
			var b := _apontar(e, braco, pai, p[1])
			if k == 1:
				b = _apontar(e, ante, pai * b, p[2])
			a.rotation_track_insert_key(t, p[0], b.get_rotation_quaternion())
	anim.get_animation_library("").add_animation("Atacar", a)
	return true


## Rotação do osso, dentro do pai, para o comprimento dele (eixo Y) apontar para a direção.
func _apontar(e: Skeleton3D, osso: int, pai: Basis, direcao: Vector3) -> Basis:
	var b := pai * e.get_bone_rest(osso).basis.orthonormalized()
	return (pai.inverse() * Basis(Quaternion(b.y.normalized(), direcao.normalized())) * b).orthonormalized()


func segurar(caminho: String) -> void:
	if _mao:
		_mao.queue_free()
		_mao = null
	if not caminho:
		for radio: Node3D in find_children("*_Radio_*", "MeshInstance3D", true, false):
			radio.visible = true
		return
	var e: Skeleton3D = find_children("*", "Skeleton3D", true, false)[0]
	_mao = BoneAttachment3D.new()
	e.add_child(_mao)
	_mao.bone_name = "item.R"
	var m: Node3D = (load("res://assets/%s.glb" % caminho) as PackedScene).instantiate()
	_mao.add_child(m)
	if caminho.ends_with("Cajado"):
		m.position = Vector3(0, 0, -0.62)
		m.rotation.x = PI / 2
	else: # lanterna: a luz aponta para a frente da mão
		m.basis = Basis(Vector3.LEFT, Vector3.BACK, Vector3.UP).scaled(Vector3.ONE * 1.5)
		m.position = Vector3(0, 0.02, -0.06)
	for radio: Node3D in e.find_children("*_Radio_*", "MeshInstance3D", true, false): # a mão do brigadista já tem um rádio
		radio.visible = false


func _process(dt: float) -> void:
	_preso = maxf(0.0, _preso - dt)
