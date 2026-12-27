#!/usr/bin/env bash
# chain.sh 命中按鍵檔 起始P1 起始P2 名稱 [取樣2^n] : 恢復幀窮舉 → 停車 → 寫載入器/payload → BizHawk 驗證
cd "$(dirname "$0")/.."; [ -f tmp/env ] && . tmp/env; R=rom/rockmanx_jp.sfc; T=tmp/st/06.bin; n=$4
[ -n "$PREF" ] && echo "$2 $3 | $PREF n3 PC S00AC" > tmp/e_$n.txt || { : > tmp/e_$n.txt; ./emu/enum2 $R $T $1 $2 $3 tmp/e_$n.txt ${5:-20}; }; ./emu/tcs2 $R $T $1 tmp/e_$n.txt tmp/in/park_$n.txt | tail -3
timeout 200 ./emu/solve2 $R $T tmp/in/park_$n.txt tmp/in/tail_$n.txt 0200 "5:00 6:02 7:80 8:F7 0:A4 1:AE 2:A5 3:A8 4:99" tmp/P_payload_cutscene.bin | grep "起始\|累計\|核對\|卡\|^+" | tail -9
cat tmp/in/park_$n.txt tmp/in/tail_$n.txt > tmp/in/full_$n.txt; N=$((10670+$(wc -l < tmp/in/full_$n.txt))); echo "最後按鍵幀 $N"
bash scripts/verify.sh 06 tmp/in/full_$n.txt v/f_$n "000200 000210 809C78" "$((N+300)) $((N+900)) $((N+2500)) $((N+4500))" 5000 > tmp/v/f_$n.log 2>&1; grep exec tmp/v/f_$n.log | awk '{print $2,$4,$6}' | uniq -c | tail -5; grep -v exec tmp/v/f_$n.log | tail -6
