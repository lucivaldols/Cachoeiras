class_name Diario
## Anota a cada poucos segundos onde o jogo está. Se ele fechar sozinho, a anotação sobra
## e a tela inicial mostra o que aconteceu. Fica só no aparelho; nada é enviado.

const ARQUIVO := "user://diario.txt"


static func anotar(p: Vector3, segundos: float) -> void:
	var f := FileAccess.open(ARQUIVO, FileAccess.WRITE)
	if not f:
		return
	f.store_string("Lugar %d, %d   •   %d min de jogo   •   %d quadros/s
Memória de vídeo: %d MB
%s   •   %s   •   Android/versão %s" % [
		p.x, p.z, segundos / 60.0, Engine.get_frames_per_second(),
		int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0),
		OS.get_model_name(), RenderingServer.get_video_adapter_name(), OS.get_version()])


static func fechou_bem() -> void:
	if FileAccess.file_exists(ARQUIVO):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(ARQUIVO))


static func ultimo() -> String:
	return FileAccess.get_file_as_string(ARQUIVO) if FileAccess.file_exists(ARQUIVO) else ""
