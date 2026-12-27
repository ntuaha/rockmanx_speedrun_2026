#include "snes.h"
/* hitlamp ROM 起點 按鍵檔 幀 格 [n]: 實驗：在該幀把燈的 [3] 設成 1 (像被打中)；沒給 n 就只列印每幀的燈與子彈 */
int main(int c, char **v) { loadrom(v[1]); S *s = malloc(sizeof *s); import(s, v[2]); FILE *f = fopen(v[3], "r"); unsigned p; int i = 0, F = atoi(v[4]), K = atoi(v[5]); char l[99];
  while (fgets(l, 99, f) && i < F + 14) { unsigned q = 0; sscanf(l, "%x %x", &p, &q); u8 *w = s->w, *e = w + 0xe68 + 64 * K; if (i == F && c > 6) e[0x27] = 0; frame(s, p, q); i++; if (s->ramexec || s->dead) { printf("%d 觸發 ram%d PC %02X%04X\n", i, s->ramexec, s->PB, s->PC); break; } if (i < F - 1) continue;
    printf("%d t%02X", i, e[10]); for (int k = 1; k < 64; k++) printf("%s%02X", k % 8 ? "" : " ", e[k]); printf(" X %04X %04X\n", w[0xbad] | w[0xbae] << 8, w[0xbb0] | w[0xbb1] << 8); } }
