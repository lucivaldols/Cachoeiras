shader_type spatial;
// Fase B (26/12): paredes, madeiras e troncos do GLB chegavam com cor lisa (os nós procedurais do Blender não passam no glTF).
// Textura cinza de média 1,0 (guia/texturas_faseB.py) presa ao mundo nos 3 eixos (triplanar: não precisa de UV)
// e multiplicada pela cor de cada material: a casa azul continua azul, só ganha o reboco.
uniform sampler2D textura : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D relevo : repeat_enable, filter_linear_mipmap;
uniform vec4 tinta : source_color = vec4(1.0);
uniform float escala = 2.0;          // metros por quadro da textura
uniform float forca_relevo = 0.6;
uniform float aspereza = 0.9;
varying vec3 mundo;
varying vec3 normal_m;
void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	normal_m = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	vec3 w = pow(abs(normal_m), vec3(4.0));
	w /= (w.x + w.y + w.z);
	vec2 ux = mundo.zy / escala;
	vec2 uy = mundo.xz / escala;
	vec2 uz = mundo.xy / escala;
	vec3 c = texture(textura, ux).rgb * w.x + texture(textura, uy).rgb * w.y + texture(textura, uz).rgb * w.z;
	vec3 t = tinta.rgb * min(1.0, 0.75 / max(max(tinta.r, tinta.g), max(tinta.b, 0.001)));   // branco puro estourava no sol e escondia o reboco; mantém o tom
	ALBEDO = t * c / 0.78;
	vec2 rx = (texture(relevo, ux).rg * 2.0 - 1.0) * forca_relevo;
	vec2 ry = (texture(relevo, uy).rg * 2.0 - 1.0) * forca_relevo;
	vec2 rz = (texture(relevo, uz).rg * 2.0 - 1.0) * forca_relevo;
	vec3 n = normal_m + vec3(0.0, rx.y, rx.x) * w.x + vec3(ry.x, 0.0, ry.y) * w.y + vec3(rz.x, rz.y, 0.0) * w.z;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n), 0.0)).xyz);
	ROUGHNESS = aspereza;
	SPECULAR = 0.25;
}
