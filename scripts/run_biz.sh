#!/usr/bin/env bash
# run_biz.sh ROM LUA 輸出檔 [核心 BSNES|BSNESv115+|Snes9x] [錄影 bk2]
# BIZHAWK / MONO_ROOT 指向 BizHawk 與 mono 的資料夾 (只讀，會先複製一份)
set -e; ROM=$(realpath "$1"); LUA=$(realpath "$2"); export RX_OUT=$(realpath -m "$3"); CORE=${4:-BSNESv115+}; MOV=${5:+--movie=$(realpath "$5")}
M=${MONO_ROOT:?}; W=$(mktemp -d); trap 'rm -rf -- "$W"' EXIT; cp -r "${BIZHAWK:?}/." "$W/"
export MONO_CFG_DIR=$M/etc MONO_GAC_PREFIX=$M/usr MONO_PATH=$M/usr/lib/mono/4.5:$M/usr/lib/mono/4.5/Facades:$W/dll LD_LIBRARY_PATH=$M/usr/lib:$W/dll:/usr/lib/x86_64-linux-gnu MONO_WINFORMS_XIM_STYLE=disabled MONO_CRASH_NOFILE=1
echo "{\"LastWrittenFrom\":\"2.11\",\"LastWrittenFromDetailed\":\"2.11\",\"PreferredCores\":{\"SNES\":\"$CORE\"},\"OpposingDirPolicy\":2,\"SoundEnabled\":false}" > "$W/config.ini"
cd "$W"; timeout "${RX_TIMEOUT:-300}" xvfb-run -a "$M/usr/bin/mono" EmuHawk.exe --config="$W/config.ini" --gdi $MOV --lua="$LUA" "$ROM" > "$RX_OUT.log" 2>&1
