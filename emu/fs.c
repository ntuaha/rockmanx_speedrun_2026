/* fs.c : 自己的核心 vs BizHawk 全程每幀低位 RAM : ROM 起點 按鍵 fs.bin [NK IK] */
#include "snes.h"
int main(int c, char **v) { loadrom(v[1]); static S s; import(&s, v[2]); if (c > 5) NK = atoi(v[5]), IK = atoi(v[6]); FILE *f = fopen(v[3], "r"), *g = fopen(v[4], "rb"); unsigned p, p2; char l[99]; static u8 b[0x2000]; int i = 0, bad = 0, shown = 0, prev = 0;
  while (fgets(l, 99, f) && fread(b, 1, 0x2000, g) == 0x2000) { p2 = 0; sscanf(l, "%x %x", &p, &p2); i++; frame(&s, p, p2); int d = 0; char o[400] = ""; for (int k = 0; k < 0x1fd0; k++) if ((k < 0x100 || k > 0x2ff) && b[k] != s.w[k]) { if (d < 7) sprintf(o + strlen(o), " %04X:%02X/%02X", k, s.w[k], b[k]); d++; }
    if (d) { bad++; if (d > prev + 3 && shown++ < 12) printf("%d 差 %d PC %02X%04X%s\n", i, d, s.PB, s.PC, o); } prev = d; } printf("比對 %d 幀，有差的 %d 幀\n", i, bad); }
