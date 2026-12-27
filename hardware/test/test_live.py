"""鍵盤控制與只聽模式: 在假終端機按 z (= B) 和右，看假主機收到什麼"""
import subprocess as S, os, sys, pty, time
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
def con(m, n): c = S.Popen(["tmp/fakeconsole", "firmware/pad.hex", m, str(n), "1", "1", "tmp/l.bin"], stdout=S.PIPE, stderr=S.DEVNULL, text=True); return c, c.stdout.readline().strip()
c, t = con("sfc", 300); a, b = pty.openpty(); h = S.Popen([sys.executable, "host/rig.py", "live", t, "sfc"], stdin=b, stdout=S.DEVNULL); time.sleep(1.5); os.write(a, b"z"); time.sleep(.6); os.write(a, b"\x1b[C"); time.sleep(.6); os.write(a, b"\x1b"); h.wait(8); c.wait()
d = open("tmp/l.bin", "rb").read(); s = [d[i:i + 2].hex() for i in range(0, len(d), 4)]; r = [x for i, x in enumerate(s) if i == 0 or s[i - 1] != x]; print("PASS" if r == ["0000", "8000", "0000", "0100", "0000"] else "FAIL", "鍵盤", r, "按住", s.count("8000"), "幀")
c, t = con("fc", 240); o = S.run([sys.executable, "host/rig.py", "listen", t, "--sec", "3"], capture_output=True, text=True).stdout.strip().split("\n")[-1]; c.wait(); print("PASS" if "1P 8，2P 8" in o and 57 < float(o.split()[2]) < 63 else "FAIL", "只聽", o)
