shader_type spatial;
render_mode cull_disabled, depth_draw_never;
// Rio e poço. "rio" guarda a altura do fundo (vermelho) e a direção da correnteza (verde, azul).
uniform sampler2D rio : filter_linear, repeat_disable;
uniform sampler2D ondas : repeat_enable, filter_linear_mipmap;
uniform bool usa_mapa = true;
uniform vec2 corrente = vec2(0.0, 1.0);
uniform vec2 origem;
uniform vec2 celulas = vec2(1.0);
uniform float passo = 2.0;
uniform vec3 queda = vec3(0.0, -91.0, 4.5); // x, z e raio da espuma
uniform vec3 raso : source_color = vec3(0.36, 0.78, 0.80);
uniform vec3 fundo : source_color = vec3(0.04, 0.36, 0.52);
varying vec3 mundo;
void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
vec3 camada(vec2 uv, vec2 f, float t) {
	float a = fract(t);
	float b = fract(t + 0.5);
	return mix(texture(ondas, uv - f * a).rgb, texture(ondas, uv - f * b + 0.37).rgb, abs(a * 2.0 - 1.0));
}
void fragment() {
	vec2 p = mundo.xz;
	float prof = 0.5;
	vec2 f = corrente;
	if (usa_mapa) {
		vec3 m = texture(rio, ((p - origem) / passo + 0.5) / celulas).rgb;
		prof = max(0.0, -(m.r - 0.5) * 8.0);
		f = m.gb * 2.0 - 1.0;
	}
	vec3 w = camada(p * 0.13, f * 0.22, TIME * 0.35);
	vec3 w2 = camada(p * 0.31 + 0.5, f * 0.30, TIME * 0.5);
	vec2 o = (w.rg - 0.5) * 0.8 + (w2.rg - 0.5) * 0.5;
	vec3 c = mix(raso, fundo, smoothstep(0.1, 1.9, prof + o.x * 0.8));
	float brilho = smoothstep(0.80, 1.0, w.b * 0.5 + w2.b * 0.6);
	float beira = (1.0 - smoothstep(0.0, 0.28, prof)) * step(0.35, w2.b + 0.2 * sin(TIME + p.x));
	float q = 0.0;
	if (usa_mapa) {
		float dq = length((p - queda.xy) * vec2(0.75, 1.0));
		float anel = sin(dq * 2.4 - TIME * 3.2) * 0.5 + 0.5;
		q = 1.0 - smoothstep(queda.z * 0.45, queda.z, dq + o.x * 2.5);
		q = max(q, anel * 0.5 * (1.0 - smoothstep(queda.z * 0.7, queda.z * 2.2, dq)) * step(0.3, w2.b));
	}
	float esp = clamp(brilho * 0.35 + beira * 0.55 + q, 0.0, 1.0);
	ALBEDO = mix(c, vec3(0.96, 0.99, 1.0), esp);
	NORMAL = normalize((VIEW_MATRIX * vec4(o.x * 0.55, 1.0, o.y * 0.55, 0.0)).xyz);
	ROUGHNESS = mix(0.08, 0.7, esp);
	SPECULAR = 0.55;
	ALPHA = clamp(mix(0.55, 0.9, smoothstep(0.1, 1.8, prof)) + esp * 0.4, 0.0, 1.0);
}
