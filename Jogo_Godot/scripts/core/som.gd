extends Node
## Toca os sons de audio/. Se um arquivo não existir, o jogo continua sem ele.

var _ambiente: AudioStreamPlayer
var _voz: AudioStreamPlayer
var _abafo: Tween
var _prontos: Dictionary = {}


const CANAIS := {"musica": "Música", "efeitos": "Efeitos", "ambiente": "Ambiente", "voz": "Vozes"}   ## volume que a pessoa regula na Pausa


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for c: String in CANAIS:      # um canal de mistura para cada barra de volume
		if AudioServer.get_bus_index(c) < 0:
			AudioServer.add_bus()
			var i := AudioServer.bus_count - 1
			AudioServer.set_bus_name(i, c)
			AudioServer.set_bus_send(i, "Master")
			if c != "voz":    # música, rádio e ambiente baixam enquanto alguém fala
				AudioServer.add_bus_effect(i, AudioEffectAmplify.new())
	_voz = AudioStreamPlayer.new()
	_voz.bus = "voz"
	_voz.finished.connect(_abaixar.bind(false))
	add_child(_voz)
	_ambiente = AudioStreamPlayer.new()
	_ambiente.bus = "ambiente"
	_ambiente.volume_db = -14
	_ambiente.stream = _ler("mata", true)
	add_child(_ambiente)


func _ler(nome: String, repete := false) -> AudioStream:
	if not _prontos.has(nome):
		var c := "res://audio/%s.wav" % nome
		var s: AudioStreamWAV = load(c) if ResourceLoader.exists(c) else null
		if s and repete:
			s.loop_mode = AudioStreamWAV.LOOP_FORWARD
			s.loop_end = int(s.get_length() * s.mix_rate)
		_prontos[nome] = s
	return _prontos[nome]


func comecar() -> void:
	if _ambiente.stream:
		_ambiente.play()


func ligar(sim: bool) -> void:
	AudioServer.set_bus_mute(0, not sim)


## v de 0 a 1; 0 deixa o canal mudo.
func volume(canal: String, v: float) -> void:
	var i := AudioServer.get_bus_index(canal)
	if i >= 0:
		AudioServer.set_bus_volume_db(i, linear_to_db(maxf(v, 0.001)))
		AudioServer.set_bus_mute(i, v <= 0.01)


func aplicar(volumes: Dictionary) -> void:
	for c: String in CANAIS:
		volume(c, float(volumes.get(c, 1.0)))


func tocar(nome: String, db := -6.0, variar := 0.0) -> void:
	var s := _ler(nome)
	if not s:
		return
	var p := AudioStreamPlayer.new()
	p.stream = s
	p.bus = "efeitos"
	p.volume_db = db
	p.pitch_scale = 1.0 + randf_range(-variar, variar)
	p.finished.connect(p.queue_free)
	add_child(p)
	p.play()


func no_lugar(pai: Node3D, nome: String, pos: Vector3, tamanho: float, alcance: float) -> void:
	var s := _ler(nome, true)
	if not s:
		return
	var p := AudioStreamPlayer3D.new()
	p.stream = s
	p.position = pos
	p.bus = "ambiente"
	p.unit_size = tamanho
	p.max_distance = alcance
	p.autoplay = true
	pai.add_child(p)


# ---------- vozes: audio/voz/<quem>/<md5 do texto>.ogg (feitas por guia/vozes.py)
## Fala o texto com a voz de quem (id do personagem da vila ou modelo do jogador). Sem arquivo, fica só o texto.
## Devolve quantos segundos a fala dura (0 se não houver áudio).
func falar(quem: String, texto: String) -> float:
	var c := "res://audio/voz/%s/%s.ogg" % [quem, texto.md5_text()]
	if not ResourceLoader.exists(c):
		return 0.0
	_voz.stream = load(c)
	_voz.play()
	_abaixar(true)
	return _voz.stream.get_length()


func calar() -> void:
	if _voz.playing:
		_voz.stop()
		_abaixar(false)


func falando() -> bool:
	return _voz.playing


func _abaixar(sim: bool) -> void:
	if _abafo:
		_abafo.kill()
	_abafo = create_tween()
	_abafo.set_parallel(true)
	for c: String in ["musica", "ambiente"]:
		var i := AudioServer.get_bus_index(c)
		if i >= 0 and AudioServer.get_bus_effect_count(i) > 0:
			var a: AudioEffectAmplify = AudioServer.get_bus_effect(i, 0)
			_abafo.tween_property(a, "volume_db", -10.0 if sim else 0.0, 0.25 if sim else 0.8)
