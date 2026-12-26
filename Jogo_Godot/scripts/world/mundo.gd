class_name Mundo
extends Node3D
## Monta a região a partir de data/: terreno, água, vila, plantas e luz.
## A vila tem o tamanho real. O mapa é dividido em blocos de 40 m; o detalhe só existe perto do jogador.

const BLOCO := 40.0
const ENTRA := 26.0   ## distância do bloco em que entram capim e árvores detalhadas
const SAI := 38.0     ## distância em que o bloco volta a ser simples
const MEDIO := 95.0   ## até aqui a árvore é a simples; depois, só uma copa
const CAPIM := 1500   ## tentativas de capim por bloco

var alvo: Node3D      ## quem o mundo acompanha (jogador ou câmera)
var _h := PackedFloat32Array() ## por ponto: altura, normal x, normal z, nível da água
var _ox: float
var _oz: float
var _nx: int
var _nz: int
var _passo: float
var _bx: int
var _bz: int
var _bytes := PackedByteArray()
var _pintura: Image
var _piso: Image
var _s := Vector3.ZERO ## centro da região da cachoeira
var _malhas: Dictionary = {}
var _blocos: Array[Dictionary] = []
var _mat_folhas: ShaderMaterial
var _mat_capim: ShaderMaterial
var _entra := 12.0 if Jogo.leve else ENTRA
var _sai := 20.0 if Jogo.leve else SAI
var _medio := 72.0 if Jogo.leve else MEDIO
var _paredao: StandardMaterial3D
var _ondas: Texture2D
var _relogio := 0.0


func _ready() -> void:
	var m := Jogo.mapa
	_ox = m.origem[0]
	_oz = m.origem[1]
	_nx = int(m.celulas[0])
	_nz = int(m.celulas[1])
	_passo = m.passo
	_bx = int((_nx - 1) * _passo / BLOCO)
	_bz = int((_nz - 1) * _passo / BLOCO)
	_s = Vector3(m.serra[0], m.serra[1], m.serra[2])
	_ondas = _textura("agua")
	_mat_folhas = _folha(0.018, 1.5, 0.35)
	_mat_capim = _folha(0.22, 1.3, 0.9)
	if not Jogo.mapa.get("mundo_glb", false):   # 26/12: só o mapa antigo usa malhas.bin (170 MB); no GLB ele era lido e não usado
		_bytes = FileAccess.get_file_as_bytes("res://data/malhas.bin")
	_luz()
	if Jogo.mapa.get("mundo_glb", false):   # mapa real do Blender: um GLB só, nas coordenadas do Blender
		_mundo_glb()
		_criar_nuvens()
		_props()
		_plantas()   # mata das trilhas (mundo_glb.py); perto vira árvore completa, longe só copa
	else:
		_terreno()
		_casas()
		_agua()
		_props()
		_plantas()
		_paredes()
	_bytes = PackedByteArray()


## Mundo do GLB exportado do Blender (Vila_Itaitu_3D/exportar_glb.py): o desenho vem inteiro de lá.
## Colisão: "Terreno-colonly" vira chão pelo importador; peças marcadas "chao" (ruas, calçadas, praça, trilhas, pontes)
## ganham colisão exata; "parede" ganha caixa; "tronco" ganha cilindro. A altura e a água para NPC, bicho e nado vêm do terreno.bin.
const GLB := "res://assets/mundo/vila.glb"
const LONGE_PEQUENO := 230.0   ## peça pequena (planta, móvel, poste) some depois desta distância

func _mundo_glb() -> void:
	_h = FileAccess.get_file_as_bytes("res://data/terreno.bin").to_float32_array()
	_pintura = _imagem("pintura")
	_piso = _imagem("piso")
	var cena := (load(GLB) as PackedScene).instantiate() as Node3D
	cena.name = "MundoBlender"
	add_child(cena)
	var conta := {"chao": 0, "parede": 0, "tronco": 0, "terreno": 0}
	var longe := LONGE_PEQUENO * (0.65 if Jogo.leve else 1.0)
	for n: Node in cena.find_children("*", "MeshInstance3D", true, false):
		var m := n as MeshInstance3D
		var marca: String = str((m.get_meta("extras", {}) as Dictionary).get("jogo", "")) if m.has_meta("extras") else ""
		if marca == "" and m.get_parent() and m.get_parent().has_meta("extras"):
			marca = str((m.get_parent().get_meta("extras") as Dictionary).get("jogo", ""))
		var caixa := m.global_transform * m.get_aabb()
		if m.name.begins_with("Terreno"):
			conta.terreno += 1
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_cor_glb(m)
		elif marca == "chao":
			conta.chao += 1        # rua, calçada e trilha pisam no relevo de colisão (sem degrau de meio-fio que trava)
			_piso_glb(m)
		elif marca == "parede":
			m.create_trimesh_collision()   # forma exata: caixa do contorno invadia a rua (parede invisível)
			conta.parede += 1
		elif marca == "tronco" and maxf(caixa.size.x, caixa.size.z) > 1.5:
			m.create_trimesh_collision()   # 23/12: troncos juntados num objeto só viravam UM cilindro gigante (parede invisível na Rua do Cemitério)
			conta.tronco += 1
		elif marca == "tronco":
			var b := _corpo(cena)
			var f := CylinderShape3D.new()
			f.radius = maxf(0.15, minf(caixa.size.x, caixa.size.z) * 0.5)
			f.height = caixa.size.y
			_forma(b, f, caixa.get_center())
			conta.tronco += 1
		# 26/12 Fase B: reboco, tábua e casca. Fica FORA da cadeia if/elif acima: dentro dela tirava a colisão das paredes e troncos (0.10.6 e 0.10.7)
		if not m.name.begins_with("Terreno"):
			_superficie_glb(m, marca == "parede")   # no chão só pega o que o _piso_glb deixou (ponte, deck, meio-fio)
		if caixa.size.length() < 15.0 and marca != "chao":
			m.visibility_range_end = longe
			m.visibility_range_end_margin = 20.0
	for c: Node in cena.find_children("Terreno*", "StaticBody3D", true, false):
		c.queue_free()        # o terreno simplificado do Blender ficava acima da rua em vários pontos
	_chao_glb()
	print("mundo GLB: ", conta)


