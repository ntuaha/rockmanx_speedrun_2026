"""講解影片。make_video.py zh|en 錄影.mkv 狀態.bin 輸出.mp4 [預覽]
錄影 = scripts/record.sh 的結果 (第 k 格 = 按鍵檔第 k 幀)；狀態 = emu/dumpv.c 的輸出 (從第 START 幀起)。旁白: 環境變數 NARRATION / NARRATION_LIST。"""
import sys, os, re, subprocess, wave, json, numpy as np; from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from narrate import Narrator
LG, MKV, DV, OUT = sys.argv[1:5]; PREV = len(sys.argv) > 5; T = lambda z, e: z if LG == "zh" else e; W, HH, FPS, G = 1920, 1080, 30, 60.0988139
INK, Y, MID, SOFT, SLAB, RED, BLUE, GRN = "#111111", "#ffe600", "#5c5c58", "#f1f1ed", "#cfcfc8", "#d01818", "#145cd6", "#147a46"; FC = {}
def F(s, b=False, m=False):
    k = (s, b, m)
    if k not in FC: FC[k] = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono" + ("-Bold" if b else "") + ".ttf", s) if m else ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-" + ("Bold" if b else "Regular") + ".ttc", s, index=3)
    return FC[k]
START = int(open(H + "/../tmp/st/06.at").read().split()[0]); D = np.fromfile(DV, np.uint8).reshape(-1, 192); ff16 = lambda r, a: int(r[a]) | int(r[a + 1]) << 8
HIT = next(i for i in range(len(D)) if ff16(D[i], 174) > 0x500); LAST = len(D); SEC = (START + LAST) / G; tm = T(f"{int(SEC // 60)} 分 {int(SEC % 60)} 秒", f"{int(SEC // 60)} min {int(SEC % 60)} s")
LD = next(i for i in range(HIT + 5, LAST) if bytes(D[i][32:41]) == bytes.fromhex("A4AEA5A899000280F7")); JM = next(i for i in range(HIT + 12, LAST) if ff16(D[i], 160) == 0x2f0)
CH = [T("結果", "Result"), T("遊戲的一生", "Life of a game"), T("一幀", "One frame"), T("正常的一步", "A normal step"), T("寫過頭", "Overflow"), T("走錯路", "Wrong turn"), T("救回來", "Recovery"), T("用手把寫程式", "Writing code"), T("完整看一次", "The run"), T("可利用的管道", "Ways in"), T("真的主機", "Real hardware"), T("來源", "Credits")]
vid = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", MKV], capture_output=True, text=True).stdout.strip().split(","); VW, VH = int(vid[0]), int(vid[1]); _c = {}
def seq(a, b):                 # 解出 a..b 格 (含)
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, a - 1) / G:.4f}", "-i", MKV, "-frames:v", str(b - a + 40), "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    q = np.frombuffer(p, np.uint8).reshape(-1, VH, VW, 3); return [Image.fromarray(q[min(i, len(q) - 1)]) for i in range(b - a + 1)]
def still(k):
    if k not in _c: _c[k] = seq(k, k)[0]
    return _c[k]
N_ = Narrator(LG, FPS)
class Out:
    def __init__(s):
        s.n = 0; s.tl = []; s.k = 0; s.vc = 0
        if not PREV: s.ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-profile:v", "high", "-level", "4.0", "-crf", "20", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", OUT + ".v.mp4"], stdin=subprocess.PIPE)
    def put(s, im, n=1, src=None):
        s.tl.append((n, src)); s.n += n; s.vc += 1
        if PREV:
            if CAP[0] != getattr(s, "lc", None): s.lc = CAP[0]; s.k += 1; s.q = 0       # 每句話存第一張與最後一張
            s.q += 1; im.resize((960, 540)).save(f"{OUT}_{s.k:03d}{'a' if s.q == 1 else 'b'}.png"); return
        raw = im.tobytes(); [s.ff.stdin.write(raw) for _ in range(n)]
    def close(s):
        if PREV: print(s.k, "張", round(s.n / FPS, 1), "秒"); return
        s.ff.stdin.close(); s.ff.wait(); sr = 44100; o = sr // FPS; a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", MKV, "-f", "s16le", "-ac", "2", "-ar", str(sr), "-"], capture_output=True).stdout, np.int16).reshape(-1, 2); buf = np.zeros((s.n * o, 2), np.int16); p = 0; i = 0
        while i < len(s.tl):       # 連續的遊戲片段合成一段聲音，頭尾淡入淡出
            n, src = s.tl[i]
            if src is None: p += n * o; i += 1; continue
            j, tot = i + 1, n
            while j < len(s.tl) and s.tl[j][1] == s.tl[j - 1][1] + 2: tot += s.tl[j][0]; j += 1
            q = int(src / G * sr); m = min(tot * o, len(a) - q); g = a[q:q + m].astype(np.float32); e = min(2000, m // 2); r = np.ones(m); r[:e] = np.linspace(0, 1, e); r[-e:] = np.linspace(1, 0, e); buf[p:p + m] = (g * r[:, None] * .7).astype(np.int16); p += tot * o; i = j
        buf = N_.mix(buf, sr); w = wave.open(OUT + ".wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(buf.tobytes()); w.close()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + ".v.mp4", "-i", OUT + ".wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], check=True); os.remove(OUT + ".v.mp4"); os.remove(OUT + ".wav"); print(OUT, round(s.n / FPS, 1), "秒")
V = Out()
def fit(d, t, w, s, b=False, m=False):
    while d.textlength(t, font=F(s, b, m)) > w and s > 12: s -= 1
    return F(s, b, m)
def wrap(d, t, w, f):
    L, c = [], ""
    for k in (re.findall(r"[\x21-\x7e]+ ?|.", t) if LG == "zh" else [x + " " for x in t.split(" ")]):
        if d.textlength(c + k, font=f) > w and c:
            if k in "，。、：；！？）」": c += k; L.append(c); c = ""; continue
            L.append(c); c = k
        else: c += k
    return L + ([c] if c.strip() else [])
def tx(x, y, s, z=34, c=INK, b=False, m=False, w=None, a="la"):
    return lambda d, im: d.text((x, y), s, font=fit(d, s, w, z, b, m) if w else F(z, b, m), fill=c, anchor=a)
