"""把載入段與操作段接成完整 bk2 (從開機)，存 runs/demo_*.bk2 與 .txt"""
from common import *
import zipfile, shutil
unzip = lambda p: {n: zipfile.ZipFile(p).read(n) for n in zipfile.ZipFile(p).namelist()}
A = int(open("tmp/st/06.at").read().split()[0]); pre = rd("tmp/pre9600.txt") + rd("tmp/st/i06.txt"); pre += [(0, 0)] * (A - len(pre)); hdr = unzip("runs/v2_first_lamp.bk2")["Header.txt"]
for n in ("gear", "mod", "snake"):
    own = rd(f"tmp/d/{n}_in.txt")[:-2] + rd(f"tmp/d/{n}_play.txt"); out = f"runs/demo_{n}.bk2"; write(out, pre + own + [(0, 0)] * 60)
    d = unzip(out); d["Header.txt"] = hdr
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z: [z.writestr(k, v) for k, v in d.items()]
    open(f"runs/demo_{n}_from_mandrill.txt", "w").write("".join("%04X %04X\n" % x for x in own)); print(out, len(pre + own) + 60)