## Chão de colisão: relevo do Blender medido de cima (inclui ruas, calçadas, praça e trilhas).
## Grade de 4 m no mapa todo e de 1 m na vila (onde a fina existe, a grossa desce 1 m para não aparecer).
func _chao_glb() -> void:
	var f: Dictionary = Jogo.mapa.get("fina", {})
	var fx0: float = f.get("origem", [0, 0])[0]
	var fz0: float = f.get("origem", [0, 0])[1]
	var fn: int = f.get("celulas", [0, 0])[0]
	var fp: float = f.get("passo", 1.0)
	var fim := (fn - 1) * fp
	var dados := FileAccess.get_file_as_bytes("res://data/colisao.bin").to_float32_array()   # feito no guia/mundo_glb.py
	_relevo_colisao("Chao", dados, _nx, _nz, Vector3(_ox + (_nx - 1) * _passo / 2, 0, _oz + (_nz - 1) * _passo / 2), _passo)
	if fn > 0:
		var fina := FileAccess.get_file_as_bytes("res://data/chao_vila.bin").to_float32_array()
		_relevo_colisao("ChaoVila", fina, fn, fn, Vector3(fx0 + fim / 2, 0, fz0 + fim / 2), fp)


func _relevo_colisao(nome: String, dados: PackedFloat32Array, nx: int, nz: int, centro: Vector3, passo: float) -> void:
	var forma := HeightMapShape3D.new()
	forma.map_width = nx
	forma.map_depth = nz
	forma.map_data = dados
	var corpo := StaticBody3D.new()
	corpo.name = nome
	corpo.position = centro
	add_child(corpo)
	_forma(corpo, forma)
	(corpo.get_child(0) as Node3D).scale = Vector3.ONE * passo


## O chão do Blender guarda a cor do uso do solo (MapBiomas) no vértice; o material do glTF passa a usá-la.
## O material do Blender (paralelepípedo de nós) chega ao GLB como cor lisa. Aqui o piso ganha a textura da v7,
## pelo nome do material: rua de pedra, laje da praça e da calçada, cimento e terra.
const PISOS := {
	"Rua de paralelepipedo": ["paralelepipedo", 1.4, Color(1.45, 1.38, 1.26)], "Rua da Palha": ["paralelepipedo", 1.4, Color(1.48, 1.37, 1.2)],   # tom clareado pelas fotos dos pontos 1, 5 e 6 (pedra cinza-bege)   # 26/12: textura da skill pisos-e-paisagismo, 1 quadro = 1,4 m (fiadas de 17,5 cm)
	"Caminho de pedra": ["calcada", 1.8, Color(1.0, 1.0, 1.0)], "Lajes da praca": ["laje", 4.8, Color(1.75, 1.62, 1.45)],
	"Calcada clara": ["laje", 2.4, Color(1.6, 1.55, 1.45)], "Calcada escura": ["laje", 2.4, Color(1.2, 1.15, 1.08)],
	"Cimento do beco": ["laje", 3.0, Color(1.3, 1.3, 1.3)],
	"Terra batida da trilha": ["terra", 5.0, Color(0.68, 0.56, 0.45)],   # estradas vicinais e trilhas (24/12): a de cima ficava laranja demais
	"Terra batida": ["terra", 5.0, Color(1.0, 0.9, 0.8)],
	"Asfalto da estrada": ["terra", 5.0, Color(0.62, 0.52, 0.43)],   # 25/12: estrada das cachoeiras (tertiary do OSM) era cor lisa; vira terra batida como o resto do caminho
	"Asfalto": ["asfalto", 3.0, Color(1.0, 1.0, 1.0)],                 # 25/12: BA-425 sem textura (agente fiscal)
}
var _mat_piso := {}

func _piso_glb(m: MeshInstance3D) -> void:
	if not m.mesh:
		return
	for i in m.mesh.get_surface_count():
		var orig := m.get_active_material(i)
		if not orig:
			continue
		var nome := orig.resource_name
		for chave: String in PISOS:
			if not nome.begins_with(chave):
				continue
			if not _mat_piso.has(chave):
				var d: Array = PISOS[chave]
				var sm := ShaderMaterial.new()
				sm.shader = preload("res://shaders/piso_glb.gdshader")
				sm.set_shader_parameter("textura", load("res://textures/%s.png" % d[0]))
				var rel := "res://textures/%s_relevo.png" % d[0]
				sm.set_shader_parameter("relevo", load(rel) if ResourceLoader.exists(rel) else load("res://textures/calcada_relevo.png"))
				sm.set_shader_parameter("forca_relevo", 1.0 if ResourceLoader.exists(rel) else 0.0)
				sm.set_shader_parameter("mancha", load("res://textures/terra.png"))
				sm.set_shader_parameter("escala", d[1])
				var t: Color = d[2]
				sm.set_shader_parameter("tinta", Vector3(t.r, t.g, t.b))
				_mat_piso[chave] = sm
			m.set_surface_override_material(i, _mat_piso[chave])
			break


## Fase B (26/12): paredes, madeiras e troncos ganham textura (guia/texturas_faseB.py) multiplicada pela cor do material.
const SUPERFICIES := {
	"Parede": ["reboco", 2.0], "Caiado": ["reboco", 2.0],   # "Amarelo da igreja" saiu (26/12): na foto do ponto 1 é pintura lisa de porta e friso
	"Cal da igreja": ["reboco", 2.0], "Branco sujo": ["reboco", 2.0], "Meio-fio caiado": ["reboco", 1.0],
	"Madeira": ["madeira", 1.2], "Deck de madeira": ["madeira", 1.2], "Tabuas": ["madeira", 1.2], "Tora de madeira": ["casca", 1.0],
	"Casca de arvore": ["casca", 1.5],
}
## Peça marcada "parede" pela exportação: o que não é destes materiais vira reboco (as cores "Verde lateral", "Parede 58"... não têm nome comum).
const NAO_REBOCO := ["Amarelo", "Esquadria", "Preto", "Vaso", "Aluminio", "Metal", "Folha", "Flor", "Mercadorias", "Grade", "Palha", "Vidro", "Mural",
	"Pedra", "Tijolo", "Bloco", "Plastico", "Telha", "Interior", "Fundo", "Moldura", "Branco moldura", "Letra"]
