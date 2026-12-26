extends Node3D
## Liga os sistemas: cria o mundo, mostra a tela inicial, povoa a região e salva de tempos em tempos.

const AJUDANTES := 3 ## de cada chefe

var mundo: Mundo
var jogador: Jogador
var hud: Hud
var guia: GuiaMissao
var inicio: TelaInicio
var _vivos: Node3D
var _relogio := 0.0
var _voltou := -1000
var _relogio_diario := 0.0
var _jogado := 0.0
var _parado := false


func _ready() -> void:
	get_tree().auto_accept_quit = false
	if Jogo.leve:
		_aliviar()
		get_viewport().size_changed.connect(_aliviar)
	Jogo.carregar()
	Som.ligar(Jogo.d.som)
	Som.aplicar(Jogo.d.volumes)
	var espera := TelaCarregando.new()
	add_child(espera)
	espera.alvo = 0.08
	await get_tree().process_frame
	await get_tree().process_frame
	var cena_glb := await _carregar_vila(espera)   # guardada para o load() do Mundo achar pronta
	espera.alvo = 0.8
	await get_tree().process_frame
	mundo = Mundo.new()
	add_child(mundo)
	espera.alvo = 0.9
	_tela_inicial()
	mundo.alvo = inicio.camera
	mundo.atualizar_blocos(99)
	cena_glb = null
	_contar_queda()
	await espera.fechar()


## Lê o GLB da vila (o arquivo mais pesado) em outra linha de execução, para a barra andar de verdade.
func _carregar_vila(espera: TelaCarregando) -> Resource:
	if not Jogo.mapa.get("mundo_glb", false):
		return null
	if ResourceLoader.load_threaded_request(Mundo.GLB) != OK:
		return null
	var pr := []
	while ResourceLoader.load_threaded_get_status(Mundo.GLB, pr) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		espera.alvo = 0.08 + 0.7 * float(pr[0])
		await get_tree().process_frame
	if ResourceLoader.load_threaded_get_status(Mundo.GLB) != ResourceLoader.THREAD_LOAD_LOADED:
		return null                                # se falhar, o Mundo carrega do jeito antigo
	return ResourceLoader.load_threaded_get(Mundo.GLB)


## O mundo é desenhado com no máximo 600 linhas; textos e botões continuam nítidos.
func _aliviar() -> void:
	Engine.max_fps = 30
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	get_viewport().scaling_3d_scale = clampf(600.0 / maxf(1.0, DisplayServer.window_get_size().y), 0.4, 1.0)


func _contar_queda() -> void:
	var texto := Diario.ultimo()
	if not texto:
		return
	Diario.fechou_bem()
	var p := PanelContainer.new()
	p.theme = Tema.criar()
	p.add_theme_stylebox_override("panel", Tema.caixa(Tema.FUNDO, 16, 14))
	p.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT, Control.PRESET_MODE_MINSIZE, 20)
	var v := Tema.coluna(6)
	p.add_child(v)
	v.add_child(Tema.texto("Da última vez o jogo fechou sozinho", 18, Tema.SOL, true))
	v.add_child(Tema.texto(texto, 15, Tema.CREME))
	v.add_child(Tema.botao("Fechar aviso", p.queue_free))
	inicio.tree_exited.connect(func() -> void:
		if is_instance_valid(p):
			p.queue_free())
	var c := CanvasLayer.new()
	c.layer = 5
	c.add_child(p)
	add_child(c)


func _tela_inicial() -> void:
	inicio = TelaInicio.new()
	inicio.mundo = mundo
	inicio.comecar.connect(comecar)
	add_child(inicio)
	Som.comecar()


