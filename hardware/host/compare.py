#!/usr/bin/env python3
"""compare.py 模擬器.mkv 擷取.mkv [--crop W:H:X:Y] [--start 秒] [--thr 0.45] [--run 20] [--png 圖.png]
找出真機錄影和模擬器錄影從哪一幀開始不同。未用真的擷取影片測過，只用合成影片測過。
做法: 兩邊縮成 32x28 灰階 → 每格減平均除標準差 (不怕亮度、對比不同) → 用開頭對齊時間 → 每個遊戲幀在擷取影片裡找前後幾格最像的 → 連續 --run 幀都不像 = 開始不同。
擷取是 60 fps，遊戲是 60.0988 fps，約每 10 秒少一格，所以用時間對，不用格號對。需要 numpy、ffmpeg。"""
import argparse, subprocess, sys, numpy as np
G = 60.0988139; W, H = 32, 28
def rate(p): a, b = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=avg_frame_rate", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().strip(",").split("/"); return int(a) / int(b)
def read(p, crop=None, dur=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p] + (["-t", str(dur)] if dur else []) + ["-vf", (f"crop={crop}," if crop else "") + f"scale={W}:{H}:flags=area,format=gray", "-vsync", "0", "-f", "rawvideo", "-"], capture_output=True)
    if r.returncode: sys.exit(r.stderr.decode())
    x = np.frombuffer(r.stdout, np.uint8).reshape(-1, H * W).astype(np.float32); m = x.mean(1, keepdims=True); s = x.std(1, keepdims=True); return (x - m) / np.maximum(s, 6), x
def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument("ref"); q.add_argument("cap"); q.add_argument("--crop"); q.add_argument("--start", type=float, help="遊戲第 0 幀在擷取影片的第幾秒；不給就自動找"); q.add_argument("--thr", type=float, default=.45); q.add_argument("--run", type=int, default=20); q.add_argument("--png"); a = q.parse_args()
    A, ra = read(a.ref); B, rb = read(a.cap, a.crop); fr = rate(a.cap); d = lambda i, j: np.sqrt(((A[i] - B[j]) ** 2).mean(-1))
    if a.start is None:                                 # 對齊: 取開頭 20 秒裡變化最大的 60 幀，試每個偏移
        n = min(len(A), int(20 * G)); mv = np.r_[0, np.abs(np.diff(ra[:n], axis=0)).mean(1)]; k = np.sort(np.argsort(-mv)[:60]); best = (9, 0)
        for o in range(-int(2 * fr), max(1, len(B) - int(n / G * fr) // 2)):
            j = o + np.round(k / G * fr).astype(int); u = (j >= 0) & (j < len(B))
            if u.sum() > 30: v = np.median(d(k[u], j[u])); best = min(best, (v, o))
        off = best[1] / fr; print(f"自動對齊：遊戲第 0 幀 = 擷取第 {off:.2f} 秒（差異 {best[0]:.2f}，越小越像）")
        if best[0] > a.thr: print("警告：開頭就不太像。檢查 --crop 或用 --start 指定")
    else: off = a.start
    e = []; drift = 0.
    for i in range(len(A)):
        c = (i / G + off) * fr + drift; j = np.arange(int(round(c)) - 4, int(round(c)) + 5); j = j[(j >= 0) & (j < len(B))]
        if not len(j): break
        v = d(i, j); m = int(v.argmin()); e.append(v[m])
        if v[m] < a.thr: drift += .02 * (j[m] - c)                  # 兩邊時鐘有一點點不同，慢慢跟
    e = np.array(e); bad = np.convolve(e > a.thr, np.ones(a.run), "valid") >= a.run * .9; f = int(np.argmax(bad)) if bad.any() else None
    print(f"比了 {len(e)} 幀，中位差異 {np.median(e):.2f}")
    if f is None: print("沒有找到持續不同的地方")
    else:
        t = (f / G + off); print(f"從遊戲第 {f} 幀開始不同（遊戲 {f / G:.2f} 秒，擷取 {t:.2f} 秒）")
        if a.png: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.ref, "-ss", f"{t:.3f}", "-i", a.cap, "-filter_complex", f"[0]select=eq(n\\,{f}),scale=640:560[a];[1]{('crop=' + a.crop + ',') if a.crop else ''}scale=640:560[b];[a][b]hstack", "-frames:v", "1", a.png])
    return f
if __name__ == "__main__": main()
