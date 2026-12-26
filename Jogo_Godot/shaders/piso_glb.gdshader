shader_type spatial;
// Piso das ruas, calçadas e praça que vêm do Blender (GLB). As mesmas texturas da v7 (terreno.gdshader),
// presas ao mundo: o paralelepípedo e a laje continuam de uma peça para a outra, sem emenda.
uniform sampler2D textura : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D relevo : repeat_enable, filter_linear_mipmap;
uniform sampler2D mancha : repeat_enable, filter_linear_mipmap;   // terra.png: variação grande, quebra a repetição
uniform float escala = 2.4;
uniform vec3 tinta = vec3(1.0);
uniform float forca_relevo = 1.0;
varying vec3 mundo;
varying vec3 normal_m;
void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	normal_m = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	vec2 p = mundo.xz;
	vec3 c = pow(texture(textura, p / escala).rgb, vec3(2.2)) * (0.95 + 0.6 * texture(mancha, p * 0.045).g);
	ALBEDO = c * tinta;
	vec2 rel = (texture(relevo, p / escala).rg * 2.0 - 1.0) * forca_relevo;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(normal_m + vec3(rel.x, 0.0, rel.y)), 0.0)).xyz);
	ROUGHNESS = 0.95;
	SPECULAR = 0.2;
}
