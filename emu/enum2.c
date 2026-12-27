#include "snes.h"
#include <omp.h>
/* enum2 ROM 起點 按鍵檔 起始P1 起始P2 輸出 : 先跑到第一次能讀完手把的那次 NMI 之前，窮舉那一幀的 P1/P2，找之後幾幀會執行 $A7-$B2 的 */
static S B; static int tick(S *t, u16 a, u16 b, int *fr) { while (t->cyc >= LL(t)) { line_ev(t); if (t->line == 225) { t->nmif = 1; ++*fr; if (t->r42[0] & 0x80) t->nmi = 1; if (t->r42[0] & 1) { t->pad[0][0] = a; t->pad[0][1] = a >> 8; t->pad[1][0] = b; t->pad[1][1] = b >> 8; } return 1; } } return 0; }
static u32 cpu(S *t) { if (t->lock) t->lock--; else if (t->nmi && NMIOK(t)) { t->nmi = 0; t->wai = 0; intr(t, t->E ? 0xfffa : 0xffea); } else if (t->irqf && !(t->P & FI)) { t->wai = 0; intr(t, t->E ? 0xfffe : 0xffee); } if (t->irqf) t->wai = 0; if (t->wai) { t->cyc = LL(t); return ~0u; }
  u32 pc = (t->PB & 0x7f) << 16 | t->PC; t->dead = 0; if ((pc == 0x836c || pc == 0x83bc) && (t->P & 1) || pc == 0x8097) { if (t->irqf && !(t->P & FI)) return pc; t->cyc = LL(t); return ~0u; } return pc; }
int main(int c, char **v) { loadrom(v[1]); S *s = malloc(sizeof *s); import(s, v[2]); FILE *f = fopen(v[3], "r"); unsigned p, p2; char l[99]; static S Z, K;
  while (fgets(l, 99, f)) { p2 = 0; sscanf(l, "%x %x", &p, &p2); Z = *s; frame(s, p, p2); if (s->ramexec) break; } *s = Z; unsigned a0 = strtol(v[4], 0, 16), b0 = strtol(v[5], 0, 16); frame(s, a0, b0); s->dead = 0;
  int n0 = 0, got = 0; K = *s; while (n0 < 40 && !got) { K = *s; int fr = 0; s->nmif = 1; if (s->r42[0] & 0x80) s->nmi = 1; s->pad[0][0] = s->pad[0][1] = s->pad[1][0] = s->pad[1][1] = 0; while (!tick(s, 0, 0, &fr)) { u32 pc = cpu(s); if (pc == ~0u) continue; if (pc == 0x81b2) { got = 1; break; } step(s); } n0++; }
  if (!got) { printf("%04X %04X 沒有恢復\n", a0, b0); return 0; } B = K; printf("%04X %04X 第 %d 幀恢復 S%04X PC%04X\n", a0, b0, n0, B.S, B.PC); fflush(stdout); FILE *o = fopen(v[6], "a"); long hit = 0; const size_t hd = offsetof(S, A), tl = offsetof(S, vram); int LG = c > 7 ? atoi(v[7]) : 24;
#pragma omp parallel reduction(+:hit)
  { S *t = malloc(sizeof *t); *t = B;
#pragma omp for schedule(dynamic, 256)
    for (int I0 = 0; I0 < 1 << LG; I0++) { u32 I = LG == 24 ? I0 : (u32)(I0 * 2654435761u) >> 8; memcpy(t->w, B.w, 0x2000); memcpy((char *)t + hd, (char *)&B + hd, tl - hd); t->hv = 0; t->vbuf = B.vbuf; u16 a = (I >> 12) << 4, b = (I & 0xfff) << 4; int fr = 0, nl = 0; long k = 0; t->nmif = 1; t->nmi = 1; t->pad[0][0] = a; t->pad[0][1] = a >> 8; t->pad[1][0] = b; t->pad[1][1] = b >> 8;
      while (fr < 5 && k++ < 200000) { tick(t, 0xae70, 0x5a50, &fr); u32 pc = cpu(t); if (pc == ~0u) continue; if (pc == 0x8000 || pc == 0x8010) break; if (pc == 0x81b2) nl++;
        if (nl && t->PC >= 0xa7 && t->PC <= 0xb2 && ((t->PB & 0x7f) < 0x40 || t->PB == 0x7e)) { hit++;
#pragma omp critical
          { fprintf(o, "%04X %04X | %04X %04X 幀%d n%d PC %02X%04X S%04X D%04X DB%02X P%02X A%04X X%04X Y%04X 4200=%02X A2-4 %02X%02X%02X mem", a0, b0, a, b, fr, nl, t->PB, t->PC, t->S, t->D, t->DB, t->P, t->A, t->X, t->Y, t->r42[0], t->w[0xa2], t->w[0xa3], t->w[0xa4]); for (int i = 0xa7; i < 0xb6; i++) fprintf(o, " %02X", t->w[i]); fputs("\n", o); } break; } step(t); } } }
  fclose(o); printf("  命中 %ld\n", hit); }
