# bash aab.sh saida.aab: gera o pacote da Play Store (AAB), assinado com a chave de upload.
# A chave e a senha ficam fora do projeto, em Documentos\Chave Play Store - Caca as Cachoeiras.
# Precisa do modelo de build Android em Jogo_Godot/android/build (instalado a partir do android_source.zip).
. "$(dirname "$0")/env.sh"; J="$(cd "$(dirname "$0")/../Jogo_Godot" && pwd)"
K="${CHAVE_PLAY:-/c/Users/Lucivaldo/Documents/Chave Play Store - Caca as Cachoeiras}"
[ -f "$K/upload.keystore" ] || { echo "Chave não encontrada em $K"; exit 1; }
[ -f "$J/android/build/build.gradle" ] || { echo "Falta o modelo de build Android em Jogo_Godot/android/build"; exit 1; }
# O Godot precisa saber onde estão o Java e o SDK Android (Configurações do Editor). Põe só se faltar.
ES="$APPDATA/Godot/editor_settings-4.7.tres"
if [ -f "$ES" ]; then
  sed -i 's#^export/android/java_sdk_path = ""#export/android/java_sdk_path = "C:/Program Files/Android/Android Studio/jbr"#' "$ES"
  grep -q '^export/android/java_sdk_path' "$ES" || echo 'export/android/java_sdk_path = "C:/Program Files/Android/Android Studio/jbr"' >> "$ES"
  grep -q '^export/android/android_sdk_path' "$ES" || echo 'export/android/android_sdk_path = "C:/Users/Lucivaldo/AppData/Local/Android/Sdk"' >> "$ES"
fi
# Os modelos de exportação do Godot ficam em %APPDATA%\Godot\export_templates.7.2.stable
TP="$APPDATA/Godot/export_templates/4.7.2.stable"
if [ ! -f "$TP/android_release.apk" ]; then
  # Instala só a parte Android a partir do .tpz oficial (baixado de godotengine/godot, SHA512 conferido)
  TPZ="${MODELOS_TPZ:-/c/Users/LUCIVA~1/AppData/Local/Temp/claude/s/135306001869/scratchpad/dl/templates.tpz}"
  [ -f "$TPZ" ] || { echo "Faltam os modelos de exportação em $TP (baixe Godot_v4.7.2-stable_export_templates.tpz e passe MODELOS_TPZ=)"; exit 1; }
  mkdir -p "$TP" && unzip -joq "$TPZ" templates/android_release.apk templates/android_debug.apk templates/android_source.zip templates/version.txt -d "$TP" && echo "Modelos Android instalados em $TP"
fi
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH="$(cygpath -m "$K/upload.keystore")" GODOT_ANDROID_KEYSTORE_RELEASE_USER=upload
export GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD="$(sed -n 's/^Senha (keystore e chave): //p' "$K/LEIA-ME-SENHA.txt")"
"$GD" --headless --path "$J" --export-release Android "$(cygpath -am "$1")" > "$J/../guia/v/aab.log" 2>&1; grep -iE -A3 "error|fail|BUILD|^Signed|configura" "$J/../guia/v/aab.log" | grep -vE "Unreferenced|string_name" | head -40
ls -la "$1"