func comecar(personagem: String, continuar: bool) -> void:
	if not continuar:
		var carro := str(Jogo.d.get("carro", ""))     # a escolha da garagem não se perde num jogo novo
		Jogo.recomecar(personagem)
		Jogo.d.carro = carro
	Jogo.d.personagem = personagem
	jogador = preload("res://scenes/jogador.tscn").instantiate()
	jogador.mundo = mundo
	add_child(jogador)
	jogador.vestir(personagem)
	var p: Array = Jogo.mapa.inicio
	var onde := Vector3(p[0], p[1] + 0.2, p[2])
	if continuar and Jogo.d.posicao.size() == 3:
		onde = Vector3(Jogo.d.posicao[0], Jogo.d.posicao[1] + 0.2, Jogo.d.posicao[2])
	jogador.ir_para(onde, 0.3)
	jogador.camera.make_current()
	mundo.alvo = jogador
	mundo.atualizar_blocos(99)
	guia = GuiaMissao.new()
	guia.mundo = mundo
	guia.jogador = jogador
	add_child(guia)
	hud = Hud.new()
	hud.jogador = jogador
	hud.guia = guia
	hud.voltar_ao_inicio.connect(_voltar)
	add_child(hud)
	_povoar(personagem)
	inicio.fechar()
	inicio = null
	Jogo.jogando = true
	Jogo.painel_aberto = false
	Controles.prender_mouse(true)
	Jogo.mudou.emit()
	Jogo.salvar()


func _povoar(personagem: String) -> void:
	_vivos = Node3D.new()
	add_child(_vivos)
	for id: String in Jogo.npcs:
		var n := Npc.criar(id, personagem)
		n.jogador = jogador
		n.add_to_group("pessoas")
		if n.dados.get("loja", false):
			n.add_to_group("lojas")
		n.position = Vector3(n.dados.x, mundo.altura(n.dados.x, n.dados.z), n.dados.z)
		n.quer_conversar.connect(hud.conversar)
		_vivos.add_child(n)
	for id: String in Jogo.animais:
		for lugar: Array in Jogo.animais[id].lugares:
			var a: Animal = Mob.new() if Jogo.animais[id].has("perigo") else Animal.new()
			a.especie = id
			a.dados = Jogo.animais[id]
			a.mundo = mundo
			a.jogador = jogador
			a.add_to_group("bichos")
			a.position = Vector3(lugar[0], 0, lugar[1])
			_vivos.add_child(a)
	_carros()
	_chamar_chefes()
	if not Jogo.mudou.is_connected(_chamar_chefes):
		Jogo.mudou.connect(_chamar_chefes)
	_plantadas.clear()
	_mudas()
	if not Jogo.mudou.is_connected(_mudas):
		Jogo.mudou.connect(_mudas)
	for l: Dictionary in Jogo.mapa.lixo:
		if l.id in Jogo.d.coletados:
			continue
		var x := Lixo.new()
		x.id = l.id
		x.add_child((load("res://assets/%s.glb" % l.m) as PackedScene).instantiate())
		for g: GeometryInstance3D in x.find_children("*", "GeometryInstance3D", true, false):
			g.visibility_range_end = 26.0 if Jogo.leve else 45.0
		x.scale = Vector3.ONE * 1.5
		x.position = Vector3(l.x, l.y, l.z)
		x.rotation.y = deg_to_rad(l.g)
		_vivos.add_child(x)


var _plantadas := {}


## Muda nativa em cada área queimada que o jogador já visitou na missão do Seu Guardião.
func _mudas() -> void:
	if not is_instance_valid(_vivos):
		return
	for p: String in Jogo.visitados("guardiao"):
		if _plantadas.has(p) or not Jogo.mapa.pontos.has(p):
			continue
		var q: Array = Jogo.mapa.pontos[p]
		var no := Mundo.instanciar("natureza/Arvore_C")
		no.scale = Vector3.ONE * 0.45
		no.position = Vector3(q[0] - 2.0, mundo.altura(q[0] - 2.0, q[2] + 1.0), q[2] + 1.0)
		_vivos.add_child(no)
		_plantadas[p] = no


