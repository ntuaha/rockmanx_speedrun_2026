"""ACE 示範影片。make_demo_video.py zh|en 三段接起來的錄影.mkv 狀態.bin 輸出.mp4 [預覽]：沿用 make_video.py 的畫面工具"""
import os; H0 = os.path.dirname(os.path.abspath(__file__)); __file__ = H0 + "/make_video.py"
exec(open(__file__).read().split("# ---------- 1 結果")[0])
CH = [T("還能做什麼", "What else?"), T("怎麼送程式", "Sending code"), T("全裝備", "Full equipment"), T("改遊戲規則", "Changing the rules"), T("自己的遊戲", "Our own game"), T("限制", "Limits")]
g = lambda f: f; m_ = lambda f: 15064 + f; s_ = lambda f: 15064 + 14732 + f        # 三段錄影各自的幀數 → 接起來的位置
def side(title, lines, col=INK): return [box(1090, 130, 780, 560, title, lines, "#ffffff", col, 44, 32)]
def when(f, a, b): return a <= f < b
c = lambda ch, t, cap, a, b, it, **k: clip(ch, t, cap, a, b, it if callable(it) else (lambda f: it), **k)
# 1
t = T("ROCKMAN X：除了破關，還能做什麼？", "ROCKMAN X: what else can it do?")
say(0, t, T("上一支影片，我們用手把按鍵寫程式，直接叫出結局。但既然能執行任何程式，就不只能破關。這裡有三個例子。", "In the last video we wrote code with button presses and called up the ending. But if any code can run, the ending is only one choice. Here are three others."),
    [pic(still(k), 60 + i * 610, 200, 570) for i, k in enumerate((g(13720), m_(13500), s_(13700)))] + [tx(345 + i * 610, 730, q, 42, INK, True, a="ma") for i, q in enumerate((T("1. 全裝備", "1. Full equipment"), T("2. 改遊戲規則", "2. Change the rules"), T("3. 自己寫的遊戲", "3. Our own game")))] + [tx(960, 830, T("三段都從開機開始，全程只有手把輸入", "All three start at power-on and use controller input only"), 34, MID, a="ma")])
# 2
t = T("先裝一個比較快的載入器", "First, a faster loader")
c(1, t, T("前面和破關那次完全一樣：打壞一盞燈，讓 CPU 跑進手把資料，再寫出一個小載入器。", "The start is the same as before: shoot a lamp, send the CPU into the controller data, and type in a tiny loader."), g(12200), g(12640), side(T("第一段載入器", "Loader 1"), [T("9 byte，每幀收 1 byte", "9 bytes, takes 1 byte per frame"), T("這次用它送進第二段載入器", "This time it brings in loader 2")]))
say(1, t, T("第二段載入器同時讀兩支手把，每幀收三個 byte，速度是三倍。之後想執行什麼，就送什麼。", "Loader 2 reads both controllers and takes three bytes per frame, three times as fast. After that, we can send whatever we want to run."),
    [box(100, 170, 800, 300, T("第一段：9 byte", "Loader 1: 9 bytes"), [T("每幀 1 byte", "1 byte per frame")]), box(1020, 170, 800, 300, T("第二段：127 byte", "Loader 2: 127 bytes"), [T("每幀 3 byte，約每秒 180 byte", "3 bytes per frame, about 180 per second")], Y), ar(910, 320, 1008, 320)]
    + [q for i, (a, n) in enumerate(((T("全裝備", "Full equipment"), 150), (T("改規則", "Changing the rules"), 477), (T("貪食蛇", "Snake"), 1284))) for q in (tx(120, 545 + i * 120, a, 36, INK, True), (lambda i, n: lambda d, im: (d.rectangle((560, 540 + i * 120, 560 + n * .8, 605 + i * 120), fill=RED), d.text((580 + n * .8, 572 + i * 120), T(f"{n:,} byte，{n / 3 / G:.1f} 秒", f"{n:,} bytes, {n / 3 / G:.1f} s"), font=F(34, True), fill=INK, anchor="lm")))(i, n))])
