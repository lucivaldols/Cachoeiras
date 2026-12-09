shader_type spatial;
render_mode cull_disabled;
// Plantas com a cor do vértice e balanço de vento.
uniform float vento = 0.05;
uniform float brilho = 1.0;
uniform float para_cima = 0.0; // luz mais uniforme, como a do chão
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), para_cima));
	float k = max(VERTEX.y, 0.0) * vento;
	VERTEX.x += sin(TIME * 1.6 + w.x * 0.45 + w.z * 0.3) * k;
	VERTEX.z += cos(TIME * 1.2 + w.z * 0.5 + w.x * 0.2) * k * 0.7;
}
void fragment() {
	ALBEDO = COLOR.rgb * brilho;
	if (!FRONT_FACING) {
		NORMAL = mix(NORMAL, -NORMAL, para_cima);
	}
	ROUGHNESS = 0.85;
	SPECULAR = 0.15;
}
