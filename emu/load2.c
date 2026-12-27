/* load2.c : ROM 起點 開頭按鍵檔 第一段程式.bin 輸出 : 在 v2 的載入器裡改送別的程式 (每幀 1 byte)，寫法同 solve2 的第二段 */
#include "snes.h"
#define P(l, h) ((h) << 8 | (l))
int main(int c, char **v) { loadrom(v[1]); static S s, t; import(&s, v[2]); FILE *f = fopen(v[3], "r"); unsigned p, q; char l[99]; while (fgets(l, 99, f)) { q = 0; sscanf(l, "%x %x", &p, &q); frame(&s, p, q); } fclose(f); s.dead = 0; int T = 0x200, S0 = s.S;
  u8 b[256]; f = fopen(v[4], "rb"); int n = fread(b, 1, 256, f); fclose(f); if (n > 239) { puts("太長"); return 1; } printf("PC %04X S %04X 程式 %d bytes\n", s.PC, s.S, n); f = fopen(v[5], "w"); int fr = 0; u16 last = p;
#define FR(a, d) { u16 A_ = (a), D_ = (d); fprintf(f, "%04X %04X\n", A_, D_); frame(&s, A_, D_); fr++; last = A_; }
  for (int i = 0; i < n; i++) { u16 a = P(0, b[i]), d = P(0, 0x10 + i); int g = 0; for (int k = 0; k < 3 && !g; k++) { t = s; u16 pre[2]; int m = 0; if (k >= 1) pre[m++] = last; if (k == 2) pre[m++] = a; for (int j = 0; j < m; j++) frame(&t, pre[j], P(0, 0xff)); frame(&t, a, d); int bad = 0; for (int j = 0; j <= i; j++) bad |= t.w[T + 0x10 + j] != b[j]; if (!bad && t.PC >= T && t.PC < T + 9 && t.S == S0) { for (int j = 0; j < m; j++) FR(pre[j], P(0, 0xff)); FR(a, d); g = 1; } } if (!g) { printf("第 %d byte 失敗 PC %04X\n", i, s.PC); return 1; } }
  FR(last, P(0, 0xff)); FR(P(0, 7), P(0, 8)); fclose(f); printf("%d 幀，跳到 PC %02X%04X\n", fr, s.PB, s.PC); return 0; }
