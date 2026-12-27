#include "snes.h"
/* slot36 ROM 起點 按鍵檔 : 每格物件的型別、$36 何時改變成 >= 3E00 */
int main(int c, char **v) { loadrom(v[1]); S *s = malloc(sizeof *s); import(s, v[2]); FILE *f = fopen(v[3], "r"); unsigned p; int i = 0; char l[99]; int o36[16] = {0}, ot[16] = {0}, oa[16] = {0};
  while (fgets(l, 99, f)) { unsigned q = 0; sscanf(l, "%x %x", &p, &q); frame(s, p, q); i++; u8 *w = s->w; if (s->ramexec || s->dead) { printf("%d 觸發/當機\n", i); break; }
    for (int k = 0; k < 16; k++) { u8 *e = w + 0xe68 + 64 * k; int v36 = e[0x36] | e[0x37] << 8; if (e[0] != oa[k] || e[10] != ot[k] || (v36 >= 0x3000) != (o36[k] >= 0x3000)) printf("%d [%d] 用%d 型別%02X 36=%04X x%04X y%04X | X %04X %04X\n", i, k, e[0] != 0, e[10], v36, e[5] | e[6] << 8, e[8] | e[9] << 8, w[0xbad] | w[0xbae] << 8, w[0xbb0] | w[0xbb1] << 8); o36[k] = v36; ot[k] = e[10]; oa[k] = e[0]; } } }