var _mat_sup := {}

func _superficie_glb(m: MeshInstance3D, eh_parede := false) -> void:
	if not m.mesh:
		return
	for i in m.mesh.get_surface_count():
		var orig := m.get_active_material(i) as BaseMaterial3D
		if not orig or orig.albedo_texture or orig.vertex_color_use_as_albedo or orig.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
			continue
		var nome := orig.resource_name
		var achou := ""
		for chave: String in SUPERFICIES:
			if nome.begins_with(chave):
				achou = chave
				break
		if achou == "" and eh_parede and not NAO_REBOCO.any(func(k: String) -> bool: return nome.begins_with(k)):
			achou = "Parede"
		if achou != "":
			if not _mat_sup.has(nome):
				var d: Array = SUPERFICIES[achou]
				var sm := ShaderMaterial.new()
				sm.shader = preload("res://shaders/parede_glb.gdshader")
				sm.set_shader_parameter("textura", load("res://textures/%s.png" % d[0]))
				sm.set_shader_parameter("relevo", load("res://textures/%s_relevo.png" % d[0]))
				sm.set_shader_parameter("escala", d[1])
				sm.set_shader_parameter("tinta", orig.albedo_color)
				sm.set_shader_parameter("aspereza", orig.roughness)
				_mat_sup[nome] = sm
			m.set_surface_override_material(i, _mat_sup[nome])


## Fase B (26/12): nuvens. Cartões brancos longe (600 a 900 m), sempre virados para a câmera, que seguem o jogador e
## giram devagar: ele nunca chega nelas e o céu não precisa ser refeito a cada quadro (barato no celular).
var _nuvens: Node3D

func _criar_nuvens() -> void:
	_nuvens = Node3D.new()
	_nuvens.name = "Nuvens"
	add_child(_nuvens)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_texture = load("res://textures/nuvem.png")
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
	mat.disable_fog = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var r := RandomNumberGenerator.new()
	r.seed = 26
	var n := 5 if Jogo.leve else 8
	for i in n:
		var q := MeshInstance3D.new()
		var qm := QuadMesh.new()
		var lado := r.randf_range(170.0, 300.0)
		qm.size = Vector2(lado, lado * 0.5)
		q.mesh = qm
		q.material_override = mat
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var ang := TAU * i / n + r.randf_range(-0.3, 0.3)
		var dist := r.randf_range(600.0, 900.0)
		q.position = Vector3(cos(ang) * dist, r.randf_range(230.0, 330.0), sin(ang) * dist)
		_nuvens.add_child(q)


func _cor_glb(m: MeshInstance3D) -> void:
	if not m.mesh:
		return
	for i in m.mesh.get_surface_count():
		var mat := m.get_active_material(i) as BaseMaterial3D
		if mat and m.mesh.surface_get_format(i) & Mesh.ARRAY_FORMAT_COLOR:
			mat = mat.duplicate() as BaseMaterial3D
			mat.vertex_color_use_as_albedo = true
			mat.albedo_color = Color(2.1, 2.0, 1.8)   # MapBiomas vem em cor linear e escura; clareia como no render do Blender
			m.set_surface_override_material(i, mat)


func _amostra(x: float, z: float, canal: int) -> float:
	var fx := clampf((x - _ox) / _passo, 0.0, _nx - 1.001)
	var fz := clampf((z - _oz) / _passo, 0.0, _nz - 1.001)
	var i := int(fx)
	var j := int(fz)
	fx -= i
	fz -= j
	var k := (j * _nx + i) * 4 + canal
	var a := _h[k]
	var b := _h[k + 4]
	var c := _h[k + _nx * 4]
	var e := _h[k + _nx * 4 + 4]
	if canal == 3 and minf(minf(a, b), minf(c, e)) < -900.0:
		return -999.0
	return lerpf(lerpf(a, b, fx), lerpf(c, e, fx), fz)


## Altura do chão em qualquer ponto do mapa. A praça fica 10 cm acima da rua.
func altura(x: float, z: float) -> float:
	var h := _amostra(x, z, 0)
	var k := _piso.get_width() / ((_nx - 1) * _passo)
	var p := Vector2i(int((x - _ox) * k), int((z - _oz) * k))
	if Rect2i(Vector2i.ZERO, _piso.get_size()).has_point(p) and _piso.get_pixelv(p).g > 0.5:
		h += 0.1
	return h


## Nível da água naquele ponto (-999 onde não há rio nem poço).
func nivel_agua(x: float, z: float) -> float:
	return _amostra(x, z, 3)


func _textura(nome: String) -> Texture2D:
	return load("res://textures/%s.png" % nome)


func _folha(vento: float, brilho: float, para_cima: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/folhas.gdshader")
	m.set_shader_parameter("vento", vento)
	m.set_shader_parameter("brilho", brilho)
	m.set_shader_parameter("para_cima", para_cima)
	return m


# ---------- luz
func _luz() -> void:
	var ceu := ProceduralSkyMaterial.new()
	ceu.sky_top_color = Color("3f8fd0")
	ceu.sky_horizon_color = Color("cfe8f2")
	ceu.ground_horizon_color = Color("cfe8f2")
	ceu.ground_bottom_color = Color("7d9a8a")
	ceu.sky_curve = 0.18
	ceu.sun_angle_max = 12.0
	var env := Environment.new()
	env.sky = Sky.new()
	env.sky.sky_material = ceu
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("f0ece6")
	env.ambient_light_energy = 0.72
	env.fog_enabled = true
	env.fog_light_color = Color("bcdcea")
	env.fog_density = 0.0003
	env.fog_sky_affect = 0.0
	var w := WorldEnvironment.new()
	w.environment = env
	add_child(w)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-46, -118, 0)
	sol.light_color = Color("fff0d2")
	sol.light_energy = 1.0
	sol.shadow_enabled = true
	sol.shadow_blur = 1.2
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL if Jogo.leve else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sol.directional_shadow_max_distance = 24.0 if Jogo.leve else 70.0
	add_child(sol)


