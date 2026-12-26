# AGENTE FISCAL (25/12/2026): varre o mapa todo e compila uma lista única de defeitos.
# Uso (na pasta guia): bash fiscal.sh   -> guia/fiscal/relatorio.md
# Não para no primeiro defeito: anota tudo; a correção vem depois, por tipo de defeito, em todos os lugares de uma vez.
cd "$(dirname "$0")"; . ./env.sh
VILA="C:/Users/Lucivaldo/Desktop/itaitu/Vila_Itaitu_3D"; mkdir -p fiscal
U="$APPDATA/Godot/app_userdata/Caça às Cachoeiras"; rm -f "$U/fiscal_jogo.json"
echo "1/3 Blender: larguras das ruas e estradas"
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b "$VILA/Vila_Itaitu.blend" --python-exit-code 1 -P "$VILA/fiscal_blender.py" -- "$(pwd -W)/fiscal/larguras.json" 2>&1 | grep "FISCAL\|Error"
echo "2/3 Jogo: textura do piso, coisas em cima da via, placas das trilhas"
T=900 bash tg/roda.sh fiscal.gd "$VILA/dados/trilhas.json" 2>&1 | grep "fiscal\|ERROR\|SCRIPT"
cp "$U/fiscal_jogo.json" fiscal/
echo "3/3 Lista"
$PY fiscal_junta.py fiscal/fiscal_jogo.json fiscal/larguras.json fiscal/relatorio.md