def box(x, y, w, h, title, lines=(), fill="#ffffff", out=INK, ts=34, ls=27, lw=4):
    def f(d, im):
        d.rounded_rectangle((x, y, x + w, y + h), 14, fill=fill, outline=out, width=lw); a, b = ts, ls
        need = lambda a, b: (len(wrap(d, title, w - 44, F(a, True))) * a * 1.4 if title else 0) + sum(len(wrap(d, q, w - 44, F(b))) * b * 1.45 + 5 for q in lines)
        while need(a + 1, b + 1) < h * .8 and a < 52 and b < 44: a += 1; b += 1
        yy = y + (h - need(a, b)) / 2 - 4
        for q in wrap(d, title, w - 44, F(a, True)) if title else []: d.text((x + 22, yy), q, font=F(a, True), fill=INK); yy += a * 1.4
        for t_ in lines:
            for q in wrap(d, t_, w - 44, F(b)): d.text((x + 22, yy), q, font=F(b), fill=INK); yy += b * 1.45
            yy += 5
        return
        for q in wrap(d, title, w - 40, F(ts, True)) if title else []: d.text((x + 20, yy), q, font=F(ts, True), fill=INK); yy += int(ts * 1.4)
        for s in lines:
            for q in wrap(d, s, w - 40, F(ls)): d.text((x + 20, yy), q, font=F(ls), fill=INK if not s.startswith("(") else MID); yy += int(ls * 1.45)
            yy += 5
    return f
def ar(x0, y0, x1, y1, c=INK, w=9):
    def f(d, im):
        a = np.arctan2(y1 - y0, x1 - x0); u, v = np.cos(a), np.sin(a); bx, by = x1 - 26 * u, y1 - 26 * v; d.line((x0, y0, bx, by), fill=c, width=w); d.polygon([(x1, y1), (bx - 16 * v, by + 16 * u), (bx + 16 * v, by - 16 * u)], fill=c)
    return f
def pic(g, x, y, w, h=None): h = h or w * 7 // 8; return lambda d, im: (im.paste(g.resize((VW * 4, VH * 4), 0).resize((w, h), Image.BOX), (x, y)), d.rectangle((x - 3, y - 3, x + w + 2, y + h + 2), outline=INK, width=3))
def cells(x, y, bs, w=92, h=76, hot={}, lab=None, dim=()):       # 記憶體格: hot = {第幾格: 顏色}
    def f(d, im):
        for i, b in enumerate(bs):
            c = hot.get(i); xx = x + i * (w + 6); d.rectangle((xx, y, xx + w, y + h), fill=c or ("#ffffff" if i not in dim else SOFT), outline=INK if i not in dim else SLAB, width=3); s = b if isinstance(b, str) else f"{b:02X}"
            d.text((xx + w / 2, y + h / 2), s, font=F(int(h * .46), True, True), fill="#ffffff" if c in (RED, BLUE) else INK if i not in dim else "#a0a09a", anchor="mm")
            if lab: d.text((xx + w / 2, y + h + 20), lab[i], font=F(21, False, True), fill=MID, anchor="mm")
    return f
PB = [(0x0800, "u"), (0x0400, "d"), (0x0200, "l"), (0x0100, "r")]
def pad(x, y, v, name, s=1.0):       # 超任手把
    def f(d, im):
        R = lambda a, b, c, e: (x + a * s, y + b * s, x + c * s, y + e * s); on = lambda b: Y if v & b else "#5a5a58"
        d.text((x, y - 44 * s), name, font=F(int(28 * s), True), fill=INK); d.text((x + 470 * s, y - 40 * s), f"{v >> 8:02X} {v & 255:02X}", font=F(int(30 * s), True, True), fill=RED if v else MID, anchor="ra")
        for b, a in ((0x20, 60), (0x10, 290)): d.rounded_rectangle(R(a, 0, a + 120, 40), int(14 * s), fill=on(b)); d.text((x + (a + 60) * s, y + 12 * s), "L" if b == 0x20 else "R", font=F(int(18 * s), True), fill=INK if v & b else "#ffffff", anchor="mm")
        d.rounded_rectangle(R(0, 24, 470, 194), int(80 * s), fill="#d9d9d4", outline=INK, width=3)
        cx, cy = 100, 108; d.rectangle(R(cx - 15, cy - 15, cx + 15, cy + 15), fill="#5a5a58")
        for (b, k), q in zip(PB, ((-15, -52, 15, -17), (-15, 17, 15, 52), (-52, -15, -17, 15), (17, -15, 52, 15))): d.rectangle(R(cx + q[0], cy + q[1], cx + q[2], cy + q[3]), fill=on(b))
        for b, a, t in ((0x2000, 185, "SEL"), (0x1000, 240, "START")): d.rounded_rectangle(R(a, 104, a + 44, 122), int(8 * s), fill=on(b)); d.text((x + (a + 22) * s, y + 138 * s), t, font=F(int(13 * s), True), fill=INK, anchor="mm")
        for b, a, e, t in ((0x40, 370, 62, "X"), (0x4000, 325, 104, "Y"), (0x80, 415, 104, "A"), (0x8000, 370, 146, "B")): d.ellipse(R(a - 21, e - 21, a + 21, e + 21), fill=on(b), outline=INK, width=2); d.text((x + a * s, y + e * s), t, font=F(int(20 * s), True), fill=INK if v & b else "#ffffff", anchor="mm")
    return f
CAP = [None]
def page(ch, title, cap, items, tag=""):
    CAP[0] = cap
    im = Image.new("RGB", (W, HH), "#ffffff"); d = ImageDraw.Draw(im); [f(d, im) for f in items]; d.rectangle((0, 0, W, 84), fill=INK); d.text((40, 42), title, font=fit(d, title, 1500, 42, True), fill="#ffffff", anchor="lm")
    if tag: d.text((W - 40, 42), tag, font=F(27, True), fill=Y, anchor="rm")
    d.rectangle((0, 946, W, HH), fill=INK); w = (W - 80) / len(CH)
    for i, c in enumerate(CH): d.rectangle((40 + i * w, 950, 40 + (i + 1) * w - 6, 956), fill=Y if i <= ch else "#4a4a48")
    d.text((40, 962), f"{ch + 1}. {CH[ch]}", font=F(20, True), fill=Y); f = F(38, True); L = wrap(d, cap, W - 80, f)
    if len(L) > 2 or len(L) == 2: f = F(32, True); L = wrap(d, cap, W - 80, f)
    for i, q in enumerate(L[:2]): d.text((40, (1000 if len(L) == 1 else 986) + i * 42), q, font=f, fill="#ffffff")
    return im
def say(ch, title, cap, items, sec=3.0, tag=""): k = N_.say(cap, V.n); V.put(page(ch, title, cap, items, tag), max(int(sec * FPS), k))
def clip(ch, title, cap, a, b, items=lambda f: [], w=1000, x=40, y=106, tag="", minsec=0, hold=True):   # 遊戲以原速播放；旁白沒念完就停在最後一格
    N_.say(cap, V.n); S = seq(a, b); n0 = V.n; im = None
    for f in range(a, b + 1, 2):
        im = page(ch, title, cap, [pic(S[f - a], x, y, w)] + items(f), tag); V.put(im, 1, f)
        if V.n - n0 > minsec * FPS and N_.left(V.n) <= 0: break
    if hold and N_.left(V.n) > 0: V.put(im, N_.left(V.n))