# ---------- chão
func _terreno() -> void:
	var bruto := FileAccess.get_file_as_bytes("res://data/terreno.bin")
	_h = bruto.to_float32_array()
	if FileAccess.file_exists("res://data/altura.bin"):     # vila 3D: altura do piso de verdade (rua, praça, chão), para carro, NPC e bichos
		var alt := FileAccess.get_file_as_bytes("res://data/altura.bin").to_float32_array()
		if alt.size() == _h.size() / 4:
			for i in alt.size():
				_h[i * 4] = alt[i]
	_pintura = _imagem("pintura")
	_piso = _imagem("piso")
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/terreno.gdshader")
	mat.set_shader_parameter("relevo", ImageTexture.create_from_image(Image.create_from_data(_nx, _nz, false, Image.FORMAT_RGBAF, bruto)))
	mat.set_shader_parameter("pintura", load("res://textures/pintura.png"))
	mat.set_shader_parameter("piso", load("res://textures/piso.png"))
	mat.set_shader_parameter("origem", Vector2(_ox, _oz))
	mat.set_shader_parameter("tamanho", Vector2(_nx - 1, _nz - 1) * _passo)
	mat.set_shader_parameter("passo", _passo)
	for t: String in ["grama", "terra", "rocha", "areia", "calcada", "calcada_relevo", "laje", "laje_relevo"]:
		mat.set_shader_parameter(t, _textura(t))
	var plano := PlaneMesh.new()
	plano.size = Vector2.ONE * BLOCO
	plano.subdivide_width = int(BLOCO / _passo) - 1
	plano.subdivide_depth = plano.subdivide_width
	plano.material = mat
	var simples := plano.duplicate() as PlaneMesh # longe, o chão usa um quarto dos triângulos
	simples.subdivide_width = int(BLOCO / _passo / 2.0) - 1
	simples.subdivide_depth = simples.subdivide_width
	for bz in _bz:
		for bx in _bx:
			var c := Vector3(_ox + (bx + 0.5) * BLOCO, 0, _oz + (bz + 0.5) * BLOCO)
			var lo := INF
			var hi := -INF
			for j in 6:
				for i in 6:
					var h := altura(c.x + (i - 2.5) * 8.0, c.z + (j - 2.5) * 8.0)
					lo = minf(lo, h)
					hi = maxf(hi, h)
			var mi := MeshInstance3D.new()
			mi.mesh = plano
			mi.position = c
			mi.custom_aabb = AABB(Vector3(-BLOCO / 2, lo - 6, -BLOCO / 2), Vector3(BLOCO, hi - lo + 12, BLOCO))
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)
			if Jogo.leve:
				var longe := mi.duplicate() as MeshInstance3D
				longe.mesh = simples
				longe.visibility_range_begin = 130.0
				mi.visibility_range_end = 130.0
				add_child(longe)
	var serra := ShaderMaterial.new()
	serra.shader = preload("res://shaders/serra.gdshader")
	serra.set_shader_parameter("rocha", _textura("rocha"))
	serra.set_shader_parameter("ruido", _ondas)
	_malha_pronta(Jogo.mapa.malhas.serra, serra).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# O relevo da colisão é guardado dividido pelo passo e ampliado por igual.
	var forma := HeightMapShape3D.new()
	forma.map_width = _nx
	forma.map_depth = _nz
	forma.map_data = FileAccess.get_file_as_bytes("res://data/colisao.bin").to_float32_array()
	var corpo := StaticBody3D.new()
	corpo.name = "Chao"
	corpo.position = Vector3(_ox + (_nx - 1) * _passo / 2, 0, _oz + (_nz - 1) * _passo / 2)
	add_child(corpo)
	_forma(corpo, forma)
	(corpo.get_child(0) as Node3D).scale = Vector3.ONE * _passo


func _imagem(nome: String) -> Image:
	var im: Image = (load("res://textures/%s.png" % nome) as Texture2D).get_image()
	if im.is_compressed():
		im.decompress()
	return im


func _fatia(f: Array) -> PackedByteArray:
	return _bytes.slice(int(f[0]), int(f[1]))


## Malha que o gerador do mapa já deixou pronta em malhas.bin.
func _malha_pronta(d: Dictionary, mat: Material) -> MeshInstance3D:
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = _fatia(d.p).to_vector3_array()
	if d.has("n"):
		arr[Mesh.ARRAY_NORMAL] = _fatia(d.n).to_vector3_array()
	if d.has("u"):
		arr[Mesh.ARRAY_TEX_UV] = _fatia(d.u).to_vector2_array()
	if d.has("c"):
		var b := _fatia(d.c)
		var cores := PackedColorArray()
		cores.resize(floori(b.size() / 4.0))
		for i in cores.size():
			cores[i] = Color8(b[i * 4], b[i * 4 + 1], b[i * 4 + 2], b[i * 4 + 3])
		arr[Mesh.ARRAY_COLOR] = cores
	arr[Mesh.ARRAY_INDEX] = _fatia(d.i).to_int32_array()
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	m.surface_set_material(0, mat)
	var mi := MeshInstance3D.new()
	mi.mesh = m
	add_child(mi)
	return mi


