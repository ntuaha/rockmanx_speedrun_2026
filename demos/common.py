import sys, os, subprocess, colorsys
H = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path[:0] = [H + "/scripts", H + "/demos"]; os.chdir(H)
from asm import asm
from loader2 import loader, rows
from mkbk2 import write, rd
# 清掉被寫壞的低位記憶體，重設排程器，回到遊戲主迴圈 $80:94C2。與破關用的程式相同，只是不直接去結局
BOOT = """
  SEI
  SEP #$30
  LDA #$80
  STA $2100
  LDA #$7F
  PHA
  PLB
  REP #$30
  LDA #$0000
  TCD
  LDX #$00FE
b1: STZ $00,x
  DEX
  DEX
  BPL b1
  LDX #$0B22
b2: STA $7E0300,x
  DEX
  DEX
  BPL b2
  LDA #$02FF
  TCS
  LDX #$0060
b3: TXA
  ASL A
  ASL A
  ADC #$013F
  STA $36,x
  TXA
  SEC
  SBC #$0010
  TAX
  BPL b3
  LDA #$94C2
  STA $32
  LDA #$0101
  STA $30
  LDA #$0202
  STA $D1
  LDA #$0D37
  STA $7E0BA6
"""
GO = """
  SEP #$30
  LDA #$17
  STA $C0
  LDA #$B1
  STA $C2
  LDA #$86
  PHA
  PLB
  JML $808088
"""
def build(name, code):
    """code 放到 $7F0000 執行 → 產生按鍵檔與 bk2 (從開機開始)"""
    code += b"\0" * (-len(code) % 3); open(f"tmp/d/{name}_l.bin", "wb").write(loader(len(code)))
    print(subprocess.run(["./emu/load2", "rom/rockmanx_jp.sfc", "tmp/st/06.bin", "tmp/d/pre.txt", f"tmp/d/{name}_l.bin", f"tmp/d/{name}_a.txt"], capture_output=True, text=True).stdout.strip())
    r = rd("tmp/d/pre.txt") + rd(f"tmp/d/{name}_a.txt") + [(0, 0)] * 2 + rows(code) + [(0, 0)] * 3
    open(f"tmp/d/{name}_in.txt", "w").write("".join("%04X %04X\n" % x for x in r))
    A = int(open("tmp/st/06.at").read().split()[0]); p = rd("tmp/pre9600.txt") + rd("tmp/st/i06.txt"); p += [(0, 0)] * (A - len(p))
    write(f"tmp/d/{name}.bk2", p + r); print(name, "程式", len(code), "bytes，資料送完在第", A + len(r), "幀"); return p + r
