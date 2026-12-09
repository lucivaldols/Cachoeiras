class_name Efeito
## Efeitos rápidos de luta: número que sobe, onda, bolha e círculo de aviso no chão.


static func _cor(cor: Color, alfa: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = Color(cor, alfa)
	return m


static func numero(pai: Node, onde: Vector3, texto: String, cor: Color) -> void:
	var l := Label3D.new()
	l.text = texto
	l.font = preload("res://fonts/nunito-900.woff2")
	l.font_size = 72
	l.pixel_size = 0.006
	l.outline_size = 20
	l.outline_modulate = Color("17231f")
	l.modulate = cor
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	pai.add_child(l)
	l.global_position = onde + Vector3(randf_range(-0.3, 0.3), 0, 0)
	var t := l.create_tween()
	t.tween_property(l, "position:y", l.position.y + 0.9, 0.9).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	t.parallel().tween_property(l, "modulate:a", 0.0, 0.3).set_delay(0.6)
	t.parallel().tween_property(l, "outline_modulate:a", 0.0, 0.3).set_delay(0.6)
	t.tween_callback(l.queue_free)


## Parede baixa em círculo: aparece bem mesmo em chão torto.
static func _anel(pai: Node, onde: Vector3, raio: float, alto: float, cor: Color, alfa: float) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = raio
	c.bottom_radius = raio
	c.height = alto
	c.cap_top = false
	c.cap_bottom = false
	c.radial_segments = 40
	c.rings = 1
	c.material = _cor(cor, alfa)
	n.mesh = c
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pai.add_child(n)
	n.global_position = onde + Vector3.UP * alto * 0.2
	return n


static func onda(pai: Node, onde: Vector3, raio: float, cor: Color) -> void:
	var n := _anel(pai, onde, raio, 1.2, cor, 0.6)
	n.scale = Vector3(0.1, 1, 0.1)
	var t := n.create_tween()
	t.tween_property(n, "scale", Vector3(1, 0.5, 1), 0.45).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	t.parallel().tween_property((n.mesh as CylinderMesh).material, "albedo_color:a", 0.0, 0.25).set_delay(0.2)
	t.tween_callback(n.queue_free)


## Círculo vermelho: quem estiver dentro quando o amarelo chegar na borda leva o golpe.
static func alerta(pai: Node, onde: Vector3, raio: float, tempo: float) -> void:
	var fora := _anel(pai, onde, raio, 0.9, Color("ff3b25"), 0.55)
	var dentro := _anel(fora, onde, raio, 0.5, Color("ffb02e"), 0.7)
	dentro.scale = Vector3(0.05, 1, 0.05)
	var t := fora.create_tween()
	t.tween_property(dentro, "scale", Vector3.ONE, tempo)
	t.tween_callback(fora.queue_free)


static func limite(pai: Node3D, raio: float) -> MeshInstance3D:
	var n := _anel(pai, pai.global_position, raio, 0.45, Color("ffd23f"), 0.5)
	n.visible = false
	return n


static func bolha() -> MeshInstance3D:
	var n := MeshInstance3D.new()
	var e := SphereMesh.new()
	e.radius = 1.15
	e.height = 2.5
	e.radial_segments = 24
	e.rings = 12
	var m := _cor(Color("6ff0b4"), 0.22)
	m.cull_mode = BaseMaterial3D.CULL_BACK
	e.material = m
	n.mesh = e
	n.position.y = 1.0
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n
