# bash apk.sh saida.apk [x86]: gera o APK do site (x86 = só para o emulador)
# O preset Android sai em AAB (Play Store); aqui ele vira APK só durante a exportação.
. "$(dirname "$0")/env.sh"; J="$(cd "$(dirname "$0")/../Jogo_Godot" && pwd)"; P="$J/export_presets.cfg"
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH="$(cygpath -m "$APPDATA/Godot/keystores/debug.keystore")" GODOT_ANDROID_KEYSTORE_RELEASE_USER=androiddebugkey GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD=android
cp "$P" "$P.bk"; sed -i 's/^gradle_build\/export_format=1/gradle_build\/export_format=0/' "$P"
[ "$2" = x86 ] && sed -i 's/v7a=true/v7a=false/;s/v8a=true/v8a=false/;s/x86_64=false/x86_64=true/' "$P"
"$GD" --headless --path "$J" --export-release Android "$(cygpath -am "$1")" > "$(dirname "$0")/v/apk_log.txt" 2>&1; grep -i "error\|^Signed" "$(dirname "$0")/v/apk_log.txt"
mv "$P.bk" "$P"; rm -f "$1.idsig"; ls -la "$1"
