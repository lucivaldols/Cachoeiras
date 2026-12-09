class_name Mob
extends Animal
## Bicho bravo e chefe. Percebe o jogador, avisa, ataca e, com susto suficiente, vai embora.
## Ninguém morre: a barra é a coragem dele. Os números vêm de "perigo" em data/animais.json e de data/chefes.json.

const PREPARO := 0.45   ## tempo entre o aviso e o golpe: dá para escapar
const LONGE := 16.0     ## não se afasta mais que isso do seu lugar
const VOLTA := 60.0     ## segundos até aparecer de novo
const VOLTA_CHEFE := 240.0
const FUGA := 2.2

var chefe := ""
var servo_de: Mob       ## ajudante de chefe: tem o mesmo modelo e o mesmo golpe, menores
var criar_ajudantes: Callable   ## chefe: chamado uma vez, quando o jogador chega perto
var vencido := false            ## chefe vencido durante a missão: some de vez
var ao_morrer: Callable         ## chefe: chamado quando some (o próximo nasce 3 s depois)
var ajudantes: Array[Mob] = []
var coragem := 1.0
var p: Dictionary
var _pausa := 0.0
var _preparo := 0.0
var _tonto := 0.0
var _sumido := 0.0
var _especial := 5.0
var _fuga := 0.0
var _rumo := Vector3.ZERO
var _avisado := false
var _barra: MeshInstance3D
var _escala := 1.0
var _limite: MeshInstance3D ## círculo amarelo: de fora dele, a foto é segura

static var _ensinou := false


func _ready() -> void:
	p = dados.perigo
	coragem = p.vida
	_escala = p.get("escala", 1.0)
	if chefe:
		boneco = Boneco.criar(p.modelo)
		add_child(boneco)
		boneco.scale = Vector3.ONE * _escala
		for g: GeometryInstance3D in boneco.find_children("*", "GeometryInstance3D", true, false):
			g.visibility_range_end = 0.0
		meio = p.meio
		_casa = global_position
		_casa.y = mundo.altura(_casa.x, _casa.z)
		global_position = _casa
		_especial = randf_range(3.0, 8.0)
		if not servo_de:
			add_to_group("chefes")
			_placa()
	else:
		super()
	add_to_group("perigo")
	_barra = MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(1.1, 0.16)
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/barra.gdshader")
	q.material = m
	_barra.mesh = q
	_barra.position.y = p.get("alto", 1.4 if especie == "Javali" else 1.15)
	_barra.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_barra.visible = false
	add_child(_barra)
	if not chefe:
		_limite = Efeito.limite(self, perto_demais())


func _placa() -> void:
	var l := Label3D.new()
	l.text = dados.nome
	l.font = preload("res://fonts/nunito-900.woff2")
	l.font_size = 64
	l.pixel_size = 0.007
	l.outline_size = 18
	l.outline_modulate = Color("17231f")
	l.modulate = Color("ff8a5c")
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.position.y = float(p.alto) + 0.3
	l.visibility_range_begin = 14.0
	add_child(l)


func acordado() -> bool:
	return _sumido <= 0.0 and coragem > 0.0


## Daqui para dentro ele ataca. Quem corre atrás ataca de onde enxerga.
func perto_demais() -> float:
	return float(p.ve) if float(p.corre) > 0.0 else float(p.raio) + 0.35


func acao() -> String:
	return "Tirar foto: " + str(dados.nome)


## Do jogador até a beirada do bicho (o chefe é grande).
func distancia() -> float:
	return maxf(0.0, jogador.global_position.distance_to(global_position) - (_escala - 1.0) * 0.45)


func pode_interagir() -> bool:
	return not chefe and acordado() and super()


