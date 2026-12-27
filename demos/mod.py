"""示範 2：常駐外掛。遊戲照常跑，但每幀多執行一段我們放在記憶體裡的程式：飛行、不扣血、變色"""
from common import *
base = [0x1bdc if 0 else (r | g << 5 | b << 10) for r, g, b in [(15,13,13),(28,28,28),(29,28,8),(30,8,2),(15,27,30),(10,20,30),(3,11,22),(0,16,31),(0,8,30),(4,6,16),(31,22,16),(23,12,9),(16,8,4),(28,28,28),(16,16,16),(3,3,3)]]
def hue(w, k):
    r, g, b = [(w >> s & 31) / 31 for s in (0, 5, 10)]; h, l, s = colorsys.rgb_to_hls(r, g, b); r, g, b = colorsys.hls_to_rgb((h + k) % 1, l, s); return round(r * 31) | round(g * 31) << 5 | round(b * 31) << 10
N = 16; TAB = b"".join(hue(base[i], k / N).to_bytes(2, "little") for k in range(N) for i in range(4, 10))   # 只換藍色那六格 (第 4–9 色)
MOD = """
  PHP
  PHB
  SEP #$30
  LDA #$00
  PHA
  PLB
  LDA $D1
  CMP #$02
  BNE out
  LDA $D2
  CMP #$04
  BNE out
  LDA $0BCF
  BEQ nohp
  LDA $1F9A
  STA $0BCF
nohp: LDA $A8
  AND #$08
  BEQ nofly
  LDA #$00
  STA $0BC4
  LDA #$03
  STA $0BC5
nofly: REP #$30
  LDA $0B9E
  LSR A
  LSR A
  AND #$000F
  ASL A
  ASL A
  STA $0220+16
  ASL A
  ADC $0220+16
  TAX
  LDY #$0000
col: LDA.l tab+$7F0000,x
  STA $0428,y
  INX
  INX
  INY
  INY
  CPY #$000C
  BNE col
  SEP #$30
  INC $A1
out: PLB
  PLP
  RTL
tab:
"""
def src():
    m, sy = asm(MOD, 0xf000); m += TAB; print("外掛", len(m), "bytes"); assert len(m) <= 512
    # 第 5 個工作：在低位記憶體放 9 bytes：JSL $7FF000 / JSR $8100 (交還給排程器) / BRA
    stub, _ = asm("l: JSL $7FF000\n JSR $8100\n BRA l", 0x220)
    S = BOOT + """
  LDX #$%04X
m1: LDA.l img+$7F0000,x
  STA $7FF000,x
  DEX
  DEX
  BPL m1
  LDX #$0008
m2: LDA.l stub+$7F0000,x
  STA $7E0220,x
  DEX
  DEX
  BPL m2
  LDA #$0220
  STA $82
  LDA #$0101
  STA $80
  LDX #$%04X
m3: LDA #$0000
  STA $7E1F7A,x
  DEX
  DEX
  BPL m3
  SEP #$20
  LDA #$02
  STA $7E1F80
  LDA #$10
  STA $7E1F9A
  LDA #$80
  STA $7E1F9B
  LDA #$40
  STA $7E1F98
""" % (len(m) - 1 & ~1, 0x24) + GO + "stub: .db " + ",".join("$%02X" % x for x in stub + b"\0") + "\nimg: .db " + ",".join("$%02X" % x for x in m)
    return asm(S, 0)[0]
if __name__ == "__main__": build("mod", src())
