#!/usr/bin/env bash
# record.sh ROM BK2 輸出前綴 長度(幀) : 由 BizHawk 錄下畫面 (ffmpeg 無損) 與聲音
set -e; ROM=$(realpath "$1"); BK=$(realpath "$2"); OUT=$(realpath -m "$3"); LEN=$4; M=${MONO_ROOT:?}; W=$(mktemp -d); trap 'rm -rf -- "$W"' EXIT; cp -r "${BIZHAWK:?}/." "$W/"; mkdir -p "$W/dll"; ln -s "$(which ffmpeg)" "$W/dll/ffmpeg"
export MONO_CFG_DIR=$M/etc MONO_GAC_PREFIX=$M/usr MONO_PATH=$M/usr/lib/mono/4.5:$M/usr/lib/mono/4.5/Facades:$W/dll LD_LIBRARY_PATH=$M/usr/lib:$W/dll:/usr/lib/x86_64-linux-gnu MONO_WINFORMS_XIM_STYLE=disabled MONO_CRASH_NOFILE=1
echo "{\"LastWrittenFrom\":\"2.11\",\"LastWrittenFromDetailed\":\"2.11\",\"PreferredCores\":{\"SNES\":\"BSNESv115+\"},\"OpposingDirPolicy\":2,\"SoundEnabled\":false,\"FFmpegFormat\":\"[Custom]\",\"FFmpegCustomCommand\":\"-c:a pcm_s16le -c:v ffv1 -pix_fmt bgr0 -f matroska\"}" > "$W/config.ini"
cd "$W"; timeout "${RX_TIMEOUT:-900}" xvfb-run -a "$M/usr/bin/mono" EmuHawk.exe --config="$W/config.ini" --gdi --movie="$BK" --dump-type="${DTYPE:-ffmpeg}" --dump-name="$OUT" --dump-length="$LEN" --dump-close "$ROM" > "$OUT.log" 2>&1 || true; ls -la "$OUT"* | head
