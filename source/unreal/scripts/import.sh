#!/bin/bash
# Rebuilds the Unreal level from the Blender exports
U="$(cygpath -aw "$(dirname "$0")/../../..")\\source\\unreal"
"/c/Program Files/Epic Games/UE_5.4/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$U\\WTCRebuild\\WTCRebuild.uproject" -ExecutePythonScript="$U\\scripts\\import_scene.py" -unattended -nosplash -nopause -RenderOffscreen -stdout -FullStdOutLogOutput > "$(dirname "$0")/import.log" 2>&1
echo "exit $?"; grep -aE "WTCRESULT|LogPython: Error|Fatal|Material.*(error|Error)" "$(dirname "$0")/import.log" | cut -c1-300 | head -40
