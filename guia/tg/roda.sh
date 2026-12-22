# bash roda.sh script.gd [args]: copia o teste para o projeto, roda e junta as fotos
. "$(dirname $0)/../env.sh"; J="$(dirname $0)/../../Jogo_Godot"; mkdir -p $J/_t; cp "$(dirname $0)/$1" $J/_t/t.gd; s=$1; shift
printf '[gd_scene format=3]\n[ext_resource type="Script" path="res://_t/t.gd" id="1"]\n[node name="T" type="Node3D"]\nscript = ExtResource("1")\n' > $J/_t/t.tscn
U="$APPDATA/Godot/app_userdata/Caça às Cachoeiras"; rm -f "$U"/*.png
"$GD" --headless --path $J --import 2>&1 | grep -i "error\|parse" -A2 | head -30
timeout ${T:-280} "$GD" --path $J --position 40,40 res://_t/t.tscn -- "$@" 2>&1 | grep -v "^$\|^Godot\|^OpenGL" | head -300
rm -rf $J/_t; mkdir -p "$(dirname $0)/../v/g"; rm -f "$(dirname $0)"/../v/g/*; mv "$U"/*.png "$(dirname $0)/../v/g/"
