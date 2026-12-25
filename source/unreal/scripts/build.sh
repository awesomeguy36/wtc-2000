#!/bin/bash
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL="*"
"/c/Program Files/Epic Games/UE_5.4/Engine/Build/BatchFiles/Build.bat" WTCRebuildEditor Win64 Development -Project="$(cygpath -aw "$(dirname "$0")/../../..")\\source\\unreal\\WTCRebuild\\WTCRebuild.uproject" -WaitMutex > "$(dirname "$0")/build.log" 2>&1
echo "exit $?"; grep -E "error|warning C|Result:" "$(dirname "$0")/build.log" | cut -c1-260 | sort -u | head -30
