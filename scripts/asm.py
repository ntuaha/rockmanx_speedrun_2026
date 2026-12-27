"""小型 65816 組譯器，指令表取自 dis65816.py。語法：LDA #$12 / LDA.w #$1234 / STA $7F0000,x / label: / .db / .dw / .org 名稱=運算式
   運算元長度由寫法決定：$12=直接頁、$1234=絕對、$123456=長位址；標籤一律當絕對位址 (可用 .l 強制長位址)。A/X 寬度由 REP/SEP 追蹤，可用 .m8 .m16 .x8 .x16 指定。"""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dis65816 import T
OP = {}
for i, t in enumerate(T):
    n, _, a = t.partition(" "); OP[(n, "" if a == "A" else a)] = i
BR = {"BPL","BMI","BVC","BVS","BCC","BCS","BNE","BEQ","BRA"}
def asm(src, org, defs=None):
    sy = dict(defs or {}); lines = []
    for l in src.split("\n"):
        l = l.split(";")[0].strip()
        while (m := re.match(r"([A-Za-z_]\w*):\s*", l)): lines.append(("L", m[1])); l = l[m.end():]
        if l: lines.append(("I", l))
    def ev(e, final):
        e = e.strip(); e = re.sub(r"\$([0-9A-Fa-f]+)", r"0x\1", e); e = re.sub(r"%([01]+)", r"0b\1", e)
        hi = None
        if e[0] in "<>^": hi, e = e[0], e[1:]
        try: v = int(eval(e, {"__builtins__": {}}, sy))
        except NameError:
            if final: raise
            v = 0x8000
        return v if hi is None else {"<": v, ">": v >> 8, "^": v >> 16}[hi] & 255
    def width(e):
        m = re.fullmatch(r"\$([0-9A-Fa-f]+)", e.strip().split("+")[0].strip())
        if m: return (len(m[1]) + 1) // 2
        k = e.strip().split("+")[0].strip()
        if k in (defs or {}) or k in consts: return 3 if sy.get(k, 0) > 0xffff else 1 if sy.get(k, 0) < 0x100 else 2
        return 2
    consts = set(); out = b""
    for ps in range(3):
        fin = ps == 2; out = bytearray(); pc = org; m8 = x8 = True
        for k, l in lines:
            if k == "L": sy[l] = pc; continue
            if (m := re.match(r"(\w+)\s*=\s*(.+)", l)): consts.add(m[1]); sy[m[1]] = ev(m[2], fin); continue
            w = l.split(None, 1); op = w[0]; a = w[1].strip() if len(w) > 1 else ""; b = b""
            if op == ".m8": m8 = True; continue
            if op == ".m16": m8 = False; continue
            if op == ".x8": x8 = True; continue
            if op == ".x16": x8 = False; continue
            if op == ".db":
                for t in re.findall(r'"[^"]*"|[^,]+', a): b += t[1:-1].encode() if t.strip()[0] == '"' else bytes([ev(t, fin) & 255])
            elif op == ".dw":
                for t in a.split(","): b += (ev(t, fin) & 0xffff).to_bytes(2, "little")
            elif op == ".fill": n, v = a.split(","); b = bytes([ev(v, fin) & 255]) * ev(n, fin)
            else:
                f = None; n = op.upper()
                if "." in n: n, f = n.split("."); f = {"B": 1, "W": 2, "L": 3}[f]
                if n in BR: d = ev(a, fin) - pc - 2; assert not fin or -128 <= d <= 127, (l, d); b = bytes([OP[(n, "r")], d & 255])
                elif n in ("BRL", "PER"): b = bytes([OP[(n, "rl")]]) + ((ev(a, fin) - pc - 3) & 0xffff).to_bytes(2, "little")
                elif n in ("MVN", "MVP"): s, d = a.split(","); b = bytes([OP[(n, "mv")], ev(d, fin), ev(s, fin)])
                elif n in ("REP", "SEP", "BRK", "COP", "WDM"):
                    v = ev(a.lstrip("#"), fin); b = bytes([OP[(n, "b")], v]); z = n == "SEP"
                    if n in ("REP", "SEP"): m8 = z if v & 32 else m8; x8 = z if v & 16 else x8
                elif a == "" or a.upper() == "A": b = bytes([OP[(n, "")]])
                elif a[0] == "#":
                    kd = "#x" if (n, "#x") in OP else "#m"; sz = f or (1 if (x8 if kd == "#x" else m8) else 2); b = bytes([OP[(n, kd)]]) + (ev(a[1:], fin) & (256 ** sz - 1)).to_bytes(sz, "little")
                else:
                    m = re.fullmatch(r"([(\[]?)([^()\[\],]+)(,[xs])?([)\]]?)(,[xys])?", re.sub(r",\s*([XYSxys])", lambda q: "," + q[1].lower(), a)); assert m, l
                    p, e, i1, q, i2 = m.groups(); sz = f or (3 if n in ("JSL", "JML") else width(e)); core = {1: "d", 2: "a", 3: "al"}[sz]
                    if n in ("JSR", "JMP") and sz < 3: core = "a"; sz = 2
                    nn = "JMP" if n == "JML" and p == "" else n; key = p + core + (i1 or "") + q + (i2 or ""); cand = [(nn, key)]
                    if (nn, key) not in OP and core == "d": core, sz = "a", 2; key = p + core + (i1 or "") + q + (i2 or "")
                    if i1 == ",s" or i2 == ",s": key = "d,s"; sz = 1
                    b = bytes([OP[(nn, key)]]) + (ev(e, fin) & (256 ** sz - 1)).to_bytes(sz, "little")
            out += b; pc += len(b)
    return bytes(out), sy