st = lambda f: D[max(0, min(LAST - 1, f - START - 1))]; P1 = lambda f: ff16(st(f), 176); P2 = lambda f: ff16(st(f), 178); ZR = LAST + START
# ---------- 1 結果
t0 = T("ROCKMAN X：只用手把，直接走進結局", "ROCKMAN X: into the ending with controllers only")
clip(0, t0, T(f"這是超級任天堂的洛克人 X。從開機到結局，只用了 {tm}，而且全程只用手把。", f"This is Rockman X on the Super Famicom. From power-on to the ending in {tm}, using nothing but controllers."), ZR + 150, ZR + 900, lambda f: [tx(1090, 200, tm, 76, RED, True, w=780), box(1090, 340, 780, 320, T("從開機到最後一次按鍵", "Power-on to the last input"), [T("在模擬器裡重播按鍵檔", "An input file replayed in an emulator"), T("沒有改記憶體，也沒有改遊戲", "No memory edits, no game changes"), T("還沒有在真的主機上試過", "Not yet tried on a real console")])])
def bars(n):
    R = [(T("一般通關 TAS（美版）", "Normal TAS (US version)"), 1748.45, "29:08"), (T("密碼漏洞 TAS", "Password-glitch TAS"), 1016.88, "16:57"), (T("這一支（日版）", "This run (Japanese version)"), SEC, f"{int(SEC // 60)}:{int(round(SEC % 60)):02d}")]
    return [q for i, (s, v, l) in enumerate(R[:n]) for q in (tx(120, 190 + i * 210, s, 40, INK, True), (lambda i, v, l: lambda d, im: (d.rectangle((120, 250 + i * 210, 120 + v * .85, 340 + i * 210), fill=RED if i == 2 else SLAB), d.text((140 + v * .85, 295 + i * 210), l, font=F(54, True), fill=INK, anchor="lm")))(i, v, l))] + [tx(120, 850, T("都從開機算到最後一次輸入。前兩支出自 TASVideos（5128S、3620S）", "All measured from power-on to last input. First two: TASVideos 5128S, 3620S"), 28, MID)]
say(0, T("和已公開的紀錄比", "Next to published runs"), T("電腦輔助的一般通關，公開紀錄是 29 分 8 秒。利用密碼漏洞的版本，是 16 分 57 秒。", "The published computer-assisted run that plays normally takes 29 minutes 8 seconds. The one using a password glitch takes 16 minutes 57."), bars(3))
say(0, T("沒有作弊碼，也沒有改遊戲", "No cheats, no patched game"), T("遊戲把手把的按鍵，當成程式來執行了。這叫做「任意程式碼執行」，英文縮寫是 ACE。", "The game ran the button presses as if they were a program. That is called arbitrary code execution, or ACE."), [box(140, 240, 480, 330, T("手把", "Controllers"), [T("24 個按鍵，每一幀都能換", "24 buttons, new every frame")], "#ffffff", BLUE), ar(640, 405, 720, 405), box(740, 240, 480, 330, T("記憶體", "Memory"), [T("按鍵存成幾個數字", "Buttons stored as a few numbers")]), ar(1240, 405, 1320, 405, RED), box(1340, 240, 480, 330, T("CPU 執行這些數字", "The CPU runs them"), [T("於是玩家可以寫程式", "So the player can write code")], "#ffffff", RED), tx(960, 720, T("要看懂它，先看遊戲平常怎麼運作", "To see how, look at how a game normally works"), 44, INK, True, a="ma")])
# ---------- 2 遊戲的一生
t1 = T("從開機到結局：遊戲的一生", "Power-on to ending: the life of a game"); LF = [(380, T("標題", "Title"), "00 00 00"), (9650, T("選關", "Stage select"), "02 00 01"), (10300, T("頭目介紹", "Boss intro"), "02 02 14"), (START + 160, T("遊玩", "Play"), "02 04 04"), (ZR + 300, T("結局", "Ending"), "02 00 00")]
def life(hot=-1, vals=True):
    o = []
    for i, (k, n, v) in enumerate(LF):
        x = 50 + i * 372; o += [pic(still(k), x, 170, 332), tx(x + 166, 480, n, 40, RED if i == hot else INK, True, a="ma")]
        if vals: o.append(tx(x + 166, 545, v, 34, BLUE, True, True, a="ma"))
        if i < 4: o.append(ar(x + 336, 315, x + 370, 315, INK, 7))
    return o
say(1, t1, T("每個遊戲都有一生：開機、標題、選關、介紹頭目、遊玩，最後是結局。", "Every game has a life: power-on, title, stage select, boss introduction, play, and finally the ending."), life(vals=False))
say(1, t1, T("遊戲怎麼知道自己在哪個階段？靠記憶體裡的幾個數字。洛克人 X 主要看 $D1 到 $D3 這三格。", "How does it know which stage of life it is in? A few numbers in memory. Rockman X mainly uses three cells, $D1 to $D3."), life() + [tx(50, 610, T("藍色：$D1、$D2、$D3 的實測值（十六進位）", "Blue: measured values of $D1, $D2, $D3 (hexadecimal)"), 28, MID)])
say(1, t1, T("瑪利歐一代更簡單，只看 $0770 這一格：0 是標題，1 是遊玩，2 是結局，3 是遊戲結束。", "The first Super Mario Bros. is simpler. One cell, $0770: 0 is the title, 1 is play, 2 is the ending, 3 is game over."), life() + [cells(560, 660, ["0", "1", "2", "3"], 170, 90, {2: Y}), tx(540, 705, "$0770", 40, INK, True, True, a="rm")] + [tx(645 + i * 176, 770, s, 28, INK, a="ma") for i, s in enumerate([T("標題", "title"), T("遊玩", "play"), T("結局", "ending"), T("結束", "game over")])])
say(1, t1, T("一般玩家要一關一關打，讓遊戲自己走到結局。用 ACE，就是直接改這些數字，或直接叫出結局。", "A normal player beats stage after stage until the game walks to its ending. With ACE you change those numbers, or call the ending directly."), life(4) + [(lambda d, im: d.arc((900, 470, 1760, 860), 20, 160, fill=RED, width=9)), tx(1330, 780, "ACE", 46, RED, True, a="ma")])
# ---------- 3 一幀
t2 = T("一秒 60 次：同一個迴圈", "60 times a second: the same loop")
RX = [(225, 235, T("畫面中斷：搬圖、讀手把", "Interrupt: send picture, read pads"), Y), (235, 366, T("執行遊戲", "Run the game"), "#bcd4ff"), (366, 487, T("空等", "Wait"), SOFT)]; SM = [(241, 250, T("畫面中斷：更新畫面", "Interrupt: update picture"), Y), (250, 255, T("讀手把", "Read pads"), "#ffb0a8"), (255, 293, T("等畫面畫到分數列下面", "Wait for the score bar"), SOFT), (293, 396, T("執行遊戲", "Run the game"), "#bcd4ff"), (396, 503, T("空等", "Wait"), SOFT)]
def loop(hot):
    N = [T("中斷", "Interrupt"), T("送出畫面", "Send picture"), T("讀手把", "Read pads"), T("執行遊戲", "Run the game"), T("空等", "Wait")]; S_ = [T("電視畫完一張圖", "TV finished a picture"), T("趁電視不畫的空檔", "While the TV is not drawing"), T("按鍵變成 0 和 1", "Buttons become 0s and 1s"), T("移動、碰撞、下一張圖", "Move, collide, next picture"), T("直到下一次中斷", "Until the next interrupt")]; o = []
    for i in range(5): o += [box(60 + i * 366, 170, 320, 210, f"{i + 1} {N[i]}", [S_[i]], Y if i == hot else "#ffffff", INK if i == hot else SLAB, 36, 27)] + ([ar(384 + i * 366, 275, 422 + i * 366, 275, INK, 7)] if i < 4 else [])
    return o + [lambda d, im: d.line((1684, 384, 1684, 430, 220, 430, 220, 396), fill=INK, width=7), ar(220, 420, 220, 386, INK, 7)]