# ---------- vila
func _casas() -> void:
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/casas.gdshader")
	mat.set_shader_parameter("grao", _textura("areia_grao"))
	mat.set_shader_parameter("laje", _textura("laje"))
	mat.set_shader_parameter("laje_relevo", _textura("laje_relevo"))
	if ResourceLoader.exists("res://textures/vila3d_atlas.png"):     # vila 3D: cores e texturas assadas do Blender
		var at := _textura("vila3d_atlas")
		mat.set_shader_parameter("atlas", at)
		mat.set_shader_parameter("atlas_n", Vector2(32.0, float(at.get_height()) / 128.0))
	for d: Dictionary in Jogo.mapa.malhas.casas:
		_malha_pronta(d, mat)
	for d: Dictionary in Jogo.mapa.malhas.colisao:
		var f := ConcavePolygonShape3D.new()
		f.backface_collision = true
		f.set_faces(_fatia(d.p).to_vector3_array())
		var b := StaticBody3D.new()
		add_child(b)
		_forma(b, f)
	for p: Dictionary in Jogo.mapa.placas:
		var l := Label3D.new()
		l.text = p.t
		l.font = preload("res://fonts/nunito-900.woff2")
		l.font_size = 64
		l.pixel_size = 0.0058
		l.modulate = Color("fff6df")
		l.outline_modulate = Color("5a3420")
		l.outline_size = 22
		l.position = Vector3(p.x, p.y, p.z)
		l.rotation.y = deg_to_rad(p.g)
		if p.get("b", false):     # placa solta no mapa: o nome vira para quem olha
			l.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		l.visibility_range_end = 60.0
		add_child(l)


# ---------- água
func _mat_agua(mapa: bool, corrente := Vector2(0, 1)) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/agua.gdshader")
	m.set_shader_parameter("rio", load("res://textures/rio.png"))
	m.set_shader_parameter("ondas", _ondas)
	m.set_shader_parameter("usa_mapa", mapa)
	m.set_shader_parameter("corrente", corrente)
	m.set_shader_parameter("origem", Vector2(_ox, _oz))
	m.set_shader_parameter("celulas", Vector2(_nx, _nz))
	m.set_shader_parameter("passo", _passo)
	m.set_shader_parameter("queda", Vector3(_s.x, _s.z - 91.0, 4.5))
	return m


func _peca_agua(malha: Mesh, pos: Vector3, mat: Material) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = malha
	mi.position = pos
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


func _agua() -> void:
	_malha_pronta(Jogo.mapa.malhas.agua, _mat_agua(true)).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var cima := PlaneMesh.new()
	cima.size = Vector2(11, 40)
	_peca_agua(cima, _s + Vector3(0, 15.22, -115.2), _mat_agua(false))
	var pt: Array = Jogo.mapa.pontos.nascente
	var disco := CylinderMesh.new()
	disco.top_radius = 3.4
	disco.bottom_radius = 3.4
	disco.height = 0.02
	_peca_agua(disco, Vector3(pt[0], Jogo.mapa.nascente_agua, pt[2]), _mat_agua(false, Vector2(0, -0.4)))
	# riacho da nascente até o rio
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	var r: Array = Jogo.mapa.riacho
	for i in r.size():
		var p := Vector3(r[i][0], r[i][1], r[i][2])
		var q: Array = r[mini(i + 1, r.size() - 1)]
		var o: Array = r[maxi(i - 1, 0)]
		var lado := Vector3(q[2] - o[2], 0, -(q[0] - o[0])).normalized() * 1.6
		for s: float in [1.0, -1.0]:
			st.set_normal(Vector3.UP)
			st.add_vertex(p + lado * s)
	_peca_agua(st.commit(), Vector3.ZERO, _mat_agua(false, Vector2(0, -1.2)))
	_cachoeira()


func _cachoeira() -> void:
	var c := instanciar("cenarios/Cachoeira")
	c.scale = Vector3.ONE * 3.6
	c.position = _s + Vector3(0, -0.35, -92)
	add_child(c)
	var cortina := ShaderMaterial.new()
	cortina.shader = preload("res://shaders/cascata.gdshader")
	cortina.set_shader_parameter("ondas", _ondas)
	for m in malhas_de(c):
		_vestir(m)
		if m.name.contains("Lago") or m.name.contains("Espuma"):
			m.visible = false
		elif m.name.contains("Agua"):
			m.material_override = cortina
		elif m.name.contains("Rochas"):
			_colisao_malha(m, c)
	_respingos(true)
	_respingos(false)
	Som.no_lugar(self, "cachoeira", _s + Vector3(0, 4, -90), 11.0, 85.0)
	Som.no_lugar(self, "rio", _s + Vector3(2, 0.5, -18), 4.0, 30.0)
	Som.no_lugar(self, "rio", _s + Vector3(58, 3, 33), 2.5, 20.0)


func _respingos(nevoa: bool) -> void:
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mat.vertex_color_use_as_albedo = true
	mat.albedo_texture = bolinha()
	var q := QuadMesh.new()
	q.size = Vector2.ONE * (3.2 if nevoa else 0.32)
	q.material = mat
	var p := CPUParticles3D.new()
	p.mesh = q
	p.amount = 34 if nevoa else 70
	p.lifetime = 2.6 if nevoa else 0.9
	p.preprocess = 3.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(3.4, 0.2, 0.7)
	p.direction = Vector3(0, 1, 0.7)
	p.spread = 40
	p.gravity = Vector3(0, 0.1, 0.2) if nevoa else Vector3(0, -9, 0)
	p.initial_velocity_min = 0.7 if nevoa else 2.5
	p.initial_velocity_max = 1.7 if nevoa else 5.0
	p.scale_amount_min = 0.7
	p.scale_amount_max = 1.5
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.25, 1.0])
	g.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 0.22 if nevoa else 0.9), Color(1, 1, 1, 0)])
	p.color_ramp = g
	p.position = _s + Vector3(0, 0.3, -90.6)
	add_child(p)


static func bolinha() -> GradientTexture2D:
	var t := GradientTexture2D.new()
	t.gradient = Gradient.new()
	t.gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0)])
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(0.5, 0.0)
	t.width = 64
	t.height = 64
	return t


