# bash apk.sh saida.apk [x86]: gera o APK (x86 = só para o emulador)
. "$(dirname "$0")/env.sh"; J="$(cd "$(dirname "$0")/../Jogo_Godot" && pwd)"; P="$J/export_presets.cfg"
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH="$(cygpath -m "$APPDATA/Godot/keystores/debug.keystore")" GODOT_ANDROID_KEYSTORE_RELEASE_USER=androiddebugkey GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD=android
[ "$2" = x86 ] && { cp "$P" "$P.bk"; sed -i 's/v7a=true/v7a=false/;s/v8a=true/v8a=false/;s/x86_64=false/x86_64=true/' "$P"; }
"$GD" --headless --path "$J" --export-release Android "$(cygpath -am "$1")" 2>&1 | grep -i "error\|^Signed"
[ "$2" = x86 ] && mv "$P.bk" "$P"; rm -f "$1.idsig"; ls -la "$1"
