#!/bin/bash
# usage: package.sh v0.1   -> builds/<version>/Windows/WTCRebuild.exe
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL="*"
B="$(cygpath -aw "$(dirname "$0")/../../..")"; H="$(dirname "$0")"
[ -e "$H/../../../builds/$1" ] && { echo "builds/$1 already exists, choose a new version"; exit 1; }
"/c/Program Files/Epic Games/UE_5.4/Engine/Build/BatchFiles/RunUAT.bat" BuildCookRun -project="$B\\source\\unreal\\WTCRebuild\\WTCRebuild.uproject" -noP4 -platform=Win64 -clientconfig=Development -build -cook -stage -pak -iostore -archive -archivedirectory="$B\\builds\\$1" -map=/Game/Maps/WTC -unattended -utf8output > "$H/package.log" 2>&1
echo "exit $?"; grep -aE "BUILD SUCCESSFUL|BUILD FAILED|ERROR:|Error:|AutomationTool exiting" "$H/package.log" | cut -c1-260 | head -20; du -sh "$H/../../../builds/$1"
