"""示範 1：全裝備。把裝備變數填滿，再從選關畫面正常繼續玩"""
from common import *
SRC = BOOT.replace("LDA #$0202\n  STA $D1", "LDA #$0002\n  STA $D1") + """
  LDX #$001F
g1: LDA.l gear+$7F0000,x
  STA $7E1F7A,x
  DEX
  DEX
  BPL g1
""".replace("LDX #$001F", "LDX #$0020") + GO + """
gear: .db 0,0,$40,0,$80,0,9,0          ; 1F7A 關卡..  1F7C bit6=八個武器都有  1F7E bit7=波動拳  1F80 生命 9
 .db 0,$8E,$8E,$8E,$8E,0,$DC,0         ; 1F83-86 備用血罐 (滿)  1F88 武器
 .db $DC,0,$DC,0,$DC,0,$DC,0
 .db $DC,0,$DC,0,$DC,0,$DC,$FF         ; 1F98  1F99 裝甲四件+四個血罐
 .db $20,$80                           ; 1F9A 血量上限 32  1F9B 序章已過
"""
if __name__ == "__main__":
    c, sy = asm(SRC, 0x7f0000 & 0xffff, {"gearl": 0}); build("gear", c)
