# Refaz tudo depois de mexer no Blender: blend -> GLB -> grades -> dados -> obstáculos -> teste das ruas. Uso: bash guia/refaz.sh
set -e
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; V=/c/Users/Lucivaldo/Desktop/itaitu/Vila_Itaitu_3D; G=/c/Users/Lucivaldo/Desktop/Caca_Cachoeiras_Vila3D/guia
cd $V; cp Vila_Itaitu.blend copias/Vila_Itaitu_antes_refaz_$(date +%d-%m_%H%M).blend
PREVIAS=none "$B" -b --factory-startup --python-exit-code 1 -P Criar_Vila.py 2>&1 | grep -E "^OK|Traceback|Error" || true
MOVEL=1 "$B" -b Vila_Itaitu.blend --python-exit-code 1 -P exportar_glb.py -- "C:/Users/Lucivaldo/Desktop/Caca_Cachoeiras_Vila3D/Jogo_Godot/assets/mundo/vila.glb" 2>&1 | grep -E "GLB:|pedras|Error"
cd $G; "$B" -b $V/Vila_Itaitu.blend --python-exit-code 1 -P mundo_glb_blender.py -- "$(cygpath -m $G)/v/mundo_glb.npz" "$(cygpath -m $G)/v/minimapa_glb.png" 2>&1 | grep -E "^OK|rua |VIOLATION|Error"
py -I -X utf8 mundo_glb.py | grep -E "tirad|levad|rampas|degraus|carros|Error"
py -I -X utf8 -c "import numpy as np; np.load('v/mundo_glb.npz')['R'].astype(np.uint8).tofile('v/rua.bin')"
py -I -X utf8 audita_missoes.py | tail -1
. ./env.sh; T=3600 bash tg/roda.sh obstaculos.gd > v/obstaculos.txt 2>&1; grep -E "RUA BLOQ" v/obstaculos.txt || echo "varredura sem total"
py -I -X utf8 ruas_meio.py
T=2400 bash tg/roda.sh ruas3.gd > v/ruas3_ultimo.txt 2>&1; grep -E "andados|^TRAVOU " v/ruas3_ultimo.txt
