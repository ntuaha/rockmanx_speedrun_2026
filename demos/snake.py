"""示範 3：在 Rockman X 裡執行完全自己寫的遊戲 (貪食蛇)。程式、字型、圖案都由手把送進去，不使用遊戲的圖。"""
from common import *
F = {  # 5x7 字型，每列 5 bit
"A":"0E 11 11 1F 11 11 11","B":"1E 11 11 1E 11 11 1E","C":"0E 11 10 10 10 11 0E","D":"1E 11 11 11 11 11 1E","E":"1F 10 10 1E 10 10 1F","F":"1F 10 10 1E 10 10 10","G":"0E 11 10 17 11 11 0F","H":"11 11 11 1F 11 11 11","I":"0E 04 04 04 04 04 0E","K":"11 12 14 18 14 12 11","L":"10 10 10 10 10 10 1F","M":"11 1B 15 15 11 11 11","N":"11 19 15 13 11 11 11","O":"0E 11 11 11 11 11 0E","P":"1E 11 11 1E 10 10 10","R":"1E 11 11 1E 14 12 11","S":"0F 10 10 0E 01 01 1E","T":"1F 04 04 04 04 04 04","U":"11 11 11 11 11 11 0E","V":"11 11 11 11 11 0A 04","W":"11 11 11 15 15 1B 11","X":"11 11 0A 04 0A 11 11","Y":"11 11 0A 04 04 04 04",
"0":"0E 11 13 15 19 11 0E","1":"04 0C 04 04 04 04 0E","2":"0E 11 01 06 08 10 1F","3":"1E 01 01 0E 01 01 1E","4":"02 06 0A 12 1F 02 02","5":"1F 10 1E 01 01 11 0E","6":"0E 10 10 1E 11 11 0E","7":"1F 01 02 04 08 08 08","8":"0E 11 11 0E 11 11 0E","9":"0E 11 11 0F 01 01 0E","!":"04 04 04 04 04 00 04"," ":"00 00 00 00 00 00 00"}
CH = "0123456789 " + "".join(sorted(k for k in F if k.isalpha())) + "!"; BASE = 8
font = b"".join(bytes([int(x, 16) << 2 for x in F[c].split()] + [0]) for c in CH)
def tile(rows):   # 8 列字串，字元 .123 → 2bpp
    o = b""
    for r in rows.split(): v = [int(c) if c != "." else 0 for c in r]; o += bytes([sum((x & 1) << 7 - i for i, x in enumerate(v)), sum((x >> 1) << 7 - i for i, x in enumerate(v))])
    return o
tiles = b"".join(map(tile, ["........ " * 8, "11111112 1......2 1......2 1......2 1......2 1......2 1......2 22222222".replace(".", "3"),
 ".111111. 11111112 11331112 13311112 11111112 11111112 11111122 .222222.", ".111111. 11111111 13311331 13211321 11111111 11111111 12222221 .111111.",
 "....33.. ...3.... .111111. 11211111 11111111 11111111 .111111. ..1111.."]))
text = lambda s: bytes(BASE + CH.index(c) for c in s) + b"\xff"
rgb = lambda r, g, b: (r | g << 5 | b << 10).to_bytes(2, "little")
pal = b"".join(rgb(*c) for c in [(1,1,5),(31,31,31),(20,20,20),(8,8,8), (1,1,5),(9,12,24),(4,6,14),(6,8,18), (1,1,5),(4,24,31),(2,12,24),(31,31,31), (1,1,5),(31,20,4),(22,10,2),(31,31,31),
 (1,1,5),(14,28,8),(6,16,4),(31,31,31), (1,1,5),(28,12,28),(16,4,18),(31,31,31), (1,1,5),(31,6,6),(31,24,24),(8,28,8), (1,1,5),(31,28,6),(20,16,2),(1,1,5)])