func _physics_process(dt: float) -> void:
	var ate := jogador.global_position - global_position
	var longe := distancia()
	if criar_ajudantes.is_valid() and longe < 70.0:
		var f := criar_ajudantes
		criar_ajudantes = Callable()
		f.call()
	if servo_de and _sumido > 0.0:
		visible = false
		return # só volta junto com o chefe
	if _sumido > 0.0:
		visible = false
		_sumido -= dt
		if vencido and Jogo.estado(chefe) == "ativa":
			_sumido = 5.0       # missão ainda andando: este já foi vencido
		elif _sumido <= 0.0:
			if jogador.global_position.distance_to(_casa) < 25.0:
				_sumido = 3.0 # espera o jogador sair de perto
			else:
				_voltar()
		return
	visible = longe < (90.0 if chefe else VISTA)
	if coragem <= 0.0:
		_ir_embora(dt)
		return
	boneco.process_mode = Node.PROCESS_MODE_INHERIT if visible else Node.PROCESS_MODE_DISABLED
	if not visible:
		return
	_pausa -= dt
	_tonto -= dt
	if _limite:
		_limite.visible = longe < alcance + 3.0
		if not _ensinou and pode_interagir() and longe < alcance and longe > perto_demais():
			_ensinou = true
			Jogo.aviso.emit("Tire a foto de fora do círculo amarelo: é seguro.")
	var livre := Jogo.jogando and not Jogo.painel_aberto
	var viu: bool = livre and longe < float(p.ve) and jogador.global_position.distance_to(_casa) < LONGE + float(p.ve)
	_barra.visible = (not chefe or servo_de != null) and (viu or (coragem < float(p.vida) and longe < 20.0)) # a do chefe fica no alto da tela
	if _preparo > 0.0:
		_preparo -= dt
		_virar(ate, dt)
		if _preparo <= 0.0 and livre and longe < float(p.raio) + 0.35:
			jogador.ferir(int(p.dano), global_position)
		return
	if _tonto > 0.0 or not livre:
		boneco.tocar("Parado")
		return
	if not viu:
		_acalmar(dt, longe)
		return
	if not _avisado and servo_de:
		_avisado = true
	if not _avisado and (chefe or longe < perto_demais() + 0.6):
		_avisado = true
		Som.tocar("cuidado", -8.0)
		Jogo.aviso.emit("%s! Ataque e fuja do círculo vermelho." % dados.nome if chefe else "Cuidado: %s! Saia do círculo ou espante." % str(dados.nome).to_lower())
	_virar(ate, dt)
	if chefe:
		_especial -= dt
		if _especial <= 0.0:
			_golpe_grande()
			return
	if longe < float(p.raio):
		if _pausa <= 0.0:
			_atacar(ate)
		else:
			boneco.tocar("Parado")
	elif float(p.corre) > 0.0 and global_position.distance_to(_casa) < LONGE:
		_mexer(Vector3(ate.x, 0, ate.z).normalized(), float(p.corre), dt)
	elif float(p.corre) > 0.0 and ate.dot(_casa - global_position) > 0.0:
		_mexer(Vector3(ate.x, 0, ate.z).normalized(), float(p.corre), dt)
	else:
		boneco.tocar("Parado")


func _atacar(ate: Vector3) -> void:
	_pausa = p.pausa
	_preparo = PREPARO
	if boneco.tem("Bote") or boneco.tem("Ferroar"):
		boneco.soltar()
		boneco.gesto("Bote" if boneco.tem("Bote") else "Ferroar")
		return
	# quem não tem animação de ataque dá uma investida
	var frente := Vector3(ate.x, 0, ate.z).normalized()
	var t := create_tween()
	t.tween_property(boneco, "position", -frente * 0.35 * _escala, PREPARO * 0.7).set_ease(Tween.EASE_OUT)
	t.tween_property(boneco, "position", frente * 0.6 * _escala, PREPARO * 0.3)
	t.tween_property(boneco, "position", Vector3.ZERO, 0.25)


## Golpe do chefe: um círculo vermelho avisa; sair de dentro evita o dano.
func _golpe_grande() -> void:
	_especial = randf_range(8.0, 12.0) if servo_de else randf_range(5.0, 7.0)
	_tonto = 1.5
	var brasa: bool = p.especial == "brasa"
	var alvos: Array[Vector3] = [jogador.global_position if brasa else global_position]
	var raio := 1.9 if servo_de else 2.4 if brasa else 4.2 + _escala * 0.3
	if brasa and not servo_de:
		_especial += 2.0     # o fogo dá mais tempo entre as brasas
		for i in 1:
			var a := randf() * TAU
			alvos.append(jogador.global_position + Vector3(cos(a), 0, sin(a)) * randf_range(3.5, 5.0))
	for i in alvos.size():
		alvos[i].y = mundo.altura(alvos[i].x, alvos[i].z)
		Efeito.alerta(get_parent(), alvos[i], raio, 1.3)
	var t := create_tween()
	t.tween_property(boneco, "scale", Vector3(1.12, 0.82, 1.12) * _escala, 1.15)
	t.tween_property(boneco, "scale", Vector3(0.94, 1.15, 0.94) * _escala, 0.15)
	t.tween_callback(_explodir.bind(alvos, raio))
	t.tween_property(boneco, "scale", Vector3.ONE * _escala, 0.25)


func _explodir(alvos: Array[Vector3], raio: float) -> void:
	if not acordado() or not Jogo.jogando:
		return
	Som.tocar("dano", -2.0)
	for q in alvos:
		Efeito.onda(get_parent(), q, raio, Color("ff7a2e"))
		var d := jogador.global_position - q
		if Vector2(d.x, d.z).length() < raio and absf(d.y) < 3.0:
			jogador.ferir(int(p.dano) * 2, q)


