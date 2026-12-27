#!/usr/bin/env bash
# say.sh 念的文字.json 旁白資料夾 : 只補還沒有的句子。TTS_PY = 裝好 qwen-tts、faster-whisper、pypinyin、opencc 的 python (需要顯卡)
cd "$(dirname "$0")/.."; [ -f "$2/report.json" ] && cp "$2/report.json" "$2/report_$(date +%s).json"; "${TTS_PY:-python3}" scripts/tts.py "$1" "$2" 2>&1 | sed -n '/最低分/,$p'