SRC = """
  SEI
  SEP #$20
  REP #$10
  LDA #$00
  PHA
  PLB
  REP #$20
  LDA #$0000
  TCD
  SEP #$20
  LDX #$1FFF
  TXS
  STZ $4200
  LDA #$80
  STA $2100
  STZ $420C
  STZ $2105
  STZ $2106
  STZ $2107
  LDA #$01
  STA $210B
  STA $212C
  STZ $212D
  STZ $2123
  STZ $212E
  STZ $2130
  STZ $2131
  STZ $2133
  STZ $210D
  STZ $210D
  LDA #$FF
  STA $210E
  STA $210E
  LDX #$0000
z1: STZ $00,x
  INX
  CPX #$1C00
  BNE z1
; 色盤
  STZ $2121
  LDX #$0000
p1: LDA.l pal+$7F0000,x
  STA $2122
  INX
  CPX #$0040
  BNE p1
; 圖塊：前 5 個 2bpp，字型 1bpp
  LDA #$80
  STA $2115
  LDX #$1000
  STX $2116
  LDX #$0000
t1: LDA.l tiles+$7F0000,x
  STA $2118
  INX
  LDA.l tiles+$7F0000,x
  STA $2119
  INX
  CPX #$0050
  BNE t1
  LDX #$1040
  STX $2116
  LDX #$0000
t2: LDA.l font+$7F0000,x
  STA $2118
  STZ $2119
  INX
  CPX #FN
  BNE t2
; 清畫面、畫牆
  LDX #$0000
c1: LDA #$00
  JSR put
  INX
  CPX #$0400
  BNE c1
  LDX #$0060
w1: LDA #$01
  JSR put
  INX
  CPX #$0080
  BNE w1
  LDX #$0360
w2: LDA #$01
  JSR put
  INX
  CPX #$0380
  BNE w2
  LDX #$0060
w3: LDA #$01
  JSR put
  REP #$20
  TXA
  CLC
  ADC #$001F
  TAX
  SEP #$20
  LDA #$01
  JSR put
  INX
  CPX #$0380
  BNE w3
  LDY #$0021
  LDX #s1
  JSR print
  LDY #$0032
  LDX #s2
  JSR print
  LDY #$0045
  LDX #s3
  JSR print
; 蛇：長度 4，在中間往右
  LDX #$01C8
  STX $14
  STX $1000
  LDA #$01
  STA $16
  STA $10
  LDA #$04
  STA $20
  LDX #$ACE1
  STX $1E
  JSR score
  JSR pick
  LDX $1A
  LDA #$04
  JSR put
  LDA #$01
  STA $4200
  LDA #$0F
  STA $2100
main: JSR vsync
  LDA $4219
  AND #$0F
  BEQ nokey
  STA $08
  CMP #$01
  BEQ dok
  CMP #$02
  BEQ dok
  CMP #$04
  BEQ dok
  CMP #$08
  BNE nokey
dok: LDA $10       ; 不能直接回頭：1<->2、4<->8
  ORA $08
  CMP #$03
  BEQ nokey
  CMP #$0C
  BEQ nokey
  LDA $08
  STA $11
nokey: INC $12
  LDA $12
  CMP #$05
  BNE main
  STZ $12
  LDA $11
  BEQ same
  STA $10
same: REP #$20
  LDA $10
  AND #$000F
  ASL A
  TAX
  LDA.l dirs+$7F0000,x
  CLC
  ADC $14
  STA $0C          ; 新的頭
  SEP #$20
  LDX $14          ; 舊的頭變成身體
  LDA #$02
  JSR put
  LDX $0C
  LDA $0800,x
  STA $0A
  CMP #$04
  BEQ eat
  CMP #$00
  BNE dead
eat: LDA #$03
  JSR put
  STX $14
  REP #$20
  LDA $16          ; 記到環狀清單
  AND #$00FF
  ASL A
  TAY
  LDA $14
  STA $1000,y
  SEP #$20
  INC $16
  LDA $0A
  CMP #$04
  BNE noeat
  LDA $20
  CLC
  ADC #$03
  STA $20
  SED
  LDA $1C
  CLC
  ADC #$01
  STA $1C
  CLD
  JSR score
  LDA #SFX
  JSR snd
  LDA $1C
  CMP #GOAL
  BEQ win
  JSR pick
  JSR vsync
  LDX $1A
  LDA #$04
  JSR put
noeat: LDA $20
  BEQ tail
  DEC $20
  JMP main
tail: REP #$20
  LDA $18
  AND #$00FF
  ASL A
  TAY
  LDX $1000,y
  SEP #$20
  INC $18
  LDA #$00
  JSR put
  JMP main
dead: LDX #s5
  BRA endm
win: LDX #s4
endm: STX $0C
  JSR vsync
  LDX $0C
  LDY #$0045
  JSR print
  INC $22
fin: JSR vsync
  LDA #$01         ; 結束後讓第 0 色盤的字閃動
  STA $2121
  LDA $12
  INC $12
  ASL A
  STA $2122
  LDA $12
  LSR A
  STA $2122
  BRA fin
; ---- 副程式 ----
vsync: LDA $4212
  BMI vsync
v2: LDA $4212
  BPL v2
  LDY #$0040
v3: DEY
  BNE v3
v4: LDA $4212
  LSR A
  BCS v4
  RTS
put: STX $2116     ; X=格子 A=圖塊：同時寫記憶體與螢幕
  STA $0800,x
  STA $2118
  PHX
  CMP #$02
  BNE pn
  LDA $16
  AND #$03
  CLC
  ADC #$02
  BRA ps
pn: REP #$20
  AND #$00FF
  TAX
  SEP #$20
  LDA.l attr+$7F0000,x
ps: ASL A
  ASL A
  STA $2119
  PLX
  RTS
print: STY $2116
pr1: LDA.l $7F0000,x
  CMP #$FF
  BEQ pr2
  STA $2118
  STZ $2119
  INX
  BRA pr1
pr2: RTS
score: LDX #$003A
  STX $2116
  LDA $1C
  LSR A
  LSR A
  LSR A
  LSR A
  CLC
  ADC #$08
  STA $2118
  STZ $2119
  LDA $1C
  AND #$0F
  CLC
  ADC #$08
  STA $2118
  STZ $2119
  RTS
pick: REP #$20     ; 亂數找一個空格
pk1: LDA $1E
  LSR A
  BCC pk2
  EOR #$B400
pk2: STA $1E
  AND #$03FF
  CMP #$0080
  BCC pk1
  CMP #$0360
  BCS pk1
  TAX
  LDA $0800,x
  AND #$00FF
  BNE pk1
  STX $1A
  SEP #$20
  RTS
snd: PHA           ; 用遊戲的音效晶片：格式與 $80:880B 相同
  LDA $2142
  CMP.l $7EFFFE
  BNE sn1
  INC A
  STA $7EFFFE
  STZ $2141
  PLA
  STA $2140
  RTS
sn1: PLA
  RTS
dirs: .dw 0,1,$FFFF,0,32,0,0,0,$FFE0
attr: .db 0,1,2,7,6
"""
def src(sfx=0x0d, goal=0x15):
    S = SRC
    for n, b in [("pal", pal), ("tiles", tiles), ("font", font), ("s1", text("SNAKE")), ("s2", text("SCORE")), ("s3", text("THIS IS NOT ROCKMAN X!")), ("s4", text("  CLEAR!  THANK YOU   ")), ("s5", text("      GAME OVER       "))]:
        S += f"{n}: .db " + ",".join("$%02X" % x for x in b) + "\n"
    c, sy = asm(S, 0, {"FN": len(font), "SFX": sfx, "GOAL": goal}); return c
if __name__ == "__main__": build("snake", src())
