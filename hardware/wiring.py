"""接線圖產生器: python3 wiring.py → wiring_{sfc,fc9,fc15}.svg。Uno 腳位順序是為了線不交叉，不是板子上的實際排列"""
def draw(name, title, sub, rows, notes):
    BB = ' font-weight="700"'; H = 190 + len(rows) * 52 + 40 + len(notes) * 32; o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 {H}" font-family="Noto Sans CJK TC,Noto Sans TC,sans-serif"><rect width="1100" height="{H}" fill="#fff"/>']
    T = lambda x, y, s, z=20, c="#222", a="start", b=0: o.append(f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{a}"{BB if b else str()}>{s}</text>')
    T(40, 46, title, 28, b=1); T(40, 78, sub, 18, "#5c5c5c"); y0 = 140; n = len(rows) * 52
    for x, w, s, f in ((40, 330, "主機端接頭", "#f1f1ed"), (440, 220, "麵包板", "#fffbe0"), (770, 290, "Arduino Uno", "#e6f0fb")): o.append(f'<rect x="{x}" y="{y0 - 38}" width="{w}" height="{n + 50}" rx="12" fill="{f}" stroke="#222" stroke-width="2"/>'); T(x + w / 2, y0 - 12, s, 20, a="middle", b=1)
    for i, (grp, pin, sig, res, uno) in enumerate(rows):
        y = y0 + 24 + i * 52; c = {"1P": "#d01818", "2P": "#145cd6"}.get(grp, "#222"); c = "#222" if sig.startswith("GND") else c; T(60, y + 6, f"{grp}　第 {pin} 針", 19, c, b=1); T(330, y + 6, sig, 19, a="end")
        if uno is None: o.append(f'<line x1="350" y1="{y}" x2="410" y2="{y}" stroke="#999" stroke-width="4" stroke-dasharray="6 5"/>'); T(550, y + 6, "不接，用膠帶包好", 18, "#777", "middle"); continue
        o.append(f'<circle cx="350" cy="{y}" r="7" fill="{c}"/><line x1="350" y1="{y}" x2="790" y2="{y}" stroke="{c}" stroke-width="4"/><circle cx="790" cy="{y}" r="7" fill="{c}"/>')
        if res: o.append(f'<rect x="505" y="{y - 15}" width="90" height="30" rx="6" fill="#fff" stroke="{c}" stroke-width="3"/>'); T(550, y + 7, "1kΩ", 19, a="middle", b=1)
        T(815, y + 7, uno, 22, b=1); T(1040, y + 6, {"D6": "輸出", "D7": "輸出", "GND": "共地"}.get(uno, "輸入"), 17, "#5c5c5c", "end")
    for i, s in enumerate(notes): T(40, y0 + n + 52 + i * 32, "• " + s, 19)
    open(name, "w").write("".join(o) + "</svg>")
SAFE = ["兩邊的 +5V 絕不相連。Arduino 用 USB 供電，主機用自己的變壓器。", "線的顏色不可信，先用電表確認每一條再接。未在真機驗證。"]
draw("wiring_sfc.svg", "超級任天堂：兩條延長線，7 針", "剪開延長線，留下「插進主機」的那一端。針號以 SNESdev 為準", [("1P", 2, "Clock", 1, "D3"), ("1P", 3, "Latch", 1, "D2"), ("1P", 4, "Data", 1, "D6"), ("1P", 7, "GND", 0, "GND"), ("1P", "1、5、6", "+5V 等", 0, None), ("2P", 2, "Clock", 1, "D8"), ("2P", 4, "Data", 1, "D7"), ("2P", 7, "GND", 0, "GND"), ("2P", "1、3、5、6", "", 0, None)], SAFE)
draw("wiring_fc9.svg", "紅白機副廠 9 針：兩個 DB9 免焊端子台", "端子台上印的 1–9 就是針號。副廠機可能不同，一定要先量", [("1P", 4, "Clock", 1, "D3"), ("1P", 3, "Latch", 1, "D2"), ("1P", 2, "Data", 1, "D6"), ("1P", 8, "GND", 0, "GND"), ("1P", 6, "+5V", 0, None), ("2P", 4, "Clock", 1, "D8"), ("2P", 2, "Data", 1, "D7"), ("2P", 8, "GND", 0, "GND"), ("2P", "3、6", "", 0, None)], SAFE + ["絕對不可以把 DB9 插到電腦的 COM 埠，那裡的電壓會燒壞 Arduino。"])
draw("wiring_fc15.svg", "原廠紅白機 15 針擴充孔：一個 DB15 免焊端子台", "1P 和 2P 都在同一個接頭上。只適用原廠機的腳位", [("1P", 14, "Clock", 1, "D3"), ("共用", 12, "Latch", 1, "D2"), ("1P", 13, "Data", 1, "D6"), ("共用", 1, "GND", 0, "GND"), ("2P", 9, "Clock", 1, "D8"), ("2P", 7, "Data", 1, "D7"), ("其他", "15、8…", "+5V 等", 0, None)], SAFE + ["播放時別碰原本的手把：遊戲會把兩邊的按鍵合在一起。", "第 8 針是主機的輸出，千萬不要接。"])
draw("wiring_mg.svg", "小天才 IQ-2000：左右各一個 15 針孔", "針號還沒確認，先用電表和 listen 認出來。母頭杜邦線直接套在針上", [("1P", "？", "Clock", 1, "D3"), ("1P", "？", "Latch", 1, "D2"), ("1P", "？", "Data", 1, "D6"), ("1P", "？", "GND", 0, "GND"), ("1P", "？", "+5V", 0, None), ("2P", "？", "Clock", 1, "D8"), ("2P", "？", "Data", 1, "D7")], SAFE + ["Data 最後才接。2P 的 Latch 和 GND 照理和 1P 相通，用電表確認。"])
