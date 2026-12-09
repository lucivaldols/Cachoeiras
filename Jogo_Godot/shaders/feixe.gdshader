shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Feixe de luz que marca o lugar da missão; some para cima.
void fragment() {
	ALBEDO = vec3(1.0, 0.80, 0.25);
	ALPHA = pow(UV.y * 2.0 > 1.0 ? 1.0 : UV.y * 2.0, 1.6) * (0.30 + 0.08 * sin(TIME * 2.5));
}
