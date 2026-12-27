"""主程式 P：清掉被寫壞的 RAM，重設排程器，讓第 0 個工作從 $80:9C78 (打倒最終頭目後的結局流程) 開始。"""
P = bytes.fromhex("""
C230 A90000 5B
A2FE00 7400 CACA 10FA
A2220B 9E0003 CACA 10F9
A2FF02 9A
A26000 8A 0A0A 693F01 9536 8A 38 E91000 AA 10F0
A93D01 8536 A9C194 8D3E01
A9789C 8532 A90101 8530
A90200 85D1
A9370D 8DA60B
E230 A917 85C0 A9B1 85C2 A986 48 AB
5C998080""".replace("\n", "").replace(" ", ""))
if __name__ == "__main__": print(len(P), P.hex(" "), "零的位置", [i for i, b in enumerate(P) if b == 0])