# ---------- objetos
static func instanciar(m: String) -> Node3D:
	var no := (load("res://assets/%s.glb" % m) as PackedScene).instantiate() as Node3D
	for mi in malhas_de(no):
		_cor_do_vertice(mi.mesh)
	return no


## Os bichos, troncos e pedras são pintados nos vértices; o Godot não liga isso sozinho.
static func _cor_do_vertice(malha: Mesh) -> void:
	for s in malha.get_surface_count():
		var mat := malha.surface_get_material(s) as BaseMaterial3D
		if mat and not mat.albedo_texture and (malha as ArrayMesh).surface_get_format(s) & Mesh.ARRAY_FORMAT_COLOR:
			mat.vertex_color_use_as_albedo = true


static func malhas_de(no: Node) -> Array[MeshInstance3D]:
	var r: Array[MeshInstance3D] = []
	for m: Node in no.find_children("*", "MeshInstance3D", true, false):
		r.append(m as MeshInstance3D)
	return r


func _props() -> void:
	for p: Dictionary in Jogo.mapa.props:
		var no := instanciar(p.m)
		var e: float = p.get("e", 1.0)
		var escala := Vector3(p.get("ex", e), p.get("ey", e), p.get("ez", e))
		no.position = Vector3(p.x, p.y, p.z)
		no.rotation.y = deg_to_rad(p.g)
		no.scale = escala
		add_child(no)
		for m in malhas_de(no):
			_vestir(m)
		match p.c:
			"caixa":
				_colisao_caixa(no, escala)
			"poste":
				_cilindro(no, 0.16, 2.6)
			"tronco":
				_cilindro(no, 0.34 * e, 3.0)
			"malha":
				for m in malhas_de(no):
					if not (m.name.contains("Plantas") or m.name.contains("Escada") or m.name.contains("Corda")):
						_colisao_malha(m, no)
			"ponte":
				_colisao_ponte(no, escala)
		if p.m == "cenarios/Mirante":
			_escada(no, e)
	for n: Dictionary in Jogo.npcs.values():
		if n.get("loja", false):
			_banca(n)


## A banca fica na frente de quem vende, virada para o freguês.
func _banca(n: Dictionary) -> void:
	var b := instanciar("vila/Banca")
	b.rotation.y = deg_to_rad(n.g)
	var p := Vector3(n.x, 0, n.z) + b.basis.z * 0.75
	b.position = Vector3(p.x, altura(p.x, p.z), p.z)
	add_child(b)
	var f := BoxShape3D.new()
	f.size = Vector3(2.3, 0.95, 0.9)
	_forma(_corpo(b), f, Vector3(0, 0.475, 0))


## Folhas usam o material com vento; o resto fica como veio do Blender.
func _vestir(m: MeshInstance3D) -> void:
	for s in m.mesh.get_surface_count():
		var mat := m.mesh.surface_get_material(s)
		if mat and mat.resource_name.begins_with("folhas"):
			m.set_surface_override_material(s, _mat_folhas)


func _corpo(no: Node3D) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.transform = Transform3D(Basis(Vector3.UP, no.rotation.y), no.position)
	add_child(b)
	return b


func _forma(b: Node3D, f: Shape3D, pos := Vector3.ZERO, giro := Vector3.ZERO) -> void:
	var c := CollisionShape3D.new()
	c.shape = f
	c.position = pos
	c.rotation = giro
	b.add_child(c)


func _cilindro(no: Node3D, r: float, h: float) -> void:
	var f := CylinderShape3D.new()
	f.radius = r
	f.height = h
	_forma(_corpo(no), f, Vector3(0, h / 2, 0))


func _colisao_caixa(no: Node3D, escala: Vector3) -> void:
	var total := AABB()
	var parede := AABB()
	for m in malhas_de(no):
		var a := m.transform * m.get_aabb()
		total = a if total.size == Vector3.ZERO else total.merge(a)
		if m.name.contains("Paredes"):
			parede = a
	var usa := parede if parede.size != Vector3.ZERO else total
	var f := BoxShape3D.new()
	f.size = usa.size * escala
	_forma(_corpo(no), f, usa.get_center() * escala)


func _colisao_malha(m: MeshInstance3D, dono: Node3D) -> void:
	var faces := m.mesh.get_faces()
	var t := Transform3D(Basis.from_scale(dono.scale), Vector3.ZERO) * m.transform
	for i in faces.size():
		faces[i] = t * faces[i]
	var f := ConcavePolygonShape3D.new()
	f.backface_collision = true
	f.set_faces(faces)
	_forma(_corpo(dono), f)


## Altura do piso da ponte no modelo, para um ponto x ao longo dela.
static func _piso_ponte(x: float) -> float:
	var a := absf(x)
	return 0.99 - 0.58 * pow(a / 1.92, 2.0) if a <= 1.92 else 0.41 - (a - 1.92) * 0.75


## Piso liso em arco (as tábuas têm frestas) e dois corrimãos.
func _colisao_ponte(no: Node3D, e: Vector3) -> void:
	var t := PackedVector3Array()
	for i in 28:
		var a := lerpf(-2.6, 2.6, i / 28.0)
		var b := lerpf(-2.6, 2.6, (i + 1) / 28.0)
		var q: Array[Vector3] = [Vector3(a, _piso_ponte(a), -0.7) * e, Vector3(b, _piso_ponte(b), -0.7) * e, Vector3(b, _piso_ponte(b), 0.7) * e, Vector3(a, _piso_ponte(a), 0.7) * e]
		t.append_array([q[0], q[1], q[2], q[0], q[2], q[3]])
	var f := ConcavePolygonShape3D.new()
	f.backface_collision = true
	f.set_faces(t)
	var corpo := _corpo(no)
	_forma(corpo, f)
	for s: float in [-1.0, 1.0]:
		var c := BoxShape3D.new()
		c.size = Vector3(3.84, 1.9, 0.08) * e
		_forma(corpo, c, Vector3(0, 0.95, 0.74 * s) * e)