# 3
t = T("示範一：全裝備", "Demo 1: full equipment")
eq = side(T("改了哪些記憶體", "Memory we filled in"), [T("$1F88 起：八種武器全滿", "From $1F88: all eight weapons, full"), T("$1F99：四件裝甲", "$1F99: four armour parts"), T("$1F83–86：四個血罐", "$1F83–86: four sub tanks"), T("$1F9A：血量上限 32", "$1F9A: maximum health 32"), T("$1F7E：波動拳", "$1F7E: Hadouken")])
c(2, t, T("第一個，把裝備欄全部填滿，再把遊戲送回選關畫面。後面就是正常的遊戲，想玩哪一關都可以。", "First, fill in every item, then send the game back to stage select. From there it is the normal game, and any stage is open."), g(12700), g(13150), eq)
c(2, t, T("八種武器、四個血罐、九條命，全部都在。", "Eight weapons, four sub tanks and nine lives, all there."), g(13330), g(13540), eq)
c(2, t, T("集氣炮也是強化過的版本。", "The charged shot is the upgraded one."), g(13640), g(13775), eq, minsec=2.2)
c(2, t, T("連隱藏招式波動拳，也能直接用。", "Even the hidden Hadouken works right away."), g(13776), g(13900), eq, minsec=2)
c(2, t, T("這些變數的位置，是從遊戲自己的密碼檢查程式找到的。", "We found these addresses in the game's own password code."), g(13900), g(14900), eq, minsec=7)
# 4
t = T("示範二：一邊玩，一邊改規則", "Demo 2: changing the rules while playing")
c(3, t, T("第二個更有意思。遊戲照常進行，但每一幀都會多執行一段我們的程式。", "The second is more interesting. The game runs as usual, but every frame it also runs a piece of our code."), m_(13000), m_(13600), side(T("我們的程式每幀做三件事", "Our code does three things per frame"), [T("按住上：往上飛", "Hold Up: fly"), T("血量補滿：打不死", "Refill health: no dying from hits"), T("換掉 X 的顏色", "Change X's colours")]))
def jobs(d, im):
    for i in range(7):
        x = 110 + i * 246; h = i == 5; d.rounded_rectangle((x, 300, x + 226, 480), 12, fill=Y if h else "#ffffff", outline=RED if h else INK, width=6 if h else 3); d.text((x + 113, 350), T(f"工作 {i}", f"Job {i}"), font=F(34, True), fill=INK, anchor="mm"); d.text((x + 113, 420), T("我們的程式", "our code") if h else T("遊戲", "game") if i != 5 else "", font=F(30, h), fill=RED if h else MID, anchor="mm")
say(3, t, T("洛克人 X 有一張工作表，每一幀從頭跑到尾。其中第 5 格在我們檢查的關卡裡都是空的，我們就把程式掛在那裡。", "Rockman X keeps a job list and runs through it every frame. Job 5 was empty in every stage we checked, so we put our code there."), [tx(110, 200, T("遊戲每一幀執行的工作表（$0030 起，每格 16 byte）", "The job list the game runs each frame (from $0030, 16 bytes each)"), 34, INK, True), jobs, box(110, 580, 1700, 220, "", [T("第 5 格只放 9 byte：呼叫放在 $7FF000 的 285 byte 主程式，然後把控制權還給遊戲。", "Job 5 holds just 9 bytes: call the 285-byte main code at $7FF000, then hand control back to the game.")])])
c(3, t, T("所以敵人、音樂和關卡都還是原來的，只有規則變了：會飛、不扣血，還會變色。", "So the enemies, music and stage are all original. Only the rules changed: flying, no damage, and shifting colours."), m_(13600), m_(14650), side(T("這等於", "In effect"), [T("用手把替遊戲裝上修改程式", "Installing a mod using only controllers"), T("沒有改卡帶", "The cartridge is untouched"), T("關機就消失", "Gone when the power goes off")]), minsec=12)
# 5
t = T("示範三：在洛克人裡玩貪食蛇", "Demo 3: Snake inside Rockman X")
c(4, t, T("第三個，完全不用洛克人的程式。畫面、字型和規則都是我們自己寫的，一共 1284 個 byte。", "The third uses none of Rockman's code. Graphics, font and rules are all our own, 1284 bytes in total."), s_(13030), s_(13500), side(T("送進去的內容", "What we sent"), [T("遊戲程式", "Game code"), T("自己畫的圖和字型", "Our own tiles and font"), T("顏色和文字", "Colours and text")]))
c(4, t, T("送完之後，手把又變回手把。蛇由電腦腳本操作，按鍵一樣存在按鍵檔裡。", "Once it is loaded, the controller is just a controller again. A script steers the snake, and its presses are in the input file too."), s_(13500), s_(14560), side(T("現在主機在做的事", "What the console is doing now"), [T("洛克人 X 已經停止執行", "Rockman X is no longer running"), T("1P 手把控制方向", "Pad 1 steers the snake")]), minsec=17)
# 6
t = T("限制", "Limits")
say(5, t, T("三段都在 BizHawk 模擬器從開機重播成功，還沒有在真的主機上試過。按鍵檔和程式碼都放在網站上。", "All three replay from power-on in the BizHawk emulator. None has been tried on a real console yet. The input files and source code are on the website."), [box(110, 190, 820, 440, T("已確認", "Confirmed"), [T("BizHawk，BSNESv115+ 核心", "BizHawk, BSNESv115+ core"), T("三個按鍵檔都從開機重播過", "All three files replayed from power-on")], "#ffffff", GRN), box(990, 190, 820, 440, T("還沒確認", "Not confirmed"), [T("真的主機", "A real console"), T("其他模擬核心", "Other emulator cores")], "#ffffff", RED), tx(960, 740, "ntuaha.github.io/rockmanx_speedrun_2026", 40, INK, True, a="ma"), tx(960, 820, T("開場按鍵：TASVideos 9806S（EZGames69、warmCabin）", "Opening inputs: TASVideos 9806S (EZGames69, warmCabin)"), 30, MID, a="ma")], sec=5)
V.close()
if not PREV: N_.save(OUT + ".json")
