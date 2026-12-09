shader_type spatial;
// Serra ao longe: mata fechada, com rocha nas partes íngremes.
uniform sampler2D rocha : repeat_enable, filter_linear_mipmap;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying vec3 mundo;
varying vec3 normal_m;
void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	normal_m = NORMAL;
}
void fragment() {
	float a = texture(ruido, mundo.xz * 0.006).g;
	float b = texture(ruido, mundo.xz * 0.028).r;
	vec3 c = mix(vec3(0.052, 0.105, 0.030), vec3(0.145, 0.215, 0.062), clamp(a * 0.9 + b * 0.7 - 0.45, 0.0, 1.0));
	vec3 r = pow(texture(rocha, vec2(mundo.x + mundo.z, mundo.y * 1.6) * 0.012).rgb, vec3(2.2)) * 0.8;
	float k = smoothstep(0.74, 0.52, normal_m.y + (b - 0.5) * 0.30);
	k = max(k, smoothstep(120.0, 210.0, mundo.y + (a + b - 1.0) * 130.0) * 0.85);
	r = mix(r, vec3(0.20, 0.175, 0.18) * (0.6 + 0.8 * b), 0.6);
	ALBEDO = mix(c, r, k * 0.85);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
