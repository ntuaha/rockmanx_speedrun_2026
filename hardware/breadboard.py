"""麵包板實體圖: python3 breadboard.py → breadboard_mg_{zh,en}.svg。欄號、孔位、Uno 腳位順序都照實物 (USB 在左邊)。未在真機驗證。"""
def make(l):
    T = lambda z, e: z if l == "zh" else e; W, H = 1100, 1110; o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Noto Sans CJK TC,Noto Sans TC,sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>']
    def t(x, y, s, z=18, c="#222", a="middle", b=0): o.append(f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{a}"' + (' font-weight="700"' if b else "") + f'>{s}</text>')
    X = lambda c: 130 + (c - 1) * 30; Y = lambda r: 330 + "abcde".index(r) * 28 if r in "abcde" else 510 + "fghij".index(r) * 28
    def box(x, y, w, h, f): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{f}" stroke="#222" stroke-width="2"/>')
    def wire(x1, y1, x2, y2, c, k=70): o.append(f'<path d="M{x1} {y1} C{x1} {y1 + k} {x2} {y2 - k} {x2} {y2}" fill="none" stroke="#fff" stroke-width="10"/><path d="M{x1} {y1} C{x1} {y1 + k} {x2} {y2 - k} {x2} {y2}" fill="none" stroke="{c}" stroke-width="6" stroke-linecap="round"/><circle cx="{x1}" cy="{y1}" r="7" fill="{c}"/><circle cx="{x2}" cy="{y2}" r="7" fill="{c}"/>')
    def res(x1, y1, x2, y2, s, c):
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2; w, h = (66, 26) if y1 == y2 else (26, 58); o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#777" stroke-width="4"/><circle cx="{x1}" cy="{y1}" r="6" fill="#777"/><circle cx="{x2}" cy="{y2}" r="6" fill="#777"/><rect x="{mx - w / 2}" y="{my - h / 2}" width="{w}" height="{h}" rx="8" fill="#f4dfb6" stroke="{c}" stroke-width="3"/>')
        if y1 == y2: t(mx, my + 6, s, 16, b=1)
        else: t(mx + 20, my + 6, s, 16, a="start", b=1)
    t(40, 42, T("麵包板接法（從上面看）", "Breadboard layout, seen from above"), 27, a="start", b=1)
    t(40, 72, T("圓圈數字是接線順序。主機的針在哪裡，要先用電表確認。", "Circled numbers give the wiring order. Find the console pins with the meter first."), 18, "#5c5c5c", "start")
    box(30, 95, 1040, 112, "#f1f1ed"); t(550, 122, T("小天才主機（母頭杜邦線套在針上）", "Console (female jumpers on the pins)"), 19, b=1)
    box(95, 285, 940, 385, "#fffdf2")                                                     # 麵包板
    for c in range(1, 31):
        if c in (1, 5, 7, 11, 13, 17, 19, 23, 25, 29): o.append(f'<rect x="{X(c) - 11}" y="{Y("a") - 12}" width="22" height="136" rx="8" fill="#dcebd9"/>')
        for r in "abcdefghij": o.append(f'<rect x="{X(c) - 4}" y="{Y(r) - 4}" width="8" height="8" rx="2" fill="#aaa"/>')
    for r in "abcdefghij": t(110, Y(r) + 5, r, 15, "#444")
    o.append(f'<rect x="100" y="{Y("e") + 22}" width="930" height="24" fill="#e6e2cf"/>'); t(522, Y("e") + 40, T("上下兩半不相通", "halves not joined"), 14, "#5c5c5c")
    box(130, 830, 850, 170, "#e6f0fb"); t(550, 918, T("Arduino Uno（USB 孔朝左）", "Arduino Uno (USB socket on the left)"), 19, b=1); box(100, 845, 50, 55, "#ccc"); t(125, 878, "USB", 15)
    P = dict(zip(["GND", "13", "12", "11", "10", "9", "8"], range(300, 594, 42))); P.update(zip("76543210", range(620, 956, 42)))
    P.update({"SCL": 174, "SDA": 216, "AREF": 258})
    use = {"GND", "8", "7", "6", "3", "2"}
    for k, x in P.items(): o.append(f'<rect x="{x - 9}" y="836" width="18" height="18" fill="{"#222" if k in use else "#bbb"}"/>'); t(x, 880, k if k == "GND" or k not in use else "D" + k, 17 if k in use else 14, "#222" if k in use else "#999", b=k in use)
    S = [(1, "2P Clock", "8", "#145cd6", "④"), (7, "2P Data", "7", "#14803c", "⑥"), (13, "1P Data", "6", "#14803c", "⑤"), (19, "1P Clock", "3", "#145cd6", "③"), (29, "1P Latch", "2", "#c85a00", "②")]
    o.append(f'<path d="M60 175 V740 C60 800 300 770 300 845" fill="none" stroke="#222" stroke-width="6"/><circle cx="60" cy="175" r="7" fill="#222"/><circle cx="300" cy="845" r="7" fill="#222"/>'); t(60, 157, "① GND", 17, b=1)
    for c, s, d, col, n in S:
        t(X(c) + (22 if c == 1 else 0), 157, f"{n} {s}", 17, col, b=1); wire(X(c), 175, X(c), Y("a"), col, 40)
        q = 25 if c == 29 else c + 4; wire(X(q), Y("e"), P[d], 845, col, 130); res(X(min(c, q)), Y("c"), X(max(c, q)), Y("c"), "1kΩ", col)
    res(X(29), Y("d"), X(29), Y("g"), "10kΩ", "#222")
    for i, k in enumerate(["", "IOREF", "RST", "3.3V", "5V", "GND", "GND", "VIN"]): x = 304 + i * 58; u = i == 6; o.append(f'<rect x="{x - 9}" y="976" width="18" height="18" fill="{"#222" if u else "#bbb"}"/>'); t(x, 966, k, 17 if u else 14, "#222" if u else "#999", b=u)
    o.append(f'<path d="M{X(29)} {Y("j")} C{X(29)} 700 1050 690 1050 760 V990 Q1050 1028 1010 1028 H690 Q652 1028 652 985" fill="none" stroke="#222" stroke-width="6"/><circle cx="{X(29)}" cy="{Y("j")}" r="7" fill="#222"/><circle cx="652" cy="985" r="7" fill="#222"/>')
    for c in (1, 5, 7, 11, 13, 17, 19, 23, 25, 29): o.append(f'<rect x="{X(c) - 13}" y="293" width="26" height="20" rx="5" fill="#fff" stroke="#888"/>'); t(X(c), 309, c, 15, b=1)
    t(40, 1070, T("綠底的 5 個孔（a–e）彼此相通。+5V 那支針不接任何東西。", "The five holes on each green strip (a–e) are joined. Nothing connects to the +5V pin."), 18, a="start"); t(40, 1097, T("10kΩ 讓沒接好的線讀到 0，不會把市電的 60Hz 雜訊看成 Latch。", "The 10 kΩ makes a loose wire read 0, so 60 Hz mains hum is not mistaken for Latch."), 18, a="start")
    open(f"breadboard_mg_{l}.svg", "w").write("".join(o) + "</svg>")
for l in ("zh", "en"): make(l)
