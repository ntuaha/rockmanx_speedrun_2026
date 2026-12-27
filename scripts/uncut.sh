#!/usr/bin/env bash
# uncut.sh 錄影.mkv 輸出.mp4 秒數 : 只有遊戲畫面與聲音的 1080p 版
ffmpeg -v error -y -i "$1" -t "$3" -vf "scale=1536:1344:flags=neighbor,scale=1410:1080:flags=lanczos:out_color_matrix=bt709:out_range=tv,pad=1920:1080:(ow-iw)/2:0,fps=30,format=yuv420p" -c:v libx264 -profile:v high -level 4.0 -preset slow -crf 23 -maxrate 1200k -bufsize 4M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 128k -ar 48000 -movflags +faststart "$2"
