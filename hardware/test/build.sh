#!/usr/bin/env bash
# 編譯假主機。SIMAVR = simavr 套件解開後的 usr 資料夾 (或系統的 /usr)
cd "$(dirname "$0")/.."; A=$(realpath "${SIMAVR:-tmp/avr/usr}"); L=$A/lib/x86_64-linux-gnu
gcc -O2 -w -I$A/include -I$A/include/simavr -o tmp/fakeconsole test/fakeconsole.c $L/libsimavr.so.2 -Wl,--allow-shlib-undefined -Wl,-rpath,$L -Wl,-rpath-link,$L
