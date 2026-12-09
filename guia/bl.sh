"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P "$@" 2>&1 | grep -v '^Fra\|^$\|Saved\|Time\|Blender ' | tail -40
