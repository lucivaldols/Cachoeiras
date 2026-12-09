shader_type spatial;
render_mode cull_disabled;
// Cortina da cachoeira: riscos brancos descendo.
uniform sampler2D ondas : repeat_enable, filter_linear_mipmap;
uniform float alto = 4.2;
varying vec3 l;
void vertex() {
	l = VERTEX;
}
void fragment() {
	float a = texture(ondas, vec2(l.x * 0.55, l.y * 0.07 + TIME * 0.36)).r;
	float b = texture(ondas, vec2(l.x * 1.4 + 0.3, l.y * 0.13 + TIME * 0.64)).g;
	float k = smoothstep(0.42, 0.72, a * 0.55 + b * 0.5);
	k = max(k, (1.0 - smoothstep(0.1, 1.1, l.y)) * 0.9);
	k = max(k, smoothstep(alto - 0.35, alto, l.y) * 0.5);
	ALBEDO = mix(vec3(0.20, 0.58, 0.78), vec3(0.95, 0.99, 1.0), k);
	EMISSION = ALBEDO * 0.14;
	ROUGHNESS = 0.35;
	ALPHA = 0.80 + 0.2 * k;
}
