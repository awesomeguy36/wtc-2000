#!/bin/bash
# Imports the people
U="$(cygpath -aw "$(dirname "$0")/../../..")\\source\\unreal"
"/c/Program Files/Epic Games/UE_5.4/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$U\\WTCRebuild\\WTCRebuild.uproject" -ExecutePythonScript="$U\\scripts\\import_people.py" -unattended -nosplash -nopause -RenderOffscreen -stdout -FullStdOutLogOutput > "$(dirname "$0")/import_people.log" 2>&1
echo "exit $?"; grep -aE "WTCRESULT|LogPython: Error|Fatal|Material.*(error|Error)" "$(dirname "$0")/import_people.log" | cut -c1-300 | head -40