## Carros parados (dá para dirigir) e carros que dão a volta no quarteirão.
func _carros() -> void:
	var f := FileAccess.open("res://data/carros.json", FileAccess.READ)
	if f == null:
		return
	var c: Dictionary = JSON.parse_string(f.get_as_text())
	var meu := str(Jogo.d.get("carro", ""))
	if meu and ResourceLoader.exists("res://assets/carros/%s.glb" % meu):   # o carro da garagem, perto da praça
		var g0: Array = Jogo.mapa.get("garagem", [[142.6, 54.0], [144.2, 50.0]])[0]
		c.parados = c.get("parados", []) + [{"modelo": meu, "x": g0[0], "z": g0[1], "g": 0.0, "meu": true}]
	var g1: Array = Jogo.mapa.get("garagem", [[142.6, 54.0], [144.2, 50.0]])[1]   # mapa do Blender: vaga ao lado da rua perto do início
	c.parados = c.get("parados", []) + [{"modelo": "Moto", "x": g1[0], "z": g1[1], "g": 0.0}]   # moto de trilha, perto de onde o jogo começa
	for p: Dictionary in c.get("parados", []):
		var k := _carro(str(p.modelo), PackedVector2Array())
		k.position = Vector3(p.x, mundo.altura(p.x, p.z), p.z)
		k.rotation.y = deg_to_rad(p.g)
		k.add_to_group("carros_parados")
		if p.get("meu", false):
			k.name = "MeuCarro"
		_vivos.add_child(k)
	for v: Dictionary in c.get("voltas", []):
		var pts := PackedVector2Array()
		for q: Array in v.pontos:
			pts.append(Vector2(q[0], q[1]))
		var k := _carro(str(v.modelo), pts)
		k.cruzeiro = float(v.velocidade)
		k.collision_mask = 0          # segue a rua; quem desvia é a gente
		var a := pts[0]
		var b := pts[1]
		k.position = Vector3(a.x, mundo.altura(a.x, a.y), a.y)
		k.rotation.y = atan2(b.x - a.x, b.y - a.y)
		_vivos.add_child(k)
	_passantes(c.get("passeios", []))


## Moradores andando nas calçadas (menos gente no celular).
func _passantes(calcadas: Array) -> void:
	if calcadas.is_empty():
		return
	var modelos := ["Turista", "Aventureira", "Guia", "Ambientalista", "Brigadista"]
	var praca := Vector2(Jogo.mapa.inicio[0], Jogo.mapa.inicio[2])   # a praça, onde o jogo começa
	var livres := range(calcadas.size())
	livres.sort_custom(func(i: int, j: int) -> bool: return _perto(calcadas[i], praca) < _perto(calcadas[j], praca))
	livres = livres.slice(0, 16)     # as calçadas mais perto de onde a gente começa
	livres.shuffle()
	for i in mini(6 if Jogo.leve else 10, livres.size()):
		var pts := PackedVector2Array()
		for q: Array in calcadas[livres[i]]:
			pts.append(Vector2(q[0], q[1]))
		var p := Passante.new()
		p.modelo = modelos[i % modelos.size()]
		p.rota = pts
		p.mundo = mundo
		p.jogador = jogador
		p.avisar = hud.avisar
		p.vel = randf_range(1.0, 1.4)
		p.comecar_em(randi() % pts.size(), 1 if randf() < 0.5 else -1)
		_vivos.add_child(p)


func _perto(calcada: Array, ponto: Vector2) -> float:
	var melhor := INF
	for q: Array in calcada:
		melhor = minf(melhor, ponto.distance_to(Vector2(q[0], q[1])))
	return melhor


func _carro(modelo: String, rota: PackedVector2Array) -> Carro:
	var k := Carro.new()
	k.modelo = modelo
	k.rota = rota
	k.mundo = mundo
	k.jogador = jogador
	k.collision_layer = 4      # camada das pessoas: o raio de mira e a câmera não batem nela
	k.collision_mask = 5       # bate em casa, muro, gente e outro carro
	k.add_to_group("carros")
	return k


