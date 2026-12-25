#!/bin/bash
# usage: tour.sh <quality 0-3> [route=tour.csv] [cvars] [extra options]   runs the uncooked game through a route; results in Saved/Tour
export MSYS_NO_PATHCONV=1
W="$(cygpath -aw "$(dirname "$0")/../../..")\\source\\unreal"; S="$(cygpath -am "$(dirname "$0")/../../..")/source/unreal"
timeout 400 "/c/Program Files/Epic Games/UE_5.4/Engine/Binaries/Win64/UnrealEditor.exe" "$W\\WTCRebuild\\WTCRebuild.uproject" /Game/Maps/WTC -game -windowed -ResX=1920 -ResY=1080 -ForceRes -RenderOffscreen -unattended -nosplash -nosound -WTCTour="$W\\scripts\\${2:-tour.csv}" -WTCQuality=$1 ${3:+-WTCCvars="$3"} $4 -abslog="$W\\scripts\\game.log"
echo "exit $?"; cat "$S/WTCRebuild/Saved/Tour/log.csv"; grep -aE "Error:|Fatal|ready after|Failed to compile|missing input" "$S/scripts/game.log" | cut -c1-220 | sort | uniq -c | head
