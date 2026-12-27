"""從狀態檔與影片算出網站要用的數字。run_facts.py 狀態.bin 起始幀.at 影片資料夾 溢位最後位址 > runs/run.json"""
import sys, json, subprocess, os
import numpy as np
D = np.fromfile(sys.argv[1], np.uint8).reshape(-1, 192); S = int(open(sys.argv[2]).read().split()[0]); w = lambda r, a: int(r[a]) | int(r[a + 1]) << 8
hit = next(i for i in range(len(D)) if w(D[i], 174) > 0x500); ld = next(i for i in range(hit + 5, len(D)) if bytes(D[i][32:41]) == bytes.fromhex("A4AEA5A899000280F7"))
def L(f):
    p = f"{sys.argv[3]}/{f}.mp4"
    if not os.path.exists(p): return "—"
    s = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout); return f"{int(s // 60)}:{int(s % 60):02d}"
W = int(sys.argv[4], 16)   # emu/extent 量到的最後一格
json.dump({"over": W + 1, "over_to": f"${W:04X}", "stage": S, "hit": S + hit + 1, "loader_done": S + ld + 1, "last": S + len(D), "jump": S + len(D) + 1, "len_zh": L("rockmanx_ace_zh"), "len_en": L("rockmanx_ace_en"), "len_uncut": L("rockmanx_ace_uncut")}, sys.stdout)
