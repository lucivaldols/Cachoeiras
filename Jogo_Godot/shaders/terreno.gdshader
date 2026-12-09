shader_type spatial;
// Chão da vila e da trilha. A altura vem de "relevo"; as camadas, de "pintura" e "piso".
uniform sampler2D relevo : filter_nearest, repeat_disable;
uniform sampler2D pintura : filter_linear, repeat_disable; // terra, rocha, areia
uniform sampler2D piso : filter_linear, repeat_disable;    // paralelepípedo, lajes da praça, tijolo
uniform sampler2D grama : repeat_enable, filter_linear_mipmap;
uniform sampler2D terra : repeat_enable, filter_linear_mipmap;
uniform sampler2D rocha : repeat_enable, filter_linear_mipmap;
uniform sampler2D areia : repeat_enable, filter_linear_mipmap;
uniform sampler2D calcada : repeat_enable, filter_linear_mipmap;
uniform sampler2D calcada_relevo : repeat_enable, filter_linear_mipmap;
uniform sampler2D laje : repeat_enable, filter_linear_mipmap;
uniform sampler2D laje_relevo : repeat_enable, filter_linear_mipmap;
uniform vec2 origem;
uniform vec2 tamanho;
uniform float passo = 2.0;
varying vec3 mundo;
varying vec3 normal_m;
varying float agua;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec4 r = texelFetch(relevo, ivec2(round((w.xz - origem) / passo)), 0);
	VERTEX.y = r.r - MODEL_MATRIX[3].y;
	NORMAL = vec3(r.g, sqrt(max(0.0, 1.0 - r.g * r.g - r.b * r.b)), r.b);
	normal_m = NORMAL;
	agua = r.a < -900.0 ? 9.0 : r.r - r.a;
	mundo = vec3(w.x, r.r, w.z);
}
vec3 cor(sampler2D t, vec2 uv) { // as texturas criadas no jogo chegam em sRGB
	return pow(texture(t, uv).rgb, vec3(2.2));
}
float pasto(vec2 p, vec2 c, vec2 r) {
	return 1.0 - smoothstep(0.55, 1.1, length((p - c) / r));
}
void fragment() {
	vec2 p = mundo.xz;
	vec2 uv = (p - origem) / tamanho;
	vec3 m = texture(pintura, uv).rgb;
	vec3 q = texture(piso, uv).rgb;
	float macro = texture(terra, p * 0.011).g * 4.0 - 1.0;
	vec3 g = cor(grama, p * 0.17) * mix(vec3(0.84, 0.90, 0.80), vec3(1.16, 1.04, 0.90), clamp(macro, 0.0, 1.0));
	float seco = max(pasto(p, vec2(-95.0, 25.0), vec2(115.0, 105.0)), pasto(p, vec2(-185.0, -110.0), vec2(105.0, 90.0)));
	seco = clamp(seco * 0.75 + (macro - 0.5) * 0.45 + 0.10, 0.0, 0.85); // pasto seco
	g = mix(g, vec3(0.42, 0.35, 0.20) * (0.55 + 0.9 * texture(grama, p * 0.17).g), seco);
	vec3 t = cor(terra, p * 0.20);
	t = mix(vec3(dot(t, vec3(0.3, 0.6, 0.1))), t, 0.62) * 1.1;
	vec3 n = abs(normal_m);
	vec3 r = n.x > n.z ? cor(rocha, mundo.zy * 0.11) : cor(rocha, mundo.xy * 0.11);
	r = mix(r, cor(rocha, p * 0.11), smoothstep(0.55, 0.8, n.y));
	float d = texture(terra, p * 0.55).r - 0.5;
	vec3 c = mix(g, t, smoothstep(0.35, 0.65, m.r + d * 0.7));
	c = mix(c, r, smoothstep(0.3, 0.7, m.g + d * 0.5));
	c = mix(c, cor(areia, p * 0.25), m.b);
	vec3 pedra = cor(calcada, p / 2.4) * (0.95 + 0.6 * texture(terra, p * 0.045).g);
	float eh_pedra = smoothstep(0.4, 0.6, q.r + d * 0.35) * (1.0 - smoothstep(0.45, 0.55, max(q.g, q.b)));
	c = mix(c, pedra, smoothstep(0.4, 0.6, q.r + d * 0.35));
	vec3 cim = cor(laje, p / 4.8) * (0.75 + 0.5 * texture(terra, p * 0.06).g);
	c = mix(c, cim, smoothstep(0.45, 0.55, q.g));
	vec2 k = abs(fract(p / 0.45) - 0.5);
	vec3 tij = vec3(0.42, 0.20, 0.12) * (0.62 + 0.5 * texture(areia, p * 0.6).g) * (1.0 - 0.3 * step(0.46, max(k.x, k.y)));
	c = mix(c, tij, smoothstep(0.45, 0.55, q.b));
	c *= mix(0.6, 1.0, smoothstep(-0.35, 0.12, agua)); // molhado
	ALBEDO = c;
	float eh_laje = smoothstep(0.45, 0.55, q.g) * (1.0 - smoothstep(0.45, 0.55, q.b));
	vec2 rel = (texture(calcada_relevo, p / 2.4).rg * 2.0 - 1.0) * eh_pedra + (texture(laje_relevo, p / 4.8).rg * 2.0 - 1.0) * eh_laje;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(normal_m + vec3(rel.x, 0.0, rel.y)), 0.0)).xyz);
	ROUGHNESS = 0.95;
	SPECULAR = 0.2;
}