func _escada(no: Node3D, e: float) -> void:
	var a := Area3D.new()
	a.name = "Escada"
	a.add_to_group("escada")
	a.collision_layer = 0
	a.collision_mask = 2
	a.transform = Transform3D(Basis(Vector3.UP, no.rotation.y), no.position)
	var f := BoxShape3D.new()
	f.size = Vector3(0.75, 3.4, 1.0) * e
	_forma(a, f, Vector3(0, 1.45, 1.35) * e)
	a.set_meta("piso", a.transform * (Vector3(0, 3.6, 0.2) * e))  # acima do piso de madeira, dentro da torre
	a.set_meta("degrau", a.transform * (Vector3(0, 0, 1.4) * e)) # em cima da escada
	add_child(a)


## Limite do mapa: paredes invisíveis a 8 m da borda.
func _paredes() -> void:
	var b := StaticBody3D.new()
	var w := (_nx - 1) * _passo
	var d := (_nz - 1) * _passo
	for s: float in [-1.0, 1.0]:
		var f := BoxShape3D.new()
		f.size = Vector3(2, 400, d)
		_forma(b, f, Vector3(_ox + w / 2 + s * (w / 2 - 8), 100, _oz + d / 2))
		f = BoxShape3D.new()
		f.size = Vector3(w, 400, 2)
		_forma(b, f, Vector3(_ox + w / 2, 100, _oz + d / 2 + s * (d / 2 - 8)))
	add_child(b)


# ---------- plantas por bloco
func _partes(tipo: String) -> Array:
	if tipo.begins_with("copa"):
		_copa(int(tipo.right(1)))
	elif not _malhas.has(tipo):
		var r: Array[Mesh] = []
		var no := instanciar(tipo)
		for m in malhas_de(no):
			r.append(m.mesh)
		no.free()
		_malhas[tipo] = r
	return _malhas[tipo]


func _plantas() -> void:
	for k in _bx * _bz:
		_blocos.append({"centro": Vector2(_ox + (k % _bx + 0.5) * BLOCO, _oz + (floori(k / float(_bx)) + 0.5) * BLOCO), "itens": {}, "fixos": null, "longe": null, "perto": null, "nivel": 0})
	var plantas: Dictionary = Jogo.mapa.plantas
	for tipo: String in plantas:
		for p: Array in plantas[tipo]:
			var bx := clampi(int((p[0] - _ox) / BLOCO), 0, _bx - 1)
			var bz := clampi(int((p[2] - _oz) / BLOCO), 0, _bz - 1)
			var itens: Dictionary = _blocos[bz * _bx + bx].itens
			if not itens.has(tipo):
				itens[tipo] = []
			var escala: float = p[4]
			var giro: float = p[3]
			itens[tipo].append(Transform3D(Basis(Vector3.UP, giro).scaled(Vector3.ONE * escala), Vector3(p[0], p[1], p[2])))
	for b in _blocos:
		_fixos(b)


## Árvore vista de longe: duas bolas achatadas e um tronco, pintados no vértice.
func _copa(v: int) -> ArrayMesh:
	var nome := "copa%d" % v
	if _malhas.has(nome):
		return _malhas[nome][0]
	var k: float = [1.0, 0.82, 1.15][v]
	var escura: Color = [Color("2f5c1f"), Color("43631f"), Color("27552b")][v]
	var clara: Color = [Color("4f8229"), Color("66842f"), Color("3d7433")][v]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for b: Array in [[Vector3(0, 2.65 * k, 0), Vector3(1.75, 0.62, 1.6)], [Vector3(0.1, 3.15 * k, 0), Vector3(1.1, 0.68, 1.05)]]:
		_bola(st, b[0], b[1], escura, clara, 2.2 * k, 3.7 * k)
	_bola(st, Vector3(0, 1.1 * k, 0), Vector3(0.17, 1.4 * k, 0.17), Color("6b4426"), Color("7a5030"), 0.0, 3.0)
	var m := st.commit()
	m.surface_set_material(0, _mat_folhas)
	_malhas[nome] = [m]
	return m


func _bola(st: SurfaceTool, c: Vector3, r: Vector3, escura: Color, clara: Color, y0: float, y1: float) -> void:
	const NA := 7
	const NB := 3
	for j in NB:
		for i in NA:
			var q: Array[Vector3] = []
			for e: Array in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]:
				var a: float = e[0] * TAU / NA
				var b: float = e[1] * PI / NB
				q.append(Vector3(cos(a) * sin(b), cos(b), sin(a) * sin(b)))
			for n: int in [0, 1, 2, 0, 2, 3]:
				var p := c + q[n] * r
				st.set_normal((q[n] / r).normalized())
				st.set_color(escura.lerp(clara, clampf((p.y - y0) / (y1 - y0), 0, 1)))
				st.add_vertex(p)


## Parte do bloco que fica sempre: árvores simples, pedras, arbustos e as colisões.
func _fixos(b: Dictionary) -> void:
	if b.itens.is_empty():
		return
	var fixos := Node3D.new()
	var longe := Node3D.new()
	var corpo := StaticBody3D.new()
	add_child(fixos)
	add_child(longe)
	add_child(corpo)
	b.longe = longe
	for tipo: String in b.itens:
		var ts: Array = b.itens[tipo]
		if tipo.contains("Arvore"):
			_grupo(longe, "copa%d" % "ABC".find(tipo.right(1)), ts, 480.0 if Jogo.leve else 0.0)
			for t: Transform3D in ts:
				_tronco(corpo, t, 0.2, 2.6)
		elif tipo.contains("Cacto"):
			_grupo(fixos, tipo, ts, 190.0)
			for t: Transform3D in ts:
				_tronco(corpo, t, 0.24, 2.8)
		elif tipo == "paredao/Pedra":
			for k in 3:
				var parte: Array = []
				for i in range(k, ts.size(), 3):
					var t: Transform3D = ts[i]
					var s := t.basis.get_scale().x
					_esfera(corpo, t.origin + Vector3(0, 0.28 * s, 0), 0.42 * s)
					t.basis = t.basis * Basis(Vector3(1, 0, 0.4).normalized(), (i % 5 - 2) * 0.16) * Basis.from_scale(Vector3(0.9, 1.45, 0.9))
					parte.append(t)
				if parte:
					_grupo(fixos, "natureza/Pedra_" + "ABC"[k], parte, 0.0, _mat_paredao())
		elif tipo.contains("Pedra"):
			_grupo(fixos, tipo, ts, 150.0)
			for t: Transform3D in ts:
				_esfera(corpo, t * Vector3(0, 0.2, 0), 0.44 * t.basis.get_scale().x)
		elif tipo.contains("Arbusto"):
			_grupo(fixos, tipo, ts, 60.0)