def bar(y, seg, name, base, lines=True):
    def f(d, im):
        X = lambda l: 60 + (l - base) * 1800 / 262; d.text((60, y - 52), name, font=F(32, True), fill=INK)
        for a, b, s, c in seg:
            d.rectangle((X(a), y, X(b), y + 100), fill=c, outline=INK, width=3)
            if X(b) - X(a) > 200: d.text(((X(a) + X(b)) / 2, y + 50), s, font=fit(d, s, X(b) - X(a) - 16, 30, True), fill=INK, anchor="mm")
            (a in (250,)) or d.text((X(a), y + 108), str(a if a < 262 else a - 262), font=F(22, True, True), fill=MID)
    return f
say(2, t2, T("把時間放慢。電視一秒畫 60 張圖，每一張叫一幀。每一幀，遊戲都把同樣的五件事做一遍。", "Slow time down. The TV draws 60 pictures a second. Each one is a frame, and in every frame the game does the same five things."), loop(-1) + [pic(still(START + 160), 700, 480, 500)])
for i, s in enumerate([T("第一，電視畫完一張圖，畫面晶片就打斷 CPU，叫它先處理畫面。這叫「中斷」。", "One: when the TV finishes a picture, the video chip interrupts the CPU and tells it to deal with the screen first."),
    T("第二，趁電視沒有在畫，趕快把新的圖案和位置，搬給畫面晶片。", "Two: while the TV is not drawing, quickly copy new graphics and positions to the video chip."),
    T("第三，讀手把。每個按鍵變成一個 0 或 1，存進記憶體。洛克人 X 的 1P 放在 $A7 和 $A8。", "Three: read the controllers. Each button becomes a 0 or a 1, stored in memory. Rockman X keeps player one in $A7 and $A8."),
    T("第四，執行遊戲：移動主角和敵人，檢查有沒有撞到，再準備下一張圖。", "Four: run the game. Move the hero and enemies, check for collisions, and prepare the next picture."),
    T("第五，做完就空等，直到下一次中斷，再從第一件事開始。", "Five: when everything is done, just wait for the next interrupt, then start again from one.")]):
    ex = [pad(420, 580, 0x8100, "1P", 1.3), ar(1060, 690, 1160, 690, BLUE), cells(1190, 650, [0x00, 0x81], 120, 90, {1: Y}, ["$A7", "$A8"])] if i == 2 else [bar(560, RX, T("洛克人 X 實測，數字是電視正在畫的線", "Rockman X, measured. Numbers are TV scan lines"), 225)]; say(2, t2, s, loop(i) + ex)
