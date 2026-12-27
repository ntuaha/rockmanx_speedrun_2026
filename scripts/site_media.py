"""從講解影片切出網站短片，並產生封面。site_media.py 錄影.mkv 狀態.bin 起始幀.at"""
import json, subprocess, sys, os
import numpy as np
M = "site/media/"; mkv, dv, at = sys.argv[1:4]; G = 60.0988139; LAST = int(open(at).read().split()[0]) + len(np.fromfile(dv, np.uint8)) // 192
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
KEY = {"zh": {"dark": ("洛克人 X 的這一段", "被打中的燈"), "fill": ("被打中的燈", "被蓋掉的"), "rescue": ("救星是", "手把又能讀了"), "loader": ("大約每九幀", "這個小程式"), "payload": ("現在每一幀", "這段程式做")},
       "en": {"dark": ("This part of Rockman", "The lamp has"), "fill": ("The lamp has", "The CPU's way"), "rescue": ("The rescue is", "The controllers work"), "loader": ("It takes about", "This little program"), "payload": ("Now it writes", "The program does")}}
enc = ["-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", 23, "-preset", "slow", "-movflags", "+faststart"]
poster = lambda n, t: ff("-ss", t, "-i", M + n + ".mp4", "-frames:v", 1, "-q:v", 3, M + n + ".jpg")
for l in ("zh", "en"):
    v = f"video/rockmanx_ace_{l}.mp4"; J = json.load(open(v + ".json")); t = lambda k: next(a for a, x in J if x.startswith(k)) - .12
    for n, (a, b) in KEY[l].items(): ff("-ss", f"{t(a):.2f}", "-t", f"{t(b) - t(a) - .1:.2f}", "-i", v, "-an", "-vf", "scale=1280:-2:flags=lanczos", *enc, M + f"{n}_{l}.mp4"); poster(f"{n}_{l}", 3)
    ff("-i", v, "-c", "copy", "-movflags", "+faststart", M + f"rockmanx_ace_{l}.mp4"); poster(f"rockmanx_ace_{l}", 4)
ff("-ss", (LAST - 400) / G, "-t", 14, "-i", mkv, "-an", "-vf", "scale=1024:896:flags=neighbor,scale=1024:784:flags=lanczos,fps=30", *enc, M + "teaser.mp4"); poster("teaser", 11.5)
if os.path.exists("video/rockmanx_ace_uncut.mp4"): ff("-i", "video/rockmanx_ace_uncut.mp4", "-c", "copy", "-movflags", "+faststart", M + "rockmanx_ace_uncut.mp4"); poster("rockmanx_ace_uncut", LAST / G + 5)
