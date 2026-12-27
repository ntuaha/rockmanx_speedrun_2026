#!/usr/bin/env bash
# verify.sh 關卡 按鍵檔 輸出名 "執行位址" ["截圖幀"] [尾端幀] : 從開機在 BizHawk 重播
cd "$(dirname "$0")/.."; A=$(cut -d' ' -f1 tmp/st/$1.at)
python3 - "$1" "$2" "$3" "$A" "${6:-120}" <<'P'
import sys; sys.path.insert(0,'scripts'); from mkbk2 import *
s,f,o,A,e=sys.argv[1:]; A=int(A); p=rd('tmp/pre9600.txt')+rd(f'tmp/st/i{s}.txt'); p+=[(0,0)]*(A-len(p)); write(f'tmp/{o}.bk2',p+rd(f)+[(0,0)]*int(e)); print('起點',A,'自己的按鍵',len(rd(f)))
P
RX_FROM=${RX_FROM:-$A} RX_EXEC="$4" RX_SHOT="$5" RX_DIR=$PWD/tmp RX_TIMEOUT=600 bash scripts/run_biz.sh rom/rockmanx_jp.sfc scripts/chk.lua tmp/$3.txt BSNESv115+ tmp/$3.bk2; grep Lua tmp/$3.txt.log; cat tmp/$3.txt
