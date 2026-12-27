"""第二段載入器：由第一段 (每幀 1 byte) 寫到 $0210，之後兩支手把每幀送 3 byte 到 $7F0000。
   先等 P1=$A5xx、P2=$5Axx 的開頭記號，下一幀起才是資料，所以不怕差一兩幀。畫面底色跟著收到的資料變。"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../scripts"))
from asm import asm
SRC = """
  SEI
  SEP #$30
  STZ $4200
  STZ $420C
  STZ $212C
  STZ $212D
  STZ $2131
  LDA #$01
  STA $4200
  LDA #$0F
  STA $2100
  REP #$10
wait: JSR get
  LDA $4219
  CMP #$A5
  BNE wait
  LDA $421B
  CMP #$5A
  BNE wait
  LDX #$0000
more: JSR get
  LDA $4219
  STA $7F0000,x
  INX
  LDA $421B
  STA $7F0000,x
  INX
  LDA $421A
  LSR A
  LSR A
  LSR A
  LSR A
  ORA $4218
  STA $7F0000,x
  STZ $2121
  STA $2122
  AND #$7F
  STA $2122
  INX
  CPX #LEN
  BCC more
  JML $7F0000
get: LDA $4212
  BMI get
g2: LDA $4212
  BPL g2
  LDY #$0040
g3: DEY
  BNE g3
g4: LDA $4212
  LSR A
  BCS g4
  RTS
"""
def loader(n): return asm(SRC, 0x210, {"LEN": n})[0]
def rows(code):
    """程式 → 手把 (P1,P2)；$4218/$421A 低 4 位是手把識別碼，不能用，所以第三個 byte 拆成兩半"""
    code += b"\0" * (-len(code) % 3); r = [(0xA500, 0x5A00)]
    for i in range(0, len(code), 3): a, b, c = code[i:i + 3]; r.append((a << 8 | c & 0xf0, b << 8 | (c & 15) << 4))
    return r
if __name__ == "__main__": b = loader(999); print(len(b), b.hex(" "))
