extends Node3D
# quem gasta triangulos na cena do casario
func _ready():
	var m=Mundo.new(); add_child(m); var c=Camera3D.new(); c.far=2600; c.fov=65; add_child(c); c.current=true; m.alvo=c
	c.position=Vector3(150,42,84); c.look_at(Vector3(137,41,20)); m.atualizar_blocos(99)
	var T={}
	for k in m.find_children("*","GeometryInstance3D",true,false):
		var n="terreno"; var q=1; var me=null
		if k is MultiMeshInstance3D: me=k.multimesh.mesh; q=k.multimesh.instance_count; n="mm "+str(me.get_faces().size()/3)
		elif k is MeshInstance3D: me=k.mesh; n="plano" if me is PlaneMesh else "malha "+str(k.get_parent().name).left(9)
		if me: T[n]=T.get(n,0)+me.get_faces().size()/3*q
	for n in T: if T[n]>20000: print(n," ",T[n])
	var rs=RenderingServer
	for tipo in ["tudo","sem sombra","sem mm","sem casas"]:
		if tipo=="sem sombra": for l in m.find_children("*","DirectionalLight3D",true,false): l.shadow_enabled=false
		if tipo=="sem mm": for k in m.find_children("*","MultiMeshInstance3D",true,false): k.visible=false
		for i in 60: await get_tree().process_frame
		print(tipo," ",rs.get_rendering_info(rs.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)," draws ",rs.get_rendering_info(rs.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)," fps ",Engine.get_frames_per_second())
	get_tree().quit()
