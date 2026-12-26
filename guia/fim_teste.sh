# Só a parte do jogo do refaz.sh (sem Blender): obstáculos na rua -> caminho pelo meio -> teste das ruas.
G=/c/Users/Lucivaldo/Desktop/Caca_Cachoeiras_Vila3D/guia; cd $G; . ./env.sh
T=3600 bash tg/roda.sh obstaculos.gd > v/obstaculos.txt 2>&1; grep -E "RUA BLOQ" v/obstaculos.txt || echo "varredura sem total"; grep -E "^BLOQ" v/obstaculos.txt | head -12
py -I -X utf8 ruas_meio.py
T=2400 bash tg/roda.sh ruas3.gd > v/ruas3_ultimo.txt 2>&1; grep -E "andados|^TRAVOU " v/ruas3_ultimo.txt