## O chefe só aparece depois que a missão dele é aceita.
func _chamar_chefes() -> void:
	if not is_instance_valid(_vivos) or _vivos.is_queued_for_deletion() or not is_instance_valid(jogador):
		return
	for id: String in Jogo.chefes:
		if Jogo.estado(id) != "ativa":    # só durante a missão; vencido, morre de vez
			continue
		var lugares: Array = Jogo.chefes[id].get("lugares", [[Jogo.chefes[id].x, Jogo.chefes[id].z]])
		# um chefe por vez: vencido um, o próximo nasce 3 s depois no ponto seguinte (e aparece no mapa)
		var k := Jogo.feito(id)
		if k >= lugares.size() or _vivos.get_children().any(func(n: Node) -> bool: return str(n.name).begins_with("chefe_%s_" % id)):
			continue
		var nome := "chefe_%s_%d" % [id, k]
		var m := Mob.new()
		m.name = nome
		m.chefe = id
		m.dados = {"nome": Jogo.chefes[id].nome, "jeito": "perigo", "vel": 1.4, "alcance": 0.0, "perigo": Jogo.chefes[id]}
		m.mundo = mundo
		m.jogador = jogador
		m.position = Vector3(lugares[k][0], 0, lugares[k][1])
		m.ao_morrer = func() -> void: get_tree().create_timer(3.0).timeout.connect(_chamar_chefes)
		m.criar_ajudantes = func() -> void:     # os ajudantes só nascem quando o jogador chega perto
			for i in AJUDANTES:
				m.ajudantes.append(_ajudante(m, i))
		_vivos.add_child(m)


## Ajudante: um décimo da vida do chefe, metade do dano e o mesmo golpe, menor.
func _ajudante(dono: Mob, i: int) -> Mob:
	var p: Dictionary = dono.dados.perigo.duplicate()
	p.vida = roundi(float(p.vida) * 0.1)
	p.dano = roundi(float(p.dano) * 0.5)
	p.escala = float(p.escala) * 0.45
	p.alto = float(p.alto) * 0.45 + 0.35
	p.meio = float(p.meio) * 0.45
	p.raio = 1.8
	p.moedas = 5
	var m := Mob.new()
	m.name = "ajudante_%s_%d" % [dono.name, i]
	m.chefe = dono.chefe
	m.servo_de = dono
	m.dados = {"nome": "Ajudante", "jeito": "perigo", "vel": 1.6, "alcance": 0.0, "perigo": p}
	m.mundo = mundo
	m.jogador = jogador
	var a := TAU * i / AJUDANTES + 0.5
	m.position = dono.position + Vector3(cos(a), 0, sin(a)) * 5.0
	_vivos.add_child(m)
	return m


func _guardar() -> void:
	if not Jogo.jogando or not jogador:
		return
	var p := jogador.global_position
	Jogo.d.posicao = [snappedf(p.x, 0.01), snappedf(p.y, 0.01), snappedf(p.z, 0.01)]
	Jogo.salvar()


func _voltar() -> void:
	_guardar()
	Radio.no_carro = false
	Radio.ligar(false)
	Diario.fechou_bem()
	Jogo.jogando = false
	_tela_inicial()
	mundo.alvo = inicio.camera
	for n: Node in [jogador, guia, hud, _vivos]:
		n.queue_free()
	jogador = null
	mundo.atualizar_blocos(99)


func _process(dt: float) -> void:
	if OS.has_feature("mobile") and Jogo.jogando and jogador and not _parado:
		_jogado += dt
		_relogio_diario += dt
		if _relogio_diario > 3.0:
			_relogio_diario = 0.0
			Diario.anotar(jogador.global_position, _jogado)
	_relogio += dt
	if _relogio > 10.0:
		_relogio = 0.0
		_guardar()


func _notification(o: int) -> void:
	if o == NOTIFICATION_WM_GO_BACK_REQUEST and is_instance_valid(hud) and Jogo.jogando: # botão voltar do celular
		if Time.get_ticks_msec() - _voltou < 300: # alguns aparelhos avisam duas vezes
			return
		_voltou = Time.get_ticks_msec()
		if hud.painel:
			hud.fechar()
		else:
			hud.abrir_pausa()
	elif o == NOTIFICATION_WM_CLOSE_REQUEST or o == NOTIFICATION_WM_GO_BACK_REQUEST:
		_guardar()
		Diario.fechou_bem()
		get_tree().quit()
	elif o == NOTIFICATION_APPLICATION_PAUSED:
		_parado = true
		_guardar()
		Diario.fechou_bem()
	elif o == NOTIFICATION_APPLICATION_RESUMED:
		_parado = false
