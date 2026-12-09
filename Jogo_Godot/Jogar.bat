@echo off
setlocal
cd /d "%~dp0"
set "GD="
for /d %%d in ("%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_*") do for %%f in ("%%d\Godot_v4*_win64.exe") do set "GD=%%f"
if not defined GD for %%f in (godot.exe) do if not "%%~$PATH:f"=="" set "GD=%%~$PATH:f"
if not defined GD (
  echo Nao encontrei o Godot 4 neste computador.
  echo Instale em https://godotengine.org e abra o arquivo project.godot por ele.
  pause
  exit /b 1
)
if not exist ".godot\imported" (
  echo Preparando o jogo pela primeira vez. Pode levar alguns minutos...
  "%GD%" --headless --path . --import
)
start "" "%GD%" --path .