func _mexer(rumo: Vector3, v: float, dt: float) -> void:
	var q := global_position + rumo * v * dt
	if coragem > 0.0 and mundo.nivel_agua(q.x, q.z) > mundo.altura(q.x, q.z) + 0.2:
		boneco.tocar("Parado")
		return
	q.y = lerpf(global_position.y, mundo.altura(q.x, q.z), 1.0 - exp(-12.0 * dt))
	global_position = q
	boneco.tocar("Andar" if boneco.tem("Andar") else "Parado", clampf(v / 1.4, 1.0, 2.6))


func _acalmar(dt: float, longe: float) -> void:
	if longe > float(p.ve) * 1.6:
		_avisado = false
		if coragem < float(p.vida):
			coragem = minf(p.vida, coragem + float(p.vida) * 0.1 * dt)
			_pintar()
	var casa := _casa - global_position
	casa.y = 0.0
	if float(p.corre) > 0.0 and casa.length() > (0.6 if chefe else RAIO + 1.0):
		_virar(casa, dt)
		_mexer(casa.normalized(), dados.vel, dt)
		_destino = global_position
	elif not chefe and longe < alcance and pode_interagir():
		boneco.tocar("Parado") # fica quieto para a foto
		_destino = global_position
	elif float(p.corre) > 0.0 and not chefe:
		_andar(dt, dados.vel)
	else:
		boneco.tocar("Parado")


func _pintar() -> void:
	((_barra.mesh as QuadMesh).material as ShaderMaterial).set_shader_parameter("cheio", clampf(coragem / float(p.vida), 0.0, 1.0))


func assustar(forca: int, tonto := 0.0) -> void:
	if not acordado():
		return
	coragem -= forca
	_avisado = true
	_tonto = maxf(_tonto, tonto * (0.5 if chefe else 1.0))
	_pintar()
	Som.tocar("acerto", -6.0, 0.1)
	Efeito.numero(get_parent(), global_position + Vector3.UP * (_barra.position.y + 0.1), str(forca), Color("ffd23f"))
	if coragem > 0.0:
		var t := create_tween()
		t.tween_property(boneco, "rotation:z", 0.16, 0.06)
		t.tween_property(boneco, "rotation:z", 0.0, 0.16)
		return
	_preparo = 0.0
	_barra.visible = false
	if _limite:
		_limite.visible = false
	_rumo = global_position - jogador.global_position
	_rumo.y = 0.0
	_rumo = _rumo.normalized()
	_fuga = FUGA
	if servo_de:
		Som.tocar("pegar", -6.0)
	elif chefe:
		for a in ajudantes:
			a.debandar()
		vencido = Jogo.estado(chefe) == "ativa"
		Jogo.evento("chefe", chefe)
	else:
		Som.tocar("pegar", -6.0)
		Jogo.aviso.emit("Você espantou: %s! +%d moedas" % [str(dados.nome).to_lower(), int(p.moedas)])
	Jogo.espantou(int(p.get("moedas", 40)))


## O chefe perdeu: o ajudante vai embora junto.
func debandar() -> void:
	if not acordado():
		return
	coragem = 0.0
	_preparo = 0.0
	_barra.visible = false
	_rumo = (global_position - jogador.global_position) * Vector3(1, 0, 1)
	_rumo = _rumo.normalized()
	_fuga = FUGA


func _ir_embora(dt: float) -> void:
	_fuga -= dt
	if chefe == "fogo": # o fogo não foge: apaga
		boneco.scale = Vector3.ONE * _escala * maxf(0.01, _fuga / FUGA)
	else:
		_virar(_rumo, dt)
		_mexer(_rumo, 6.5, dt)
		boneco.scale = Vector3.ONE * _escala * clampf(_fuga / 0.5, 0.01, 1.0)
	if _fuga <= 0.0 and vencido and not servo_de:
		for a in ajudantes:
			if is_instance_valid(a):
				a.queue_free()
		if ao_morrer.is_valid():
			ao_morrer.call()
		queue_free()
		return
	if _fuga <= 0.0:
		_sumido = VOLTA_CHEFE if chefe else VOLTA
		visible = false


func _voltar() -> void:
	_sumido = 0.0
	for a in ajudantes:
		a._voltar()
	coragem = p.vida
	_avisado = false
	_especial = 5.0
	global_position = _casa
	_destino = _casa
	boneco.scale = Vector3.ONE * _escala
	boneco.position = Vector3.ZERO
	boneco.rotation.z = 0.0
	_pintar()
