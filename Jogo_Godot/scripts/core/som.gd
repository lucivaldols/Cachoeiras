extends Node
## Toca os sons de audio/. Se um arquivo não existir, o jogo continua sem ele.

var _ambiente: AudioStreamPlayer
var _prontos: Dictionary = {}


const CANAIS := {"musica": "Música", "efeitos": "Efeitos", "ambiente": "Ambiente"}   ## volume que a pessoa regula na Pausa


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for c: String in CANAIS:      # um canal de mistura para cada barra de volume
		if AudioServer.get_bus_index(c) < 0:
			AudioServer.add_bus()
			var i := AudioServer.bus_count - 1
			AudioServer.set_bus_name(i, c)
			AudioServer.set_bus_send(i, "Master")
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
