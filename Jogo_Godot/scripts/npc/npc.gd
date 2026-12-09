class_name Npc
extends StaticBody3D
## Pessoa da vila: vira para o jogador, acena, mostra "!" quando tem missão e abre a conversa.

signal quer_conversar(npc: Npc)

const ALTO := 2.9 ## altura do "!"

var id := ""
var dados: Dictionary
var modelo := ""
var alcance := 3.4
var meio := 1.3
var jogador: Jogador
var boneco: Boneco
var _giro := 0.0
var _acenou := false
var _marca: Label3D


static func criar(id_: String, personagem_do_jogador: String) -> Npc:
	var n := Npc.new()
	n.id = id_
	n.dados = Jogo.npcs[id_]
	n.modelo = n.dados.reserva if n.dados.modelo == personagem_do_jogador else n.dados.modelo
	return n


func _ready() -> void:
	collision_layer = 4
	collision_mask = 0
	add_to_group("interativo")
	boneco = Boneco.criar("personagens/" + modelo)
	add_child(boneco)
	boneco.tocar("Parado")
	_giro = deg_to_rad(dados.g)
	boneco.rotation.y = _giro
	var c := CollisionShape3D.new()
	var f := CapsuleShape3D.new()
	f.radius = 0.35
	f.height = 1.8
	c.shape = f
	c.position.y = 0.9
	add_child(c)
	_letreiro(dados.nome, 2.15, 40, Color("fff6df")).visibility_range_begin = 2.2
	if dados.get("loja", false):
		_letreiro("Loja", 2.42, 46, Color("8ff0a0"))
	_marca = _letreiro("!", ALTO, 130, Color("ffd23f"))
	Jogo.mudou.connect(_atualizar)
	_atualizar()


func _letreiro(texto: String, y: float, tamanho: int, cor: Color) -> Label3D:
	var l := Label3D.new()
	l.text = texto
	l.font = preload("res://fonts/nunito-900.woff2")
	l.font_size = tamanho
	l.pixel_size = 0.005
	l.outline_size = int(tamanho * 0.3)
	l.outline_modulate = Color("17333a")
	l.modulate = cor
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.position.y = y
	l.visibility_range_end = 45.0
	add_child(l)
	return l


func _atualizar() -> void:
	_marca.visible = not Jogo.oferta_de(id).is_empty()


func pode_interagir() -> bool:
	return visible


func acao() -> String:
	return "Conversar com " + str(dados.nome)


func interagir(_quem: Jogador) -> void:
	quer_conversar.emit(self)


func _physics_process(dt: float) -> void:
	if not jogador:
		return
	var d := jogador.global_position - global_position
	var longe := d.length()
	boneco.visible = longe < 80.0
	if not boneco.visible:
		return
	_marca.position.y = ALTO + sin(Time.get_ticks_msec() * 0.004) * 0.07
	var rumo := atan2(d.x, d.z) if longe < 6.0 else _giro
	boneco.rotation.y = lerp_angle(boneco.rotation.y, rumo, 1.0 - exp(-5.0 * dt))
	if longe < 7.0 and not _acenou and Jogo.jogando:
		_acenou = true
		boneco.gesto("Acenar")
	elif longe > 25.0:
		_acenou = false
	boneco.tocar("Parado")
