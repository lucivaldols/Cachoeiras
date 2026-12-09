extends Node3D
# fotos do mundo: pos -> alvo
var V=[["vista",[300,135,175],[20,10,-40]],["degrau",[146.5,41.0,52],[150,39.6,60]],["lateral",[171,42.4,50],[169,42,80]],["praca",[150,46,22],[168,41,75]],["igreja",[139,42.6,89],[161,44,87]],["casario",[150,42,84],[137,41,20]],["cultura",[146,41.8,104],[150,41,132]],["palha",[34,48.5,97],[62,46.5,86]],["sede",[170,60,150],[130,42,20]],["aereo",[260,170,260],[40,40,-60]],["cemit",[-200,60,-85],[-330,64,-240]],["trilha",[-349,66.2,-282],[-344,64.5,-304]],["ponte",[-348,66.5,-318],[-338,63,-332]],["nasc",[-290,68,-270],[-282,65,-277]],["cach",[-329,66,-375],[-341,68,-404]],["alto",[-396,78,-310],[-340,68,-392]]]
func _ready():
	var t=Time.get_ticks_msec(); var m=Mundo.new(); add_child(m); print("mundo ms ",Time.get_ticks_msec()-t)
	var c=Camera3D.new(); c.far=2600; c.fov=65; add_child(c); c.current=true; m.alvo=c
	for a in Array(OS.get_cmdline_user_args()).filter(func(a): return a != "leve"): V=V.filter(func(x): return x[0] in a.split(","))
	for v in V:
		c.position=Vector3(v[1][0],v[1][1],v[1][2]); c.look_at(Vector3(v[2][0],v[2][1],v[2][2])); m.atualizar_blocos(99)
		for i in 12: await get_tree().process_frame
		var rs=RenderingServer; print(v[0]," tri ",rs.get_rendering_info(rs.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)," draws ",rs.get_rendering_info(rs.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		get_viewport().get_texture().get_image().save_png("user://%s.png"%v[0])
	get_tree().quit()