func _mat_paredao() -> Material:
	if not _paredao:
		_paredao = ((_partes("natureza/Pedra_A")[0] as Mesh).surface_get_material(0) as StandardMaterial3D).duplicate()
		_paredao.albedo_color = Color(0.86, 0.66, 0.50)
	return _paredao


func _tronco(b: StaticBody3D, t: Transform3D, r: float, h: float) -> void:
	var s := t.basis.get_scale().x
	var f := CylinderShape3D.new()
	f.radius = r * s
	f.height = h * s
	_forma(b, f, t.origin + Vector3(0, h * s / 2, 0))


func _esfera(b: StaticBody3D, p: Vector3, r: float) -> void:
	var f := SphereShape3D.new()
	f.radius = r
	_forma(b, f, p)


func _grupo(pai: Node3D, tipo: String, ts: Array, alcance := 0.0, mat: Material = null) -> void:
	var miudo := tipo.contains("Capim") or tipo.contains("Samambaia") or tipo.contains("Flor")
	for malha: Mesh in _partes(tipo):
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = malha
		mm.instance_count = ts.size()
		for i in ts.size():
			mm.set_instance_transform(i, ts[i])
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		if mat:
			mi.material_override = mat
		elif malha.surface_get_material(0).resource_name.begins_with("folhas"):
			mi.material_override = _mat_capim if miudo else _mat_folhas
		if miudo:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if alcance > 0.0:
			mi.visibility_range_end = alcance * (0.5 if Jogo.leve else 1.0)
		pai.add_child(mi)


func _process(dt: float) -> void:
	if _nuvens and alvo:
		_nuvens.position = Vector3(alvo.global_position.x, 0.0, alvo.global_position.z)
		_nuvens.rotation.y += dt * 0.004
	_relogio -= dt
	if _relogio > 0.0 or not alvo:
		return
	_relogio = 0.12
	atualizar_blocos(1)


## Troca o detalhe dos blocos conforme a distância (no máximo "limite" por vez).
## Nível 0: só copas. Nível 1: árvores simples. Nível 2: árvores completas, capim e flores.
func atualizar_blocos(limite: int) -> void:
	var p := Vector2(alvo.global_position.x, alvo.global_position.z)
	for b in _blocos:
		var q: Vector2 = (p - b.centro).abs() - Vector2.ONE * BLOCO / 2.0
		var dist := q.max(Vector2.ZERO).length()
		var nivel: int = b.nivel
		if dist < _entra:
			nivel = 2
		elif dist > _sai and dist < _medio or nivel == 2 and dist > _sai:
			nivel = 1
		elif dist > _medio + 12.0:
			nivel = 0
		if nivel == b.nivel:
			continue
		if b.perto:
			b.perto.queue_free()
			b.perto = null
		if b.longe:
			b.longe.visible = nivel == 0
		b.nivel = nivel
		if nivel > 0:
			b.perto = Node3D.new()
			add_child(b.perto)
			for tipo: String in b.itens:
				if tipo.contains("Arvore"):
					_grupo(b.perto, tipo if nivel == 2 and not Jogo.leve else tipo + "_Longe", b.itens[tipo])
				elif nivel == 2 and (tipo.contains("Samambaia") or tipo.contains("Flor")):
					_grupo(b.perto, tipo, b.itens[tipo])
			if nivel == 2:
				_capim(b)
		limite -= 1
		if limite <= 0:
			return


## Capim sorteado na hora (sempre igual para o mesmo bloco), só onde o chão é grama.
func _capim(b: Dictionary) -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = hash(b.centro)
	var ts: Array = []
	var px := _pintura.get_width() / ((_nx - 1) * _passo)
	for i in (CAPIM / 3 if Jogo.leve else CAPIM):
		var x: float = b.centro.x + sorte.randf_range(-0.5, 0.5) * BLOCO
		var z: float = b.centro.y + sorte.randf_range(-0.5, 0.5) * BLOCO
		var tam := sorte.randf_range(0.6, 1.35)
		var giro := sorte.randf_range(0.0, TAU)
		var u := clampi(int((x - _ox) * px), 0, _pintura.get_width() - 1)
		var v := clampi(int((z - _oz) * px), 0, _pintura.get_height() - 1)
		var c := _pintura.get_pixel(u, v)
		var d := _piso.get_pixel(u, v)
		if c.r + c.g + c.b > 0.3 or d.r + d.g + d.b > 0.15:
			continue
		ts.append(Transform3D(Basis(Vector3.UP, giro).scaled(Vector3.ONE * tam), Vector3(x, altura(x, z) - 0.03, z)))
	if ts:
		_grupo(b.perto, "natureza/Capim", ts)


## Rua de pedra ou praça (muda o som do passo; bicho do mato não entra).
func tem_calcamento(x: float, z: float) -> bool:
	var k := _piso.get_width() / ((_nx - 1) * _passo)
	var p := Vector2i(int((x - _ox) * k), int((z - _oz) * k))
	if not Rect2i(Vector2i.ZERO, _piso.get_size()).has_point(p):
		return false
	var c := _piso.get_pixelv(p)
	return c.r + c.g + c.b > 0.5
