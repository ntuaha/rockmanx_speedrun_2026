#!/usr/bin/env bash
# drive.sh 名稱 plan.lua : 播 tmp/d/名稱.bk2，接著由 plan 操作，按鍵存 tmp/d/名稱_play.txt
cd "$(dirname "$0")/.."; . tmp/env; RX_PLAN=$(realpath "$2") RX_KEYS=$PWD/tmp/d/$1_play.txt RX_DIR=$PWD/tmp/d RX_TIMEOUT=${T:-600} bash scripts/run_biz.sh rom/rockmanx_jp.sfc scripts/drive.lua tmp/d/$1.log BSNESv115+ tmp/d/$1.bk2; grep Lua tmp/d/$1.log.log; cat tmp/d/$1.log
