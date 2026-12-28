"""小天才兩側手把孔: python3 ports.py → ports_mg_{zh,en}.svg。針號照 NESdev 的相容機 15 針圖，這台還沒量過。"""
def make(l):
    T = lambda z, e: z if l == "zh" else e; o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 640" font-family="Noto Sans CJK TC,Noto Sans TC,sans-serif"><rect width="1100" height="640" fill="#fff"/>']
    def t(x, y, s, z=17, c="#222", a="middle", b=0): o.append(f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{a}"' + (' font-weight="700"' if b else "") + f'>{s}</text>')
    t(40, 42, T("小天才兩側的手把孔（面對主機的孔看）", "The two controller ports, looking into the console"), 26, a="start", b=1); t(40, 72, T("把 8 支針那排轉到上面。這是多數相容機的排法，這台要量過才算數。", "Turn it so the row of 8 is on top. This is the usual clone layout; measure yours to confirm."), 18, "#5c5c5c", "start")
    K, B, G, O, R = "#222", "#145cd6", "#14803c", "#c85a00", "#d01818"
    for x0, name, M in ((40, T("1P 那一側：接 4 條", "1P side: four wires"), {1: ("GND", "Uno GND", K), 8: ("Data", "a13 → D6", G), 9: ("Clock", "a19 → D3", B), 12: ("Latch", "a29 → D2", O), 15: ("+5V", T("不接", "leave open"), R)}), (570, T("2P 那一側：接 2 條", "2P side: two wires"), {8: ("Data", "a7 → D7", G), 9: ("Clock", "a1 → D8", B), 1: ("GND", T("不用接", "not needed"), "#888"), 12: ("Latch", T("不用接", "not needed"), "#888"), 15: ("+5V", T("不接", "leave open"), R)})):
        t(x0 + 245, 125, name, 22, b=1); o.append(f'<rect x="{x0}" y="250" width="490" height="170" rx="14" fill="#f1f1ed" stroke="#222" stroke-width="3"/>')
        for p in range(1, 16):
            top = p <= 8; x = x0 + 42 + ((p - 1) * 58 if top else 29 + (p - 9) * 58); y = 295 if top else 375; m = M.get(p); c = m[2] if m else "#ccc"; off = m and (p == 15 or m[2] == "#888")
            if m:
                y2 = 232 if top else 438; o.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y2}" stroke="{c}" stroke-width="{3 if off else 6}"' + (' stroke-dasharray="6 5"' if off else "") + '/>'); a = "start" if p == 1 else "end" if p == 8 else "middle"; xx = x + (-20 if p == 1 else 22 if p == 8 else 0)
                t(xx, 196 if top else 464, m[0], 19, c, a, 1); t(xx, 220 if top else 488, m[1], 16, c, a)
            o.append(f'<circle cx="{x}" cy="{y}" r="19" fill="{"#fff" if off else c}" stroke="{c}" stroke-width="3"/>'); t(x, y + 6, p, 17, c if off else "#fff" if m else "#555", b=1)
    for i, s in enumerate((T("灰色的針全部不接。第 2 針可能是聲音，也不要接。", "Leave every grey pin open. Pin 2 may be audio; leave it open too."), T("左右哪一側是 1P 還不知道。沒有標示的話，第 4 關用單人遊戲判斷。", "Which side is 1P is not known yet. If it is not marked, a one-player game settles it in stage 4."), T("量到的結果和圖不同時，以量到的為準。", "If your readings differ from this drawing, trust the readings."))): t(40, 545 + i * 32, "• " + s, 18, a="start")
    open(f"ports_mg_{l}.svg", "w").write("".join(o) + "</svg>")
for l in ("zh", "en"): make(l)
