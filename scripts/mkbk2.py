"""mkbk2.py 輸出.bk2 切點 按鍵檔 [尾端空幀]：開機到切點用 TAS 9806 的開場按鍵 (或 --pre 檔)，之後接自己的按鍵。每行 P1 [P2]"""
import sys, zipfile, os
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../")
O = [0x800, 0x400, 0x200, 0x100, 0x2000, 0x1000, 0x4000, 0x8000, 0x40, 0x80, 0x20, 0x10]; N = "UDLRsSYBXAlr"
def write(out, pads, core="BSNESv115+"):
    src = zipfile.ZipFile(H + "tmp/9806.bk2"); z = zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED); two = any(b for a, b in pads)
    for n in src.namelist():
        d = src.read(n)
        if n == "Input Log.txt":
            k = lambda p: "#" + "".join(f"P{p} {x}|" for x in "Up Down Left Right Select Start Y B X A L R".split()); f = lambda v: "".join(c if v & o else "." for c, o in zip(N, O))
            L = ["[Input]", "LogKey:#Reset|Power|" + k(1) + (k(2) if two else "")] + ["|..|" + f(a) + "|" + (f(b) + "|" if two else "") for a, b in pads] + ["[/Input]"]; d = "\n".join(L).encode() + b"\n"
        if n == "SyncSettings.json" and two: d = d.replace(b'"RightPort": 0', b'"RightPort": 1').replace(b'"RightPort":0', b'"RightPort":1')
        if n == "Header.txt": d = d.replace(b"rerecordCount 174655", b"rerecordCount 0")
        z.writestr(n, d)
    z.close()
def rd(p): return [tuple(int(x, 16) for x in (l.split() + ["0"])[:2]) for l in open(p) if l.strip()]
if __name__ == "__main__":
    a = sys.argv; pre = rd(H + "tmp/9806.txt")[:int(a[2])]; write(a[1], pre + rd(a[3]) + [(0, 0)] * int(a[4] if len(a) > 4 else 60)); print(len(pre) + len(rd(a[3])))
