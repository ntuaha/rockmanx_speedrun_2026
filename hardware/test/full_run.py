"""整份按鍵檔用真實速度播放一次。full_run.py 檔案.pads : 假主機每幀 Latch 一次，收到的要和檔案完全相同"""
import subprocess as S, sys, os, json
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); p = sys.argv[1]; h, d = open(p, "rb").read().split(b"\n", 1); h = json.loads(h); o = p + ".got"
c = S.Popen(["tmp/fakeconsole", "firmware/pad.hex", h["console"], str(h["entries"] + 60), "1", "1", o, "0", "0", "3"], stdout=S.PIPE, stderr=S.PIPE, text=True); t = c.stdout.readline().strip(); r = S.run([sys.executable, "host/rig.py", "play", t, p], capture_output=True, text=True); e = c.communicate()[1]; g = open(o, "rb").read()
print("PASS" if g[:len(d)] == d and not any(g[len(d):]) else "FAIL", os.path.basename(p), h["entries"], "筆 |", r.stdout.strip().split("\n")[-1], "|", e.strip())
