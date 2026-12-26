shader_type spatial;
// Casas da vila. A cor vem no vértice; o alfa diz o material. UV em metros.
uniform sampler2D grao : repeat_enable, filter_linear_mipmap;
uniform sampler2D laje : repeat_enable, filter_linear_mipmap;
uniform sampler2D laje_relevo : repeat_enable, filter_linear_mipmap;
// vila 3D: cada material do Blender assado num quadro de 2 x 2 m do atlas (tipo 12); chão do MapBiomas (tipo 13)
uniform sampler2D atlas : source_color, repeat_disable, filter_linear_mipmap_anisotropic;
uniform vec2 atlas_n = vec2(32.0, 17.0);
varying float tipo;
varying vec3 cor;
varying vec3 bruto;
void vertex() {
	tipo = COLOR.a * 255.0;
	cor = pow(COLOR.rgb, vec3(1.75)) * 0.70;
	bruto = COLOR.rgb;
}
float faixa(float x, float larg, float w) { // linha fina com borda suave
	float f = abs(fract(x) - 0.5);
	return smoothstep(0.5 - larg - w, 0.5 - larg + w, f);
}
void fragment() {
	int k = int(floor(tipo / 16.0));
	vec2 uv = UV;
	vec2 w = fwidth(uv) + 0.0001;
	float perto = 1.0 - smoothstep(0.02, 0.10, max(w.x, w.y));
	float g = texture(grao, uv * 0.35).g * 0.6 + texture(grao, uv * 0.07).r * 0.4;
	vec3 c = cor;
	float lisura = 0.92;
	if (k == 0) { // reboco: manchado, mais sujo perto do chão
		c *= 0.86 + 0.28 * g;
		c = mix(c * vec3(0.72, 0.66, 0.58), c, smoothstep(-0.15, 0.55, uv.y + g * 0.5 - 0.2));
	} else if (k == 1) { // telha canal
		float o = 0.5 + 0.5 * cos(uv.x / 0.30 * 6.2832 + 3.1416);
		float fila = fract(uv.y / 0.42 + floor(uv.x / 0.30) * 0.13);
		float um = fract(sin(dot(floor(vec2(uv.x / 0.30, uv.y / 0.42)), vec2(12.9, 78.2))) * 43758.5);
		float det = mix(0.78, 0.55 + 0.6 * o, perto);
		c *= det * (0.75 + 0.5 * g) * mix(1.0, (0.8 + 0.4 * um) * (1.0 - 0.35 * smoothstep(0.86, 1.0, fila)), perto);
	} else if (k == 2) { // madeira em tábuas
		c *= (0.82 + 0.3 * texture(grao, vec2(uv.x * 1.7, uv.y * 0.12)).g) * (1.0 - 0.38 * faixa(uv.x / 0.17, 0.035, w.x / 0.17) * perto);
	} else if (k == 3) { // azulejo escuro com rejunte branco
		float r = max(faixa(uv.x / 0.11, 0.05, w.x / 0.11), faixa(uv.y / 0.11, 0.05, w.y / 0.11));
		c = mix(c, vec3(0.62), r * mix(0.25, 1.0, perto));
		lisura = 0.3;
	} else if (k == 4) { // calçadão de ondas
		float y = uv.y / 0.5 + 0.28 * sin(uv.x * 9.0);
		float f = abs(fract(y) - 0.5) * 2.0;
		c = mix(c, vec3(0.035, 0.037, 0.045), smoothstep(0.5 - w.y * 3.0, 0.5 + w.y * 3.0, f)) * (0.8 + 0.35 * texture(grao, uv * 1.9).g);
		lisura = 0.5;
	} else if (k == 5) { // tijolo aparente
		float l = floor(uv.y / 0.2);
		float r = max(faixa(uv.y / 0.2, 0.05, w.y / 0.2), faixa(uv.x / 0.25 + l * 0.5, 0.04, w.x / 0.25));
		c = mix(c * (0.75 + 0.5 * g), vec3(0.42, 0.38, 0.33), r * perto);
	} else if (k == 6) { // cimento
		c *= 0.72 + 0.5 * g;
	} else if (k == 7) {
		lisura = 0.55;
	} else if (k == 8) { // vidro
		lisura = 0.08;
	} else if (k == 9) { // pedra pintada da igreja: junta amarela
		vec2 q = uv * 2.1;
		vec2 b = floor(q);
		float d1 = 9.0;
		float d2 = 9.0;
		for (int j = -1; j <= 1; j++) {
			for (int i = -1; i <= 1; i++) {
				vec2 v = b + vec2(float(i), float(j));
				vec2 r = v + fract(sin(vec2(dot(v, vec2(127.1, 311.7)), dot(v, vec2(269.5, 183.3)))) * 43758.5);
				float d = distance(q, r);
				if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) { d2 = d; }
			}
		}
		c = mix(vec3(0.85, 0.50, 0.03), c, smoothstep(0.05, 0.10, d2 - d1));
	} else if (k == 12) { // atlas da vila 3D
		float q = floor(bruto.r * 255.0 + 0.5) + 256.0 * floor(bruto.g * 255.0 + 0.5);
		vec2 quadro = vec2(mod(q, atlas_n.x), floor(q / atlas_n.x));
		vec2 l = clamp(fract(uv * 0.5), 0.004, 0.996);
		vec2 d = uv * 0.5 / atlas_n;
		c = textureGrad(atlas, (quadro + l) / atlas_n, dFdx(d), dFdy(d)).rgb * 0.85;
		lisura = 0.85;
	} else if (k == 13) { // chão do MapBiomas da vila 3D
		c = pow(bruto, vec3(2.2)) * (1.05 + 0.5 * g);
		lisura = 0.95;
	} else if (k == 14) { // praça: lajes de pedra cinza-azulada em fiadas desencontradas (fotos de 18 e 19/12/2026)
		float lin = floor(uv.y / 0.42);
		float x = uv.x / 0.58 + fract(sin(lin * 91.7) * 4375.85);
		vec2 b = vec2(floor(x), lin);
		float um = fract(sin(dot(b, vec2(12.9898, 78.233))) * 43758.5453);
		float dois = fract(sin(dot(b, vec2(39.35, 11.13))) * 24634.63);
		float r = max(faixa(uv.y / 0.42, 0.03, w.y / 0.42), faixa(x, 0.025, w.x / 0.58));
		c = pow(bruto, vec3(2.2)) * (0.78 + 0.4 * um) * mix(vec3(1.0), vec3(1.06, 1.0, 0.9), dois) * (0.88 + 0.24 * g);
		c = mix(c, c * 0.55, r * mix(0.3, 1.0, perto));
		lisura = 0.8;
	} else if (k == 15) { // rua: paralelepípedo de 12 x 20 cm em fiadas atravessadas
		float lin = floor(uv.y / 0.13);
		float x = uv.x / 0.21 + fract(sin(lin * 12.9898) * 437.585);
		vec2 b = vec2(floor(x), lin);
		float um = fract(sin(dot(b, vec2(12.9898, 78.233))) * 43758.5453);
		float r = max(faixa(uv.y / 0.13, 0.07, w.y / 0.13), faixa(x, 0.06, w.x / 0.21));
		c = pow(bruto, vec3(2.2)) * (0.75 + 0.45 * um) * (0.85 + 0.3 * g);
		c = mix(c, c * 0.5, r * mix(0.25, 1.0, perto));
		lisura = 0.9;
	} else if (k == 11) { // lajes da praça
		c = pow(texture(laje, uv / 4.8).rgb, vec3(2.2)) * (0.8 + 0.4 * g);
		vec2 rel = texture(laje_relevo, uv / 4.8).rg * 2.0 - 1.0;
		NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(rel.x, 1.0, rel.y)), 0.0)).xyz);
	} else { // telha ondulada
		c *= 0.8 + 0.25 * cos(uv.x / 0.18 * 6.2832) * perto + 0.15 * g;
		lisura = 0.6;
	}
	ALBEDO = c;
	ROUGHNESS = lisura;
	SPECULAR = k == 8 ? 0.7 : 0.25;
}