say(2, T("兩台主機，同一個迴圈", "Two consoles, one loop"), T("瑪利歐一代也是同一個迴圈。差別是：它整個遊戲都在中斷裡面跑；洛克人 X 的中斷只管畫面和手把，遊戲在外面跑。", "Super Mario Bros. runs the same loop. The difference: its whole game runs inside the interrupt. In Rockman X the interrupt only handles picture and pads, and the game runs outside."), [bar(200, SM, T("瑪利歐一代（紅白機）", "Super Mario Bros. (Famicom)"), 241), bar(440, RX, T("洛克人 X（超任）", "Rockman X (Super Famicom)"), 225), tx(60, 640, T("各取正常遊玩的一幀，在模擬器量到的。忙的時候，「執行遊戲」會更長。", "One ordinary frame of each, measured in emulators. Busy frames take longer."), 28, MID), tx(60, 700, T("手把：瑪利歐 $06FC、$06FD；瑪利歐三代 $F7（引用公開說明）；洛克人 X $A7、$A8、$AD、$AE", "Pads: SMB1 $06FC, $06FD. SMB3 $F7 (quoted). Rockman X $A7, $A8, $AD, $AE"), 28, MID)])
# ---------- 4 正常
t3 = T("正常的情況：按鍵 → 記憶體 → 畫面", "Normal: buttons, memory, picture"); wx = lambda f: ff16(st(f), 165)
side = lambda f: [pad(1130, 170, P1(f), T("1P 手把", "Controller 1"), 1.4), tx(1100, 500, T("手把存到 $A7、$A8", "Stored in $A7, $A8"), 32, BLUE, True), cells(1100, 550, [st(f)[7], st(f)[8]], 120, 80, {1: Y}), tx(1100, 690, T("洛克人的 X 座標 $0BAD", "Rockman's X position, $0BAD"), 32, RED, True), tx(1100, 740, f"{wx(f)}", 76, RED, True, True)]
clip(3, t3, T("看一次正常的情況。按住右，手把那一格就有一個 1。遊戲讀到它，就把洛克人的座標加一點。", "Here is normal play. Hold right, and one bit in the controller cell becomes 1. The game reads it and adds a little to Rockman's position."), START + 100, START + 560, side)
clip(3, t3, T("下一幀，畫面晶片照新的座標畫圖。玩家看到畫面，再決定按什麼。遊戲和玩家，就這樣一圈接一圈。", "Next frame, the video chip draws him at the new position. The player sees it and decides what to press. Round and round it goes."), START + 560, START + 1300, side)
# ---------- 5 寫過頭
t4 = T("寫資料時，沒有檢查範圍", "Writing without checking the limit")
say(4, t4, T("漏洞常常從一件小事開始：寫資料的時候，沒有檢查會不會寫過頭。", "Bugs like this often start small: the game writes data without checking whether it has gone too far."), [tx(120, 200, T("瑪利歐一代：下一張圖的更新清單", "Super Mario Bros.: the list of screen updates"), 38, INK, True)] + [(lambda d, im: [d.rectangle((120 + i % 24 * 69, 280 + i // 24 * 80, 182 + i % 24 * 69, 350 + i // 24 * 80), fill=Y if i < 63 else "#ffffff", outline=INK if i < 63 else SLAB, width=3) for i in range(96)]), tx(120, 640, T("清單只有 63 格", "The list has 63 cells"), 36, INK, True)])
say(4, t4, T("瑪利歐一代的更新清單只有 63 格。同一幀發生太多事，寫到 86 格，就蓋到隔壁的資料。", "Mario's update list has 63 cells. Too much happens in one frame, 86 get written, and the neighbours are overwritten."), [tx(120, 200, T("瑪利歐一代：下一張圖的更新清單", "Super Mario Bros.: the list of screen updates"), 38, INK, True)] + [(lambda d, im: [d.rectangle((120 + i % 24 * 69, 280 + i // 24 * 80, 182 + i % 24 * 69, 350 + i // 24 * 80), fill=Y if i < 63 else RED if i < 86 else "#ffffff", outline=INK if i < 86 else SLAB, width=3) for i in range(96)]), tx(120, 640, T("紅色：別人的格子，也被改掉了", "Red: someone else's cells, changed too"), 36, RED, True)])
A0 = START + HIT + 1
clip(4, T("火花山貘關：變暗的房間", "Spark Mandrill's stage: the dark room"), T("洛克人 X 的這一段會變暗，燈光是一個會移動的物件。先往右走，讓它離開畫面；再往回走，它重新出現的瞬間，開槍打它。", "This part of Rockman X goes dark, and the light is a moving object. Walk right until it leaves the screen, walk back, and shoot it the moment it reappears."), A0 - 520, A0 - 2, lambda f: side(f)[:3] + [box(1100, 690, 770, 220, T("燈光物件，編號 37", "Light object, number 37"), [T("出現的位置：x = $05F6，y = $0238", "Appears at x = $05F6, y = $0238")])], minsec=8)
def fill(n):
    def f(d, im):
        for i in range(960): x, y = 90 + i % 60 * 29, 250 + i // 60 * 34; q = i * 4; d.rectangle((x, y, x + 25, y + 29), fill=RED if q < n else BLUE if 0xa4 <= q < 0xb3 else Y if 0x100 <= q < 0x300 else SOFT)
    return [tx(90, 130, T("記憶體 $0000 到 $0EFF（一小格代表 4 byte）", "Memory $0000 to $0EFF (each square is 4 bytes)"), 34, INK, True), tx(90, 185, T("藍：手把　黃：堆疊，CPU 記路的地方　紅：被寫成 FF", "Blue: controllers.  Yellow: stack, where the CPU keeps its way back.  Red: overwritten with FF"), 30, MID), f, tx(1850, 850, T(f"寫了 {n:,} byte", f"{n:,} bytes written"), 44, RED, True, a="ra")]
s = T("被打中的燈要關掉，卻還沒算好長度，就用到一個沒清掉的舊數字。於是從第 0 格開始，寫了三千五百多格，全部變成 FF。", "The lamp has to switch off before it has worked out its length, so it uses a stale leftover number. Starting from cell zero it writes more than three thousand five hundred cells, all FF."); N_.say(s, V.n)
for k in range(0, 91): V.put(page(4, t4, s, fill(min(0xde2, k * 41))), 2)
if N_.left(V.n) > 0: V.put(page(4, t4, s, fill(0xde2)), N_.left(V.n))
# ---------- 6 走錯路
t5 = T("CPU 分不出資料和程式", "The CPU cannot tell data from code")
say(5, t5, T("被蓋掉的，還有 CPU 記路用的紙條：做完這件事，要回到哪裡。這張紙條放在「堆疊」。", "The CPU's way back got overwritten too: the note that says where to return after this job. That note lives on the stack."), [box(120, 230, 780, 480, T("平常", "Normally"), [T("1. 出發前，把回來的位址寫進堆疊", "1. Before leaving, write the return address on the stack"), T("2. 去做事", "2. Do the job"), T("3. 讀出位址，回去", "3. Read it and go back")], ls=34), box(1020, 230, 780, 480, T("現在", "Now"), [T("堆疊裡全是 FF", "The stack is all FF"), T("位址變成 FFFF", "The address reads FFFF"), T("CPU 走到記憶體最前面", "The CPU lands at the very start of memory")], "#fff1f0", RED, ls=34)])
row = ["FF"] * 7 + ["20", "DA", "FF", "FF"]
say(5, t5, T("CPU 不會覺得奇怪。FF 剛好也是一個指令，所以它一格一格執行下去，直到走到 $A8。", "The CPU does not find this odd. FF happens to be a valid instruction, so it keeps going, cell after cell, until it reaches $A8."), [cells(120, 330, row, 140, 110, {8: RED}, ["$0000", "...", "", "", "", "", "...", "$A7", "$A8", "$A9", "$AA"]), ar(150, 270, 1330, 270, RED), tx(150, 200, T("CPU 往右走", "CPU moves right"), 34, RED, True), tx(120, 560, T("FF 是「減法」指令，一次吃掉 4 格", "FF is a subtract instruction, 4 cells long"), 36), pad(1180, 640, 0xda20, T("$A8 是什麼？1P 手把", "What is $A8? Controller 1"), 1.35)])
say(5, t5, T("$A8 放的是 1P 手把的按鍵。從這一刻起，按什麼，CPU 就執行什麼。", "$A8 holds player one's buttons. From this moment, whatever is pressed is what the CPU runs."), [pad(160, 300, 0xda20, T("1P 手把", "Controller 1"), 1.6), ar(960, 450, 1080, 450, BLUE), cells(1110, 390, [0x20, 0xda], 150, 120, {1: RED}, ["$A7", "$A8"]), box(1110, 620, 680, 200, T("DA 也是一個指令", "DA is an instruction too"), [T("對 CPU 來說，按鍵和程式長得一樣", "To the CPU, buttons and code look the same")], "#fff1f0", RED)])
# ---------- 7 救回來
t6 = T("遊戲當掉了，但中斷還活著", "The game crashed, but the interrupt is alive")
say(6, t6, T("可是還不能用。遊戲其實已經當掉，手把也不再更新，只能執行最後一次的按鍵。", "But it is not usable yet. The game has really crashed and the controllers stop updating, so only the last buttons remain."), [pic(still(A0 + 5), 120, 180, 760), box(960, 240, 840, 420, T("壞掉的東西", "What broke"), [T("「畫面待辦數量」也被寫成 FF", "The count of pending screen updates is FF too"), T("中斷以為有很多圖要送，送到一半卡住", "The interrupt thinks there is lots to send and gets stuck"), T("卡在讀手把之前，所以手把不更新", "It is stuck before the pad read, so pads never update")], "#fff1f0", RED, ls=32)])
def stack(f, cap=None):
    q = ff16(st(f), 160); fr = f - A0
    def g(d, im):
        X = lambda v: 200 + (0x130 - v) * 10.6
        d.rectangle((X(0x130), 420, X(0xa0), 520), fill=SOFT, outline=INK, width=3); d.rectangle((X(0x12a), 420, X(q), 520), fill=RED); d.rectangle((X(0xa4), 400, X(0xa2), 540), fill=BLUE); d.text((X(0xa3), 370), T("卡住的原因 $A2–$A4", "the blocker, $A2-$A4"), font=F(30, True), fill=BLUE, anchor="ra"); d.text((X(q), 560), f"S = ${q:04X}", font=F(36, True, True), fill=RED, anchor="ma")
    return [g, tx(200, 200, T(f"當掉後第 {fr} 幀", f"Frame {fr} after the crash"), 56, INK, True), tx(200, 290, T("堆疊每被打斷一次，就往右多用 17 格", "Each interrupt uses up 17 more stack cells"), 34, MID)]
s = T("救星是畫面中斷。它每一幀都闖進來，又卡住，每次多用掉 17 格堆疊。大約十幀後，堆疊剛好蓋到害它卡住的那幾格，把它清成 0。", "The rescue is the interrupt itself. Every frame it barges in, gets stuck, and eats 17 more stack cells. After about ten frames the stack covers the very cells that block it, and sets them to zero."); N_.say(s, V.n); end = START + JM; seqf = list(range(A0, A0 + 11)); need = max(1, int(np.ceil(max(N_.left(V.n), 200) / len(seqf))))
for f in seqf: V.put(page(6, t6, s, stack(f)), need)
M12 = [f"${a:02X}" for a in range(0xa7, 0xb3)]; own = {0: "#ffd9d5", 1: "#ffd9d5", 6: "#d5e3ff", 7: "#d5e3ff"}
def mem(f, extra=True):
    r = st(f); o = [pad(120, 170, P1(f), T("1P 手把", "Controller 1"), 1.25), pad(1140, 170, P2(f), T("2P 手把", "Controller 2"), 1.25), tx(120, 455, T("CPU 正在執行的地方：$A7–$B2，紅＝1P，藍＝2P", "Where the CPU runs: $A7-$B2, red = pad 1, blue = pad 2"), 30, INK, True), cells(120, 505, list(r[7:19]), 132, 78, own, M12)]
    if extra: o += [tx(120, 640, T("寫出來的程式：$0200–$020F", "The code being written: $0200-$020F"), 30, INK, True), cells(120, 690, ["" if b == 255 else f"{b:02X}" for b in r[32:48]], 98, 78, {i: Y for i in range(16) if r[32 + i] != 255}, [f"{i:02X}" for i in range(16)])]
    return o
say(6, t6, T("手把又能讀了。接下來用幾組按鍵，拼出很短的指令，讓 CPU 在手把這幾格裡原地繞圈，等我們的下一步。", "The controllers work again. A few button patterns spell a very short program that keeps the CPU circling inside the controller cells, waiting for our next move."), mem(START + JM + 3, False) + [box(120, 650, 1100, 200, T("80 FE ＝ 原地重複", "80 FE = branch to itself"), [T("2P 同時按 8 個鍵，數字就是 FE 80。上下同按，一般手把做不到，要用程式送", "Eight buttons at once on pad 2 give FE 80. That includes Up+Down, so a program has to send it")])])
# ---------- 8 寫程式
t7 = T("用按鍵當指令，一格一格寫", "Buttons as instructions, one cell at a time")
def run(cap, a, b, hold):
    N_.say(cap, V.n); n = b - a + 1; k = max(hold, int(np.ceil(max(N_.left(V.n), 60) / n)))
    for f in range(a, b + 1): V.put(page(7, t7, cap, mem(f), T(f"第 {f:,} 幀", f"frame {f:,}")), k)
say(7, t7, T("每一組按鍵都是指令。像 99、一個位址，意思是：把手上的數字，存到那個位址附近。", "Each pattern is an instruction. 99 plus an address means: store the number in hand near that address."), mem(next(f for f in range(START + JM + 5, START + LD) if P1(f) >> 8 == 0x99)))
run(T(f"大約每九幀寫好一格。{LD - JM} 幀之後，九格的小程式就完成了。", f"It takes about nine frames per cell. After {LD - JM} frames, a nine-cell program is ready."), START + JM + 5, START + LD + 2, 3)
say(7, T("載入器：讓寫程式快九倍", "A loader makes it nine times faster"), T("這個小程式叫載入器。它一直重複一件事：從 1P 讀一個數字，從 2P 讀要放在哪一格，然後存進去。", "This little program is a loader. It repeats one thing: read a number from pad 1, read a position from pad 2, and store it."), [cells(120, 190, ["A4", "AE", "A5", "A8", "99", "00", "02", "80", "F7"], 170, 96, {0: "#d5e3ff", 1: "#d5e3ff", 2: "#ffd9d5", 3: "#ffd9d5", 4: Y, 5: Y, 6: Y}), box(120, 380, 390, 260, T("放哪一格", "Where"), [T("LDY $AE：讀 2P", "LDY $AE: read pad 2")], "#d5e3ff", BLUE), box(530, 380, 390, 260, T("放什麼", "What"), [T("LDA $A8：讀 1P", "LDA $A8: read pad 1")], "#ffd9d5", RED), box(940, 380, 460, 260, T("存起來", "Store"), ["STA $0200,Y"], Y), box(1420, 380, 380, 260, T("再來一次", "Again"), [T("BRA：回到開頭", "BRA: back to the start")])])
s = T("現在每一幀就能寫一格。98 格的程式，不到兩秒就寫完。", "Now it writes one cell every frame. A 98-cell program is done in under two seconds."); N_.say(s, V.n); fs = list(range(START + LD + 3, START + LAST)); k = max(1, int(np.ceil(max(N_.left(V.n), 150) / len(fs))))
wn = lambda f: {(P2(g) >> 8) - 0x10 for g in fs if g <= f and 0x10 <= P2(g) >> 8 < 0x72 and st(f)[32 + (P2(g) >> 8)] == P1(g) >> 8}   # 已經寫好的格子
for f in fs: r = st(f); V.put(page(7, t7, s, [pad(120, 170, P1(f), T("1P：數字", "Pad 1: the number"), 1.0), pad(760, 170, P2(f), T("2P：位置", "Pad 2: the position"), 1.0), tx(1400, 230, f"$02{P2(f) >> 8:02X} = {P1(f) >> 8:02X}" if 0x10 <= P2(f) >> 8 < 0x72 else "", 52, RED, True, True)] + [cells(120, 420 + j * 76, [f"{b:02X}" if i + j * 16 in wn(f) else "" for i, b in enumerate(r[48 + j * 16:64 + j * 16])], 98, 62, {i: Y for i in range(16) if i + j * 16 in wn(f)}) for j in range(6)], T(f"第 {f:,} 幀", f"frame {f:,}")), k)
say(7, T("這 98 格做什麼", "What the 98 cells do"), T("這段程式做三件事：把弄亂的記憶體清乾淨，把遊戲的工作表指到結局，再把控制權還給遊戲。", "The program does three things: clean up the memory, point the game's job list at the ending, and hand control back to the game."), [box(100, 260, 540, 400, T("1 打掃", "1 Clean up"), [T("把 $0000–$00FF、$0300–$0E23 清成 0", "Zero $0000-$00FF and $0300-$0E23")], ls=32), ar(652, 460, 688, 460), box(700, 260, 540, 400, T("2 改工作表", "2 Edit the job list"), [T("工作 0 ＝ $80:9C78，遊戲自己的結局程式", "Job 0 = $80:9C78, the game's own ending code")], Y, ls=32), ar(1252, 460, 1288, 460), box(1300, 260, 520, 400, T("3 還回去", "3 Hand back"), [T("JMP 到 $80:8099，遊戲平常的排程", "JMP to $80:8099, the normal scheduler")], ls=32)])
# ---------- 9 完整
t8 = T("實際的樣子", "What it looks like")
clip(8, t8, T("完整看一次，原速。左邊是遊戲，右邊是手把。", "Now the whole thing at real speed. The game on the left, the controllers on the right."), A0 - 240, ZR + 60, lambda f: [pad(1120, 190, P1(f) if f < ZR else 0, "1P", 1.45), pad(1120, 560, P2(f) if f < ZR else 0, "2P", 1.45)], w=1000, minsec=(ZR + 60 - A0 + 240) / G - .2, tag=T("原速", "real time"))
clip(8, t8, T("畫面只剩一種顏色的那幾秒，就是在用手把寫程式。寫完，西格瑪的要塞就爆炸了。", "Those seconds of plain colour are the program being written. When it is done, Sigma's fortress blows up."), ZR + 60, ZR + 900, lambda f: [box(1090, 300, 780, 300, T("最後一次按鍵", "Last input"), [T(f"第 {ZR:,} 幀，{tm}", f"Frame {ZR:,}, {tm}"), T("之後全是遊戲自己播放", "Everything after this is the game itself")])], minsec=9)
clip(8, t8, T("後面的演員表和製作名單，也全部正常播完。", "The cast roll and staff credits then play all the way through."), ZR + 7600, ZR + 8300, minsec=5)
# ---------- 10 管道
t9 = T("三步，和每一步可以利用的管道", "Three steps, and the ways into each"); O_, Q_ = T("實測", "measured"), T("轉述", "quoted")
def table(rows, hdr):
    def f(d, im):
        y = 120; X = [50, 440, 1020, 1735]
        for i, h in enumerate(hdr): d.text((X[i], y), h, font=F(30, True), fill=MID)
        y += 54
        for r in rows:
            L = [wrap(d, r[i], (X[i + 1] - X[i] - 30), F(32, i == 0)) for i in range(3)]; h = max(len(q) for q in L) * 46 + 34; d.line((50, y, 1870, y), fill=SLAB, width=2)
            for i, q in enumerate(L): [d.text((X[i], y + 16 + j * 46), z, font=F(32, i == 0), fill=INK) for j, z in enumerate(q)]
            d.text((X[3], y + 18), r[3], font=F(26, True), fill=GRN if r[3] == O_ else MID); y += h
    return [f]
HD = [T("管道", "Way in"), T("機制", "How it works"), T("例子", "Example"), ""]
say(9, t9, T("整理一下。要做到 ACE，通常有三步：弄壞資料、讓 CPU 走錯路、走到我們能控制的地方。", "To sum up, ACE usually takes three steps: corrupt some data, send the CPU the wrong way, and have it arrive somewhere we control."), [box(80, 280, 540, 340, T("1 弄壞資料", "1 Corrupt data"), [T("寫過頭、用到舊的數字", "Writing too far, using stale numbers")], ls=34), ar(632, 450, 688, 450), box(700, 280, 540, 340, T("2 走錯路", "2 Wrong turn"), [T("返回位址、跳轉表、堆疊", "Return address, jump table, stack")], ls=34), ar(1252, 450, 1308, 450), box(1320, 280, 520, 340, T("3 能控制的地方", "3 A place we control"), [T("手把、敵人和磚塊的座標", "Pads, positions of things")], Y, ls=34)])
say(9, T("第一步：弄壞資料", "Step 1: corrupt data"), T("弄壞資料的方法，有清單寫過頭、用到沒清掉的舊數字，還有碰到不該出現的圖塊。", "Ways to corrupt data: overflowing a list, using a stale number, or touching a tile that should not exist."), table([(T("清單寫過頭", "List overflow"), T("沒有檢查清單滿了沒", "Nobody checks if the list is full"), T("瑪利歐一代：$0301 的清單 63 格，寫到 86", "SMB1: 63-cell list at $0301 gets 86"), O_), (T("沒清掉的舊數字", "Stale value"), T("拿上一次留下的數字當長度或編號", "A leftover is used as a length or index"), T("洛克人 X：$36 留著 A604，當成長度", "Rockman X: $36 still holds A604, used as a length"), O_), (T("物件清單越界", "Object list overflow"), T("敵人死亡時產生太多物件", "A dying enemy spawns too many objects"), T("洛克人 X：$1928 清單，Akiteru 2025 年公開", "Rockman X: list at $1928, posted by Akiteru in 2025"), Q_), (T("異常圖塊", "Glitch tile"), T("碰到後，改到地圖以外的記憶體", "Touching it changes memory outside the map"), T("瑪利歐三代：看不見的音符磚", "SMB3: an invisible note block"), Q_)], HD))
say(9, T("第二步：讓 CPU 走錯路", "Step 2: send the CPU the wrong way"), T("讓 CPU 走錯路的方法，有蓋掉返回位址、讓跳轉表讀到範圍外，還有把堆疊用光。", "Ways to misdirect the CPU: overwrite a return address, read past the end of a jump table, or run the stack out."), table([(T("蓋掉返回位址", "Return address"), T("做完工作，回到錯的地方", "The job ends and returns to the wrong place"), T("瑪利歐一代：$01F7 變 0。洛克人 X：堆疊全變 FF", "SMB1: $01F7 becomes 0. Rockman X: whole stack is FF"), O_), (T("跳轉表越界", "Jump table"), T("編號太大，讀到表格後面的資料當位址", "Index too large, data after the table is used as an address"), T("瑪利歐一代 1-2：$0772 變成 6，表格只到 3", "SMB1 1-2 route: $0772 becomes 6, table ends at 3"), O_), (T("堆疊用光", "Stack overflow"), T("一直借位置不還，蓋到別的資料", "Space is taken and never returned"), T("瑪利歐三代：之後從 $0081 開始執行", "SMB3: execution then starts at $0081"), Q_), (T("當機後的中斷", "Interrupt after a crash"), T("主程式死了，中斷每幀還會來", "The main program is dead, the interrupt still comes"), T("洛克人 X：每幀推 17 格，救回手把", "Rockman X: 17 cells a frame, brings the pads back"), O_)], HD))
say(9, T("第三步：走到能控制的地方", "Step 3: arrive somewhere we control"), T("最後要走到能控制的資料。最直接的是手把，也可以用敵人和磚塊的座標。", "Finally, arrive at data the player controls. Pads are the most direct. Positions of enemies and blocks work too."), table([(T("手把", "Controllers"), T("按鍵直接變成指令或位址", "Buttons become instructions or addresses"), T("洛克人 X：$A7–$B2。瑪利歐一代：$074A、$074B", "Rockman X: $A7-$B2. SMB1: $074A, $074B"), O_), (T("物件座標", "Object positions"), T("東西站在哪裡，數字就是多少", "Where a thing stands sets the number"), T("瑪利歐一代：金幣磚的座標拼成 JMP。三代：烏龜的座標", "SMB1: coin-block positions spell JMP. SMB3: Koopa positions"), T("都有", "both")), (T("沒接東西的位址", "Unconnected addresses"), T("讀到的是線路上殘留的值", "Reads return what is left on the wires"), T("洛克人 X：救回手把那一幀走過 $5C:5C5C", "Rockman X: passes through $5C:5C5C during recovery"), O_), (T("對照：密碼漏洞", "Compare: password"), T("不是 ACE。遊戲誤以為八關都破了", "Not ACE. The game thinks all 8 stages are beaten"), T("洛克人 X：TASVideos 3620S", "Rockman X: TASVideos 3620S"), Q_)], HD))
# ---------- 11 主機
t10 = T("下一步：接到真的主機", "Next: a real console")
say(10, T("目前的限制", "Current limits"), T("目前只在 BizHawk 的一種模擬核心成功。差兩個時鐘，就會失敗；換另一個核心，連選關都對不上。真的主機還沒有試過。", "So far it works on one emulator core in BizHawk. Being two clock ticks off makes it fail, and another core already loses sync at stage select. No real console has been tried."), [box(120, 240, 800, 420, T("已確認", "Confirmed"), [T("BizHawk，BSNESv115+ 核心", "BizHawk, BSNESv115+ core"), T("從開機播到製作名單結束", "Power-on to the end of the credits"), T("沒有改記憶體", "No memory edits")], "#eefaf2", GRN, ls=34), box(1000, 240, 800, 420, T("還沒有", "Not yet"), [T("Snes9x 核心：開場後選到別的關", "Snes9x core: ends up in another stage"), T("真的超級任天堂", "A real Super Famicom"), T("副廠相容主機", "Clone consoles")], "#fff1f0", RED, ls=34)])
def chain(hot):
    N = [(T("電腦", "PC"), T("按鍵檔", "input file")), ("Arduino", T("假裝是兩支手把", "pretends to be two pads")), (T("主機", "Console"), T("1P＋2P 接孔", "ports 1 and 2")), (T("AV 轉 HDMI", "AV to HDMI"), T("影像和聲音", "picture and sound")), (T("擷取卡", "Capture card"), T("送回電腦", "back to the PC"))]; o = []
    for i, (a, b) in enumerate(N): o += [box(60 + i * 368, 280, 320, 230, a, [b], Y if i in hot else "#ffffff", ts=38, ls=29)] + ([ar(384 + i * 368, 395, 424 + i * 368, 395)] if i < 4 else [])
    return o + [lambda d, im: d.line((1692, 514, 1692, 600, 220, 600, 220, 530), fill=BLUE, width=8), ar(220, 580, 220, 518, BLUE, 8), tx(956, 620, T("比對：從哪一幀開始不一樣？", "Compare: which frame differs first?"), 36, BLUE, True, a="ma")]
say(10, t10, T("做法是：電腦把按鍵送給 Arduino，Arduino 假裝成兩支手把。主機每讀一次手把，它就送出下一筆。", "The plan: the PC sends inputs to an Arduino, which pretends to be two controllers. Each time the console reads the pads, it hands over the next entry."), chain((0, 1, 2)))
say(10, t10, T("畫面和聲音先轉成 HDMI，再用擷取卡送回電腦，找出是從哪一幀開始不一樣。零件和接線寫在網站上，還沒有實際做過。", "Picture and sound go to HDMI, then a capture card brings them back to the PC to find the first frame that differs. Parts and wiring are on the website. None of it has been built yet."), chain((2, 3, 4)))
# ---------- 12 來源
say(11, T("來源", "Credits"), T("開場的按鍵，來自 TASVideos 9806 號作品，謝謝作者。燈光這個溢位，我們沒查到有人公開過；沒查到，不代表沒有。", "The opening inputs come from TASVideos submission 9806, with thanks to its authors. As for the light overflow, we found no earlier public report of it, which does not mean there is none."), [box(120, 170, 1680, 640, T("感謝", "Thanks"), [T("開場按鍵：TASVideos 9806S 的作者", "Opening inputs: the authors of TASVideos 9806S"), T("洛克人 X 的另一個溢位：Akiteru，TASVideos 論壇，2025 年", "Another Rockman X overflow: Akiteru, TASVideos forum, 2025"), T("比較用的紀錄：nrg_zam（5128S）、FractalFusion（3620S）", "Runs used for comparison: nrg_zam (5128S), FractalFusion (3620S)"), T("瑪利歐三代的機制：TASVideos 4961S", "SMB3 mechanism: TASVideos 4961S"), T("模擬器：BizHawk", "Emulator: BizHawk"), T("程式、旁白、影片由 AI 協助製作", "Code, narration and video made with AI assistance"), T("ROCKMAN X © CAPCOM。這裡不提供 ROM", "ROCKMAN X © CAPCOM. No ROM is provided")], ls=34)], 6)
V.close()
if not PREV: N_.save(OUT + ".json")
