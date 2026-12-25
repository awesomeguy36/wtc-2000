#!/bin/bash
# usage: nettest.sh <seconds> [extra args]   uncooked game joins the room server at localhost:8123 by itself; with sound
export MSYS_NO_PATHCONV=1
W="$(cygpath -aw "$(dirname "$0")/../../..")\\source\\unreal"
timeout 200 "/c/Program Files/Epic Games/UE_5.4/Engine/Binaries/Win64/UnrealEditor.exe" "$W\\WTCRebuild\\WTCRebuild.uproject" /Game/Maps/WTC -game -windowed -ResX=1920 -ResY=1080 -ForceRes -RenderOffscreen -unattended -nosplash -WTCNetTest=$1 -WTCName=Windows -WTCQuality=2 "${@:2}" -abslog="$W\\scripts\\net.log"
echo "exit $?"; grep -aE "WTCNET|WTC (crowd|music|missing)|Error:|Fatal|Assert" "$(dirname "$0")/net.log" | cut -c1-260 | head -40
