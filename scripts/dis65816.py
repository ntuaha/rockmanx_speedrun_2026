"""65816 反組譯 (LoROM)。dis65816.py 位址 [行數] [m8 m16] [x8 x16]；follow REP/SEP。"""
import sys, os
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../"); R = open(os.environ.get("RX_ROM", H + "rom/rockmanx_jp.sfc"), "rb").read()
off = lambda a: ((a >> 16 & 0x7f) << 15) | (a & 0x7fff)
T = """BRK b|ORA (d,x)|COP b|ORA d,s|TSB d|ORA d|ASL d|ORA [d]|PHP|ORA #m|ASL A|PHD|TSB a|ORA a|ASL a|ORA al|BPL r|ORA (d),y|ORA (d)|ORA (d,s),y|TRB d|ORA d,x|ASL d,x|ORA [d],y|CLC|ORA a,y|INC A|TCS|TRB a|ORA a,x|ASL a,x|ORA al,x
JSR a|AND (d,x)|JSL al|AND d,s|BIT d|AND d|ROL d|AND [d]|PLP|AND #m|ROL A|PLD|BIT a|AND a|ROL a|AND al|BMI r|AND (d),y|AND (d)|AND (d,s),y|BIT d,x|AND d,x|ROL d,x|AND [d],y|SEC|AND a,y|DEC A|TSC|BIT a,x|AND a,x|ROL a,x|AND al,x
RTI|EOR (d,x)|WDM b|EOR d,s|MVP mv|EOR d|LSR d|EOR [d]|PHA|EOR #m|LSR A|PHK|JMP a|EOR a|LSR a|EOR al|BVC r|EOR (d),y|EOR (d)|EOR (d,s),y|MVN mv|EOR d,x|LSR d,x|EOR [d],y|CLI|EOR a,y|PHY|TCD|JMP al|EOR a,x|LSR a,x|EOR al,x
RTS|ADC (d,x)|PER rl|ADC d,s|STZ d|ADC d|ROR d|ADC [d]|PLA|ADC #m|ROR A|RTL|JMP (a)|ADC a|ROR a|ADC al|BVS r|ADC (d),y|ADC (d)|ADC (d,s),y|STZ d,x|ADC d,x|ROR d,x|ADC [d],y|SEI|ADC a,y|PLY|TDC|JMP (a,x)|ADC a,x|ROR a,x|ADC al,x
BRA r|STA (d,x)|BRL rl|STA d,s|STY d|STA d|STX d|STA [d]|DEY|BIT #m|TXA|PHB|STY a|STA a|STX a|STA al|BCC r|STA (d),y|STA (d)|STA (d,s),y|STY d,x|STA d,x|STX d,y|STA [d],y|TYA|STA a,y|TXS|TXY|STZ a|STA a,x|STZ a,x|STA al,x
LDY #x|LDA (d,x)|LDX #x|LDA d,s|LDY d|LDA d|LDX d|LDA [d]|TAY|LDA #m|TAX|PLB|LDY a|LDA a|LDX a|LDA al|BCS r|LDA (d),y|LDA (d)|LDA (d,s),y|LDY d,x|LDA d,x|LDX d,y|LDA [d],y|CLV|LDA a,y|TSX|TYX|LDY a,x|LDA a,x|LDX a,y|LDA al,x
CPY #x|CMP (d,x)|REP b|CMP d,s|CPY d|CMP d|DEC d|CMP [d]|INY|CMP #m|DEX|WAI|CPY a|CMP a|DEC a|CMP al|BNE r|CMP (d),y|CMP (d)|CMP (d,s),y|PEI (d)|CMP d,x|DEC d,x|CMP [d],y|CLD|CMP a,y|PHX|STP|JML [a]|CMP a,x|DEC a,x|CMP al,x
CPX #x|SBC (d,x)|SEP b|SBC d,s|CPX d|SBC d|INC d|SBC [d]|INX|SBC #m|NOP|XBA|CPX a|SBC a|INC a|SBC al|BEQ r|SBC (d),y|SBC (d)|SBC (d,s),y|PEA a|SBC d,x|INC d,x|SBC [d],y|SED|SBC a,y|PLX|XCE|JSR (a,x)|SBC a,x|INC a,x|SBC al,x""".replace("\n", "|").split("|")
def one(rd, pc, m, x):
    op = rd(pc); t = T[op]; n, _, a = t.partition(" "); g = lambda k: sum(rd(pc + 1 + i) << 8 * i for i in range(k))
    core = a.strip("()[]").replace(")", "").replace("]", "").split(",")[0].strip("([")
    if a == "": L, s = 1, ""
    elif a == "A": L, s = 1, "A"
    elif a in ("#m", "#x"): k = 1 if (m if a == "#m" else x) else 2; L, s = 1 + k, "#$%0*X" % (2 * k, g(k))
    elif a == "r": v = g(1); L, s = 2, "$%04X" % ((pc + 2 + (v ^ 128) - 128) & 0xffff)
    elif a == "rl": L, s = 3, "$%04X" % ((pc + 3 + g(2)) & 0xffff)
    elif a == "mv": L, s = 3, "$%02X,$%02X" % (rd(pc + 2), rd(pc + 1))
    elif core == "b": L, s = 2, "#$%02X" % g(1)
    elif core == "d": L, s = 2, a.replace("d", "$%02X" % g(1), 1)
    elif core == "al": L, s = 4, a.replace("al", "$%06X" % g(3))
    else: L, s = 3, a.replace("a", "$%04X" % g(2), 1)
    if n == "REP": m, x = m and not g(1) & 32, x and not g(1) & 16
    if n == "SEP": m, x = m or bool(g(1) & 32), x or bool(g(1) & 16)
    return L, n + " " + s, m, x
def dis(pc, n=40, m=True, x=True, rd=None, stop=True):
    rd = rd or (lambda a: R[off(a)]); o = []
    for _ in range(n):
        L, s, m2, x2 = one(rd, pc, m, x); o.append("%06X %-12s %s" % (pc, " ".join("%02X" % rd(pc + i) for i in range(L)), s)); m, x = m2, x2; pc += L
        if stop and s.split()[0] in ("RTS", "RTL", "RTI", "JMP", "BRA", "BRL", "JML"): o.append("")
    return "\n".join(o)
if __name__ == "__main__":
    a = sys.argv; print(dis(int(a[1], 16), int(a[2]) if len(a) > 2 else 40, "m16" not in a, "x16" not in a))
