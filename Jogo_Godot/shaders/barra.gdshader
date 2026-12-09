shader_type spatial;
render_mode unshaded, depth_test_disabled, shadows_disabled, fog_disabled;
// Barra em cima do bicho bravo, sempre de frente para a câmera.
uniform float cheio = 1.0;

void vertex() {
	VERTEX *= clamp(length(MODEL_MATRIX[3].xyz - INV_VIEW_MATRIX[3].xyz) / 5.0, 0.15, 2.0); // de perto não cresce na tela
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}

void fragment() {
	vec2 borda = step(vec2(0.02, 0.18), UV) * step(UV, vec2(0.98, 0.82));
	vec3 cor = mix(vec3(0.18, 0.06, 0.05), vec3(0.95, 0.28, 0.12), step(UV.x, 0.02 + 0.96 * cheio));
	ALBEDO = mix(vec3(0.02, 0.05, 0.05), cor, borda.x * borda.y);
	ALPHA = 0.95;
}
