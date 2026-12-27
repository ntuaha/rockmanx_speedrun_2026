#!/usr/bin/env bash
# capture.sh 輸出.mkv 秒數 [影像裝置 /dev/video0] [聲音裝置 hw:1,0] : 錄下擷取卡。未用真的擷取卡測過。
# 先查裝置: v4l2-ctl --list-devices ; v4l2-ctl -d /dev/video0 --list-formats-ext ; arecord -l
# 只想看畫面: ffplay -f v4l2 -input_format mjpeg -framerate 60 -video_size 1280x720 -fflags nobuffer /dev/video0
# Mac: 先查編號 ffmpeg -f avfoundation -list_devices true -i ""，再用 capture.sh 輸出.mkv 秒數 影像編號 聲音編號 (例如 0 1)
set -e; OUT=${1:?輸出檔}; SEC=${2:?秒數}
if [ "$(uname)" = Darwin ]; then exec ffmpeg -y -f avfoundation -thread_queue_size 1024 -framerate 60 -video_size 1280x720 -i "${3:-0}:${4:-0}" -t "$SEC" -c:v libx264 -preset ultrafast -crf 12 -c:a pcm_s16le "$OUT"; fi
V=${3:-/dev/video0}; A=${4:-hw:1,0}
exec ffmpeg -y -f v4l2 -thread_queue_size 1024 -input_format mjpeg -framerate 60 -video_size 1280x720 -i "$V" -f alsa -thread_queue_size 1024 -i "$A" -t "$SEC" -c:v copy -c:a pcm_s16le "$OUT"
