"""端到端測試: host/rig.py ─ pty ─ 模擬器裡的 pad.hex ─ 假主機。python3 test/run_tests.py [名稱...]"""
import subprocess as S, sys, os, random, struct, json, time, signal
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); random.seed(7)
def pads(con, n, p): m = 0xFFF0 if con == "sfc" else 0xFF00; b = b"".join(struct.pack(">HH", random.getrandbits(16) & m, random.getrandbits(16) & m) for _ in range(n)); open(p, "wb").write(json.dumps({"console": con, "bits": 16 if con == "sfc" else 8, "entries": n}).encode() + b"\n" + b); return b
#        名稱            主機  幀   Latch 沒讀 雜訊 視窗  暫停 壞byte
T = [("SFC 雙手把",      "sfc", 900, 1, 0, 0, 0, 0, 0), ("FC 雙手把", "fc", 900, 1, 0, 0, 0, 0, 0), ("SMB3 一幀讀四次", "fc", 900, 4, 0, 0, 8, 0, 0), ("每次 Latch 換一筆，一幀三次", "fc", 600, 3, 0, 0, 0, 0, 0),
     ("每 10 幀一個沒有讀", "sfc", 900, 1, 10, 0, 0, 0, 0), ("DPCM 多餘時脈", "fc", 900, 1, 0, 1, 0, 0, 0), ("每 500 byte 壞一個", "sfc", 900, 1, 0, 0, 0, 0, 500), ("電腦停住 6 秒", "sfc", 900, 1, 0, 0, 0, 6, 0)]
ok = 0; sel = [t for t in T if not sys.argv[1:] or t[0] in sys.argv[1:]]
for name, con, n, L, lag, gl, win, stop, bad in sel:
    reads = sum(not (lag and k % lag == lag - 1) for k in range(n)); N = reads * (1 if win else L); want = pads(con, N, "tmp/t.pads")
    c = S.Popen(["tmp/fakeconsole", "firmware/pad.hex", con, str(n + (400 if stop else 5)), str(L), "1", "tmp/t.bin", str(lag), str(gl), "2.5"], stdout=S.PIPE, stderr=S.PIPE, text=True, env=dict(os.environ, BAD=str(bad))); pt = c.stdout.readline().strip()
    h = S.Popen([sys.executable, "host/rig.py", "play", pt, "tmp/t.pads", "--window", str(win), "--log", "tmp/t.csv"], stdout=S.PIPE, stderr=S.STDOUT, text=True)
    if stop: time.sleep(6); h.send_signal(signal.SIGSTOP); time.sleep(stop); h.send_signal(signal.SIGCONT)
    err = c.communicate()[1]; time.sleep(.3); h.poll() is None and h.kill(); o = h.communicate()[0]; got = open("tmp/t.bin", "rb").read(); g = [got[i:i + 4] for i in range(0, len(got), 4)]; w = [want[i:i + 4] for i in range(0, len(want), 4)]
    if win: w = [x for x in w for _ in range(L)]
    if stop:         # 停住時應該送「全放開」，恢復後從下一筆接著送，一筆都不跳
        z = bytes(4); i = 0; idle = 0
        for x in g:
            if i < len(w) and x == w[i]: i += 1
            elif x == z: idle += 1
            else: break
        good = i == len(w) and idle > 0; d = f"送完 {i}/{len(w)} 筆，中間 {idle} 次全放開"
    else: bads = [i for i, (x, y) in enumerate(zip(w, g)) if x != y]; good = not bads and len(g) >= len(w); d = f"{len(w)} 次讀取，錯 {len(bads)}" + (f"，第一個在 {bads[0]}" if bads else "")
    ok += good; print("PASS" if good else "FAIL", name, "|", d, "|", err.strip().split("最慢: ")[-1], "|", o.strip().split("\n")[-1], flush=True)
print(f"{ok}/{len(sel)} 通過")
