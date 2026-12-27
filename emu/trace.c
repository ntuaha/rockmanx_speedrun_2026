static unsigned long long TI; static unsigned TR[1 << 20]; static unsigned short TA[1<<20][5]; 
#define HOOK(s) do { unsigned q = TI++ & 0xfffff; TR[q] = (s)->PB << 16 | (s)->PC; TA[q][0] = (s)->A; TA[q][1] = (s)->X; TA[q][2] = (s)->Y; TA[q][3] = (s)->S; TA[q][4] = (s)->D; } while (0)
#include "snes.h"
/* trace ROM w檔 按鍵檔 [最後幾條指令] : 逐幀摘要 + 出事前的指令 */
int main(int c, char **v) { loadrom(v[1]); S *s = malloc(sizeof *s); import(s, v[2]); FILE *f = fopen(v[3], "r"); unsigned p; int n = c > 4 ? atoi(v[4]) : 60, i = 0; char last[200] = "", o[200];
  while (fscanf(f, "%x", &p) == 1) { frame(s, p, 0); i++; u8 *w = s->w; sprintf(o, "%02X%02X%02X st %02X d9 %02X%02X", w[0xd1], w[0xd2], w[0xd3], w[0x1f7a], w[0x1f48],w[0x1f16]); if (strcmp(o, last)) { printf("%d %s x %04X y %04X hp %02X pad %04X\n", i, o, w[0xbad] | w[0xbae] << 8, w[0xbb0] | w[0xbb1] << 8, w[0xbcf], p); strcpy(last, o); } if (s->ramexec || s->dead) break; }
  printf("幀 %d ram %d %06X src %06X dead %d\n", i, s->ramexec, s->stopRam, s->jsrc, s->dead); int hit = 0; unsigned long long e = TI; if (s->ramexec) { while (e > 1 && !((TR[(e - 1) & 0xfffff] & 0xffff) < 0x2000 )) e--; while (e > 1 && (TR[(e - 1) & 0xfffff] & 0xffff) < 0x2000) e--; e += 12; if (e > TI) e = TI; } 
  for (unsigned long long q = e > n ? e - n : 0; q < e; q++) { unsigned k = q & 0xfffff; u8 b[4]; for (int j = 0; j < 4; j++) b[j] = dr(s, TR[k] + j); printf("%06X %02X%02X%02X%02X A%04X X%04X Y%04X S%04X D%04X\n", TR[k], b[0], b[1], b[2], b[3], TA[k][0], TA[k][1], TA[k][2], TA[k][3], TA[k][4]); } }
