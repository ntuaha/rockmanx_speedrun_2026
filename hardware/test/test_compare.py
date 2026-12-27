"""合成測試: 從一段遊戲錄影做出「擷取影片」(60 fps、放大加黑邊、變暗、雜訊、JPEG、延遲)，某一幀之後換成別的畫面，看 compare.py 找不找得到。
test_compare.py 來源影片.mkv 起始秒 : 影片只在本機用，不公開"""
import subprocess as S, sys, os, re, random
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); src, t0 = sys.argv[1], float(sys.argv[2]); R = lambda *a: S.run(["ffmpeg", "-v", "error", "-y", *a], check=True); V = ["-c:v", "ffv1"]
R("-ss", str(t0), "-i", src, "-frames:v", "2400", "-an", *V, "tmp/ref.mkv"); R("-ss", str(t0 + 70), "-i", src, "-frames:v", "1200", "-an", *V, "tmp/other.mkv"); ok = 0
for div, delay in ((None, 1.3), (700, .8), (1500, 3.7)):
    if div: R("-i", "tmp/ref.mkv", "-i", "tmp/other.mkv", "-filter_complex", f"[0]trim=end_frame={div},setpts=PTS-STARTPTS[a];[1]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1", "-frames:v", "2400", *V, "tmp/mix.mkv")
    R("-i", "tmp/mix.mkv" if div else "tmp/ref.mkv", "-vf", f"eq=brightness=-0.08:contrast=0.85:saturation=0.8,scale=960:720:flags=bilinear,pad=1280:720:160:0,tpad=start_duration={delay}:color=black,fps=60,noise=alls=12:allf=t", "-c:v", "mjpeg", "-q:v", "6", "tmp/cap.mkv")
    o = S.run([sys.executable, "host/compare.py", "tmp/ref.mkv", "tmp/cap.mkv", "--crop", "960:720:160:0"] + (["--png", "tmp/diff.png"] if div else []), capture_output=True, text=True); m = re.search(r"從遊戲第 (\d+) 幀", o.stdout); f = int(m[1]) if m else None
    good = o.returncode == 0 and "比了" in o.stdout and f is None if div is None else f is not None and abs(f - div) <= 5; ok += good; print("PASS" if good else "FAIL", f"實際 {div}，找到 {f}，延遲 {delay} 秒 |", o.stdout.strip().replace("\n", " / "), o.stderr[-300:])
print(f"{ok}/3 通過")
