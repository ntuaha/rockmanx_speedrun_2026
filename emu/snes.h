/* 小型超任核心：65816 + WRAM + DMA/HDMA 計時 + 乘除 + 手把。不畫圖、不模擬音效 (音效埠只回聲)。只供搜尋，結果要用 BizHawk 驗證。 */
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef int64_t i64;
typedef struct { u8 ctl, b, tab_b; u16 a; u8 ab; u16 cnt; u8 ib; u16 ha; u8 line, act; u8 dohd; } Dch;
typedef struct S {
  u8 w[0x20000];
  u16 A, X, Y, S, D, PC; u8 DB, PB, P, E;
  int cyc, line; u32 frame; u8 nmi, nmif, irqf, wai, dead, lop, lc; i64 total;
  u8 r42[0x20], pad[2][2], mdr, fast, hdmaen; u8 apu[4]; u32 wmadd; u16 rd4214, rd4216; Dch d[8];
  u16 vadd; u8 vmain; u8 m7l; u16 m7a; u8 m7bh; u8 m7latch; u8 vram[0x10000]; u16 vbuf; u8 hv, dispoff;
  u8 lock; /* DMA / $4200 之後兩個指令內不接受中斷 */ u32 stopRam; /* 在 RAM 執行時記下的第一個位址 */ u8 ramexec; u32 lastpc, jsrc;
} S;
static int DPH = 6, PAR = 1, JE = 4224, CC = 6, DR = 2; /* DMA 8-clock 相位、短掃描線在奇或偶幀、自動讀手把結束時間 */
static u8 *ROM; static u32 ROMN;
#ifndef HOOK
#define HOOK(s)
#endif
#ifndef WHOOK
#define WHOOK(s,a,v)
#endif
static inline u32 mir(u32 a) { if (a < 0x100000) return a; a &= 0x1fffff; if (a >= 0x180000) a -= 0x80000; return a; }
#define CY(n) (s->cyc += (s->lc = (n))) /* lc = 最後一個 bus 週期的長度；中斷在它開始前就決定 */
static u8 io_r(S *s, u16 o); static void io_w(S *s, u16 o, u8 v);
static inline u8 rd(S *s, u32 a) {
  u8 b = a >> 16; u16 o = a;
  if ((b & 0xfe) == 0x7e) { CY(8); return s->mdr = s->w[a & 0x1ffff]; }
  if ((b & 0x40) && !(o & 0x8000)) { CY(b & 0x80 && s->fast ? 6 : 8); return s->mdr; } /* open bus (BizHawk 的 LOROM 接法) */
  if (o & 0x8000) { CY(b & 0x80 && s->fast ? 6 : 8); return s->mdr = ROM[mir((u32)(b & 0x7f) << 15 | (o & 0x7fff))]; }
  if (o < 0x2000) { CY(8); return s->mdr = s->w[o]; }
  CY(o >= 0x6000 ? 8 : (o & 0xfe00) == 0x4000 ? 12 : 6); return s->mdr = io_r(s, o);
}
static inline void wr(S *s, u32 a, u8 v) {
  u8 b = a >> 16; u16 o = a; s->mdr = v; WHOOK(s, a, v);
  if ((b & 0xfe) == 0x7e) { CY(8); s->w[a & 0x1ffff] = v; return; }
  if (o & 0x8000 || (b & 0x40)) { CY(b & 0x80 && s->fast ? 6 : 8); return; }
  if (o < 0x2000) { CY(8); s->w[o] = v; return; }
  CY(o >= 0x6000 ? 8 : (o & 0xfe00) == 0x4000 ? 12 : 6); io_w(s, o, v);
}
static u16 vaddr(S *s) { u16 a = s->vadd; switch (s->vmain >> 2 & 3) { case 1: return (a & 0xff00) | (a & 0x1f) << 3 | (a >> 5 & 7); case 2: return (a & 0xfe00) | (a & 0x3f) << 3 | (a >> 6 & 7); case 3: return (a & 0xfc00) | (a & 0x7f) << 3 | (a >> 7 & 7); } return a; }
static void vinc(S *s) { static const u8 st[4] = {1, 32, 128, 128}; s->vadd += st[s->vmain & 3]; }
static void vfetch(S *s) { u32 a = vaddr(s) * 2 & 0xffff; s->vbuf = s->vram[a] | s->vram[a + 1] << 8; }
static u8 io_r(S *s, u16 o) {
  if (o >= 0x2140 && o < 0x2180) { int p = o & 3; u32 pc = s->PB << 16 | s->PC;
if (p == 2) return s->w[0xfffe]; if ((pc & 0x7fffff) >= 0x86f4 && (pc & 0x7fffff) <= 0x86fe) return p ? 0xbb : 0xaa; return s->apu[p]; }
  switch (o) {
    case 0x2134: case 0x2135: case 0x2136: { int r = (int16_t)s->m7a * (int8_t)s->m7bh; return r >> 8 * (o - 0x2134); }
    case 0x2137: s->hv = 0; return s->mdr;
    case 0x213c: return 0; case 0x213d: { u8 v = s->hv ? s->line >> 8 : s->line; s->hv ^= 1; return v; } case 0x213e: return 1; case 0x213f: s->hv = 0; return 3;
    case 0x2139: { u8 v = s->vbuf; if (!(s->vmain & 128)) { vfetch(s); vinc(s); } return v; }
    case 0x213a: { u8 v = s->vbuf >> 8; if (s->vmain & 128) { vfetch(s); vinc(s); } return v; }
    case 0x2180: { u8 v = s->w[s->wmadd]; s->wmadd = (s->wmadd + 1) & 0x1ffff; return v; }
    case 0x4016: case 0x4017: return 0;
    case 0x4210: { u8 v = (s->nmif ? 0x82 : 2) | (s->mdr & 0x70); s->nmif = 0; return v; }
    case 0x4211: { u8 v = (s->irqf ? 0x80 : 0) | (s->mdr & 0x7f); s->irqf = 0; return v; }
    case 0x4212: return (s->line >= 225 ? 0x80 : 0) | (s->cyc % 1364 > 1096 || s->cyc % 1364 < 4 ? 0x40 : 0) | (s->line >= 225 && s->line < 230 && (s->line - 225) * 1364 + s->cyc < JE && (s->r42[0] & 1));
    case 0x4214: return s->rd4214; case 0x4215: return s->rd4214 >> 8; case 0x4216: return s->rd4216; case 0x4217: return s->rd4216 >> 8;
    case 0x4218: return s->pad[0][0]; case 0x4219: return s->pad[0][1]; case 0x421a: return s->pad[1][0]; case 0x421b: return s->pad[1][1];
    case 0x421c: case 0x421d: case 0x421e: case 0x421f: return 0;
  }
  if (o >= 0x4300 && o < 0x4380) { Dch *d = s->d + (o >> 4 & 7); switch (o & 15) { case 0: return d->ctl; case 1: return d->b; case 2: return d->a; case 3: return d->a >> 8; case 4: return d->ab; case 5: return d->cnt; case 6: return d->cnt >> 8; case 7: return d->ib; case 8: return d->ha; case 9: return d->ha >> 8; case 10: return d->line; } }
  return s->mdr;
}
static u8 dr(S *s, u32 a) { u8 b = a >> 16; u16 o = a; if ((b & 0xfe) == 0x7e) return s->w[a & 0x1ffff]; if (b & 0x40 && !(o & 0x8000)) return s->mdr; if (o & 0x8000) return ROM[mir((u32)(b & 0x7f) << 15 | (o & 0x7fff))]; if (o < 0x2000) return s->w[o]; return 0; }
static const u8 DN[8] = {1, 2, 2, 4, 4, 4, 2, 4}, DO[8][4] = {{0}, {0, 1}, {0, 0}, {0, 0, 1, 1}, {0, 1, 2, 3}, {0, 1, 0, 1}, {0, 0}, {0, 0, 1, 1}};
static void dma(S *s, u8 m) {
  int c0 = s->cyc, al = 8 - ((s->total + s->cyc + 6 + DPH) & 7); CY(al + 8);
  for (int i = 0; i < 8; i++) if (m >> i & 1) { Dch *d = s->d + i; int k = 0; CY(8);
    do { u32 a = d->ab << 16 | d->a; u16 b = 0x2100 | (u8)(d->b + DO[d->ctl & 7][k++ & 3 & (DN[d->ctl & 7] - 1)]);
      if (d->ctl & 0x80) { u8 v = io_r(s, b); if ((d->ab & 0xfe) == 0x7e) s->w[a & 0x1ffff] = v; else if (d->a < 0x2000 && !(d->ab & 0x40)) s->w[d->a] = v; }
      else { u8 v = dr(s, a); io_w(s, b, v); }
      if (!(d->ctl & 8)) d->a += d->ctl & 16 ? -1 : 1; CY(8); } while (--d->cnt); }
  CY(CC - (s->cyc - c0) % CC);
}
static void io_w(S *s, u16 o, u8 v) {
  if (o >= 0x2140 && o < 0x2180) { s->apu[o & 3] = v; return; }
  if (o >= 0x4300 && o < 0x4380) { Dch *d = s->d + (o >> 4 & 7); switch (o & 15) { case 0: d->ctl = v; break; case 1: d->b = v; break; case 2: d->a = (d->a & 0xff00) | v; break; case 3: d->a = (d->a & 255) | v << 8; break; case 4: d->ab = v; break; case 5: d->cnt = (d->cnt & 0xff00) | v; break; case 6: d->cnt = (d->cnt & 255) | v << 8; break; case 7: d->ib = v; break; case 8: d->ha = (d->ha & 0xff00) | v; break; case 9: d->ha = (d->ha & 255) | v << 8; break; case 10: d->line = v; } return; }
  switch (o) {
    case 0x2115: s->vmain = v; return; case 0x2116: s->vadd = (s->vadd & 0xff00) | v; vfetch(s); return; case 0x2117: s->vadd = (s->vadd & 255) | v << 8; vfetch(s); return;
    case 0x2118: s->vram[vaddr(s) * 2 & 0xffff] = v; if (!(s->vmain & 128)) vinc(s); return; case 0x2119: s->vram[(vaddr(s) * 2 & 0xffff) + 1] = v; if (s->vmain & 128) vinc(s); return;
    case 0x211b: s->m7a = v << 8 | s->m7latch; s->m7latch = v; return; case 0x211c: s->m7bh = v; s->m7latch = v; return;
    case 0x2180: s->w[s->wmadd] = v; s->wmadd = (s->wmadd + 1) & 0x1ffff; return; case 0x2181: s->wmadd = (s->wmadd & 0x1ff00) | v; return; case 0x2182: s->wmadd = (s->wmadd & 0x100ff) | v << 8; return; case 0x2183: s->wmadd = (s->wmadd & 0xffff) | (v & 1) << 16; return;
    case 0x4200: s->lock = 2; if (v & 0x80 && !(s->r42[0] & 0x80) && s->nmif) s->nmi = 1; s->r42[0] = v; if (!(v & 0x30)) s->irqf = 0; return;
    case 0x4203: s->r42[3] = v; s->rd4216 = s->r42[2] * v; return;
    case 0x4206: { u16 n = s->r42[4] | s->r42[5] << 8; if (v) s->rd4214 = n / v, s->rd4216 = n % v; else s->rd4214 = 0xffff, s->rd4216 = n; return; }
    case 0x420b: s->lock = 2; if (v) dma(s, v); return; case 0x420c: s->hdmaen = v; return; case 0x420d: s->fast = v & 1; return;
  }
  if (o >= 0x4200 && o < 0x4220) s->r42[o & 31] = v;
}
static void hdma_init(S *s) { for (int i = 0; i < 8; i++) { Dch *d = s->d + i; d->act = 0; if (s->hdmaen >> i & 1) { d->act = 1; d->ha = d->a; d->line = dr(s, d->ab << 16 | d->ha++); CY(8); if (d->ctl & 0x40) { d->cnt = dr(s, d->ab << 16 | d->ha) | dr(s, d->ab << 16 | (u16)(d->ha + 1)) << 8; d->ha += 2; CY(16); } d->dohd = 1; if (!d->line) d->act = 0; } } }
static void hdma_run(S *s) { int any = 0; for (int i = 0; i < 8; i++) { Dch *d = s->d + i; if (!d->act || !(s->hdmaen >> i & 1)) continue; any = 1; CY(8);
    if (d->dohd) for (int k = 0; k < DN[d->ctl & 7]; k++) { u32 a = d->ctl & 0x40 ? d->ib << 16 | d->cnt++ : d->ab << 16 | d->ha++; io_w(s, 0x2100 | (u8)(d->b + DO[d->ctl & 7][k]), dr(s, a)); CY(8); }
    d->line--; d->dohd = d->line >> 7; if (!(d->line & 0x7f)) { d->line = dr(s, d->ab << 16 | d->ha++); if (d->ctl & 0x40) { d->cnt = dr(s, d->ab << 16 | d->ha) | dr(s, d->ab << 16 | (u16)(d->ha + 1)) << 8; d->ha += 2; CY(16); } if (!d->line) d->act = 0; d->dohd = 1; } } if (any) CY(18); }
#define FC 1
#define FZ 2
#define FI 4
#define FD 8
#define FX 16
#define FM 32
#define FV 64
#define FN 128
#define M8 (s->P & FM)
#define X8 (s->P & FX)
#define IO CY(6)
static inline u8 f8(S *s) { u8 v = rd(s, s->PB << 16 | s->PC); s->PC++; return v; }
static inline u16 f16(S *s) { u16 v = f8(s); return v | f8(s) << 8; }
static inline u32 f24(S *s) { u32 v = f16(s); return v | f8(s) << 16; }
static inline void push(S *s, u8 v) { wr(s, s->S, v); s->S = s->E ? 0x100 | (u8)(s->S - 1) : s->S - 1; }
static inline u8 pop(S *s) { s->S = s->E ? 0x100 | (u8)(s->S + 1) : s->S + 1; return rd(s, s->S); }
static inline void push16(S *s, u16 v) { push(s, v >> 8); push(s, v); }
static inline u16 pop16(S *s) { u16 v = pop(s); return v | pop(s) << 8; }
static inline void setp(S *s, u8 v) { s->P = v; if (s->E) s->P |= FM | FX; if (X8) s->X &= 255, s->Y &= 255; }
static inline void nz8(S *s, u8 v) { s->P = (s->P & ~(FN | FZ)) | (v & FN) | (v ? 0 : FZ); }
static inline void nz16(S *s, u16 v) { s->P = (s->P & ~(FN | FZ)) | (v >> 8 & FN) | (v ? 0 : FZ); }
static inline u32 dpa(S *s, u16 o) { if (s->D & 255) IO; return (u16)(s->D + o); }
static inline u16 r16z(S *s, u32 a) { u16 v = rd(s, a & 0xffff); return v | rd(s, (a + 1) & 0xffff) << 8; }
static inline u16 r16(S *s, u32 a) { u16 v = rd(s, a & 0xffffff); return v | rd(s, (a + 1) & 0xffffff) << 8; }
/* 定址 */
static inline u32 a_abs(S *s) { return s->DB << 16 | f16(s); }
static inline u32 a_absi(S *s, u16 i, int w) { u32 b = s->DB << 16 | f16(s), a = b + i; if (w || !X8 || (a ^ b) & 0xff00) IO; return a & 0xffffff; }
static inline u32 a_al(S *s) { return f24(s); }
static inline u32 a_alx(S *s) { return (f24(s) + s->X) & 0xffffff; }
static inline u32 a_d(S *s) { return dpa(s, f8(s)); }
static inline u32 a_di(S *s, u16 i) { u8 o = f8(s); IO; return dpa(s, o + i); }
static inline u32 a_dind(S *s) { return s->DB << 16 | r16z(s, a_d(s)); }
static inline u32 a_dindy(S *s, int w) { u32 b = a_dind(s), a = b + s->Y; if (w || !X8 || (a ^ b) & 0xff00) IO; return a & 0xffffff; }
static inline u32 a_dxind(S *s) { return s->DB << 16 | r16z(s, a_di(s, s->X)); }
static inline u32 a_dl(S *s) { u32 p = a_d(s), v = r16z(s, p); return v | rd(s, (p + 2) & 0xffff) << 16; }
static inline u32 a_dly(S *s) { return (a_dl(s) + s->Y) & 0xffffff; }
static inline u32 a_sr(S *s) { u8 o = f8(s); IO; return (u16)(s->S + o); }
static inline u32 a_sry(S *s) { u32 p = a_sr(s); u32 b = s->DB << 16 | r16z(s, p); IO; return (b + s->Y) & 0xffffff; }
static void adc(S *s, u16 v) { int c = s->P & 1, r;
  if (M8) { u8 a = s->A; v &= 255; if (s->P & FD) { r = (a & 15) + (v & 15) + c; if (r > 9) r += 6; c = r > 15; r = (a & 0xf0) + (v & 0xf0) + (c << 4) + (r & 15); } else r = a + v + c;
    s->P = (s->P & ~(FV | FC)) | ((~(a ^ v) & (a ^ r) & 0x80) >> 1); if (s->P & FD && r > 0x9f) r += 0x60; if (r > 255) s->P |= FC; s->A = (s->A & 0xff00) | (u8)r; nz8(s, r); }
  else { u16 a = s->A; if (s->P & FD) { r = (a & 15) + (v & 15) + c; if (r > 9) r += 6; c = r > 15; r = (a & 0xf0) + (v & 0xf0) + (c << 4) + (r & 15); if (r > 0x9f) r += 0x60; c = r > 0xff; r = (a & 0xf00) + (v & 0xf00) + (c << 8) + (r & 255); if (r > 0x9ff) r += 0x600; c = r > 0xfff; r = (a & 0xf000) + (v & 0xf000) + (c << 12) + (r & 0xfff); } else r = a + v + c;
    s->P = (s->P & ~(FV | FC)) | ((~(a ^ v) & (a ^ r) & 0x8000) >> 9); if (s->P & FD && r > 0x9fff) r += 0x6000; if (r > 65535) s->P |= FC; s->A = r; nz16(s, r); } }
static void sbc(S *s, u16 v) { if (!(s->P & FD)) { adc(s, M8 ? (u8)~v : (u16)~v); return; }
  int n = M8 ? 2 : 4, r = 0, c = s->P & 1; u16 a = s->A; int bin = (M8 ? (u8)a - (u8)v : a - v) - !c; for (int i = 0; i < n; i++) { int t = (a >> 4 * i & 15) - (v >> 4 * i & 15) - !c; c = t >= 0; if (!c) t += 10; r |= (t & 15) << 4 * i; }
  u16 sg = M8 ? 0x80 : 0x8000; s->P = (s->P & ~(FV | FC)) | (c ? FC : 0) | (((a ^ v) & (a ^ bin) & sg) ? FV : 0); if (M8) s->A = (s->A & 0xff00) | r, nz8(s, r); else s->A = r, nz16(s, r); }
static inline void cmp(S *s, u16 a, u16 v, int b8) { if (b8) { a &= 255; v &= 255; nz8(s, a - v); } else nz16(s, a - v); s->P = (s->P & ~FC) | (a >= v); }
#define LDM(a) ({ u32 q = (a); M8 ? rd(s, q) : r16(s, q); })
static inline void stm(S *s, u32 a, u16 v, int b8) { wr(s, a, v); if (!b8) wr(s, (a + 1) & 0xffffff, v >> 8); }
static inline void seta(S *s, u16 v) { if (M8) s->A = (s->A & 0xff00) | (u8)v, nz8(s, v); else s->A = v, nz16(s, v); }
static inline void setx(S *s, u16 *r, u16 v) { if (X8) *r = (u8)v, nz8(s, v); else *r = v, nz16(s, v); }
static u16 rmwop(S *s, int k, u16 v) { int b = M8 != 0; u16 h = b ? 0x80 : 0x8000, m = b ? 0xff : 0xffff; int c = s->P & 1; u32 r = 0; v &= m;
  switch (k) { case 0: s->P = (s->P & ~1) | !!(v & h); r = v << 1; break; case 1: s->P = (s->P & ~1) | !!(v & h); r = v << 1 | c; break; case 2: s->P = (s->P & ~1) | (v & 1); r = v >> 1; break; case 3: s->P = (s->P & ~1) | (v & 1); r = v >> 1 | (c ? h : 0); break; case 4: r = v - 1; break; case 5: r = v + 1; break;
    case 6: s->P = (s->P & ~FZ) | ((s->A & v & m) ? 0 : FZ); return v | (s->A & m); case 7: s->P = (s->P & ~FZ) | ((s->A & v & m) ? 0 : FZ); return v & ~s->A; }
  r &= m; if (b) nz8(s, r); else nz16(s, r); return r; }
static void rmw(S *s, int k, u32 a) { u16 v = LDM(a); IO; v = rmwop(s, k, v); if (!M8) wr(s, (a + 1) & 0xffffff, v >> 8); wr(s, a, v); }
static inline void alu(S *s, int g, u16 v) { switch (g) { case 0: seta(s, s->A | v); break; case 1: seta(s, s->A & v); break; case 2: seta(s, s->A ^ v); break; case 3: adc(s, v); break; case 5: seta(s, v); break; case 6: cmp(s, s->A, v, M8); break; case 7: sbc(s, v); } }
static inline void br(S *s, int c) { int8_t o = f8(s); if (c) { IO; s->PC += o; } }
/* 單位元組指令被中斷時，它的空轉週期會變成讀 PC (RAM/慢速 ROM 8 clock，不是 6) */
static const u8 IMP[256] = {[0x0a]=1,[0x2a]=1,[0x4a]=1,[0x6a]=1,[0x1a]=1,[0x3a]=1,[0x88]=1,[0xc8]=1,[0xca]=1,[0xe8]=1,[0x18]=1,[0x38]=1,[0x58]=1,[0x78]=1,[0xd8]=1,[0xf8]=1,[0xb8]=1,[0x8a]=1,[0x98]=1,[0xa8]=1,[0xaa]=1,[0x9b]=1,[0xbb]=1,[0xba]=1,[0x9a]=1,[0x1b]=1,[0x3b]=1,[0x5b]=1,[0x7b]=1,[0xea]=1,[0xeb]=1,[0xfb]=1};
static void intr(S *s, u16 vec) { if (IMP[s->lop]) { rd(s, s->PB << 16 | s->PC); s->cyc -= 6; } rd(s, s->PB << 16 | s->PC); IO; if (!s->E) push(s, s->PB); push16(s, s->PC); push(s, s->P); s->P = (s->P & ~FD) | FI; s->PB = 0; s->PC = r16(s, vec); }
static void bit_(S *s, u16 v) { if (M8) s->P = (s->P & ~(FN | FV | FZ)) | (v & 0xc0) | ((s->A & v & 255) ? 0 : FZ); else s->P = (s->P & ~(FN | FV | FZ)) | (v >> 8 & 0xc0) | ((s->A & v) ? 0 : FZ); }
static void step(S *s) {
  HOOK(s);
  if (s->PC < 0x2000 && !(s->PB & 0x40) || (s->PB & 0xfe) == 0x7e) if (!s->ramexec) s->ramexec = 1, s->jsrc = s->lastpc, s->stopRam = s->PB << 16 | s->PC;
  s->lastpc = s->PB << 16 | s->PC; u8 op = f8(s); s->lop = op; int g = op >> 5; u32 a;
  if ((op & 3) == 3 || (op & 3) == 1 || (op & 0x1f) == 0x12) { int md = op & 0x1f, st = g == 4; a = 0xffffffff;
    switch (md) { case 0x01: a = a_dxind(s); break; case 0x03: a = a_sr(s); break; case 0x05: a = a_d(s); break; case 0x07: a = a_dl(s); break; case 0x09: if (st) { u16 v = M8 ? f8(s) : f16(s); s->P = (s->P & ~FZ) | ((s->A & v & (M8 ? 255 : 65535)) ? 0 : FZ); return; } else { u16 v = M8 ? f8(s) : f16(s); alu(s, g, v); return; }
      case 0x0d: a = a_abs(s); break; case 0x0f: a = a_al(s); break; case 0x11: a = a_dindy(s, st); break; case 0x12: a = a_dind(s); break; case 0x13: a = a_sry(s); break; case 0x15: a = a_di(s, s->X); break; case 0x17: a = a_dly(s); break; case 0x19: a = a_absi(s, s->Y, st); break; case 0x1d: a = a_absi(s, s->X, st); break; case 0x1f: a = a_alx(s); break; }
    if (a != 0xffffffff) { if (st) stm(s, a, s->A, M8); else alu(s, g, LDM(a)); return; } }
  switch (op) {
    case 0x00: f8(s); s->dead = 1; push(s, s->PB); push16(s, s->PC); push(s, s->P); s->P = (s->P & ~FD) | FI; s->PB = 0; s->PC = r16(s, s->E ? 0xfffe : 0xffe6); break;
    case 0x02: f8(s); s->dead = 2; push(s, s->PB); push16(s, s->PC); push(s, s->P); s->P = (s->P & ~FD) | FI; s->PB = 0; s->PC = r16(s, 0xffe4); break;
#define RM(k, b) case b + 6: a = a_d(s); rmw(s, k, a); break; case b + 0xe: a = a_abs(s); rmw(s, k, a); break; case b + 0x16: a = a_di(s, s->X); rmw(s, k, a); break; case b + 0x1e: a = a_absi(s, s->X, 1); rmw(s, k, a); break;
    RM(0, 0x00) RM(1, 0x20) RM(2, 0x40) RM(3, 0x60) RM(4, 0xc0) RM(5, 0xe0)
    case 0x04: rmw(s, 6, a_d(s)); break; case 0x0c: rmw(s, 6, a_abs(s)); break; case 0x14: rmw(s, 7, a_d(s)); break; case 0x1c: rmw(s, 7, a_abs(s)); break;
    case 0x0a: IO; seta(s, rmwop(s, 0, s->A)); break; case 0x2a: IO; seta(s, rmwop(s, 1, s->A)); break; case 0x4a: IO; seta(s, rmwop(s, 2, s->A)); break; case 0x6a: IO; seta(s, rmwop(s, 3, s->A)); break; case 0x3a: IO; seta(s, s->A - 1); break; case 0x1a: IO; seta(s, s->A + 1); break;
    case 0x08: IO; push(s, s->P); break; case 0x28: IO; IO; setp(s, pop(s)); break;
    case 0x0b: IO; push16(s, s->D); break; case 0x2b: IO; IO; s->D = pop16(s); nz16(s, s->D); break;
    case 0x4b: IO; push(s, s->PB); break; case 0x8b: IO; push(s, s->DB); break; case 0xab: IO; IO; s->DB = pop(s); nz8(s, s->DB); break;
    case 0x48: IO; if (M8) push(s, s->A); else push16(s, s->A); break; case 0x68: IO; IO; if (M8) seta(s, pop(s)); else seta(s, pop16(s)); break;
    case 0xda: IO; if (X8) push(s, s->X); else push16(s, s->X); break; case 0xfa: IO; IO; setx(s, &s->X, X8 ? pop(s) : pop16(s)); break;
    case 0x5a: IO; if (X8) push(s, s->Y); else push16(s, s->Y); break; case 0x7a: IO; IO; setx(s, &s->Y, X8 ? pop(s) : pop16(s)); break;
    case 0x10: br(s, !(s->P & FN)); break; case 0x30: br(s, s->P & FN); break; case 0x50: br(s, !(s->P & FV)); break; case 0x70: br(s, s->P & FV); break; case 0x90: br(s, !(s->P & FC)); break; case 0xb0: br(s, s->P & FC); break; case 0xd0: br(s, !(s->P & FZ)); break; case 0xf0: br(s, s->P & FZ); break; case 0x80: br(s, 1); break;
    case 0x82: { u16 o = f16(s); IO; s->PC += o; break; } case 0x62: { u16 o = f16(s); IO; push16(s, s->PC + o); break; }
    case 0x18: IO; s->P &= ~FC; break; case 0x38: IO; s->P |= FC; break; case 0x58: IO; s->P &= ~FI; break; case 0x78: IO; s->P |= FI; break; case 0xb8: IO; s->P &= ~FV; break; case 0xd8: IO; s->P &= ~FD; break; case 0xf8: IO; s->P |= FD; break;
    case 0x1b: IO; s->S = s->A; break; case 0x3b: IO; s->A = s->S; nz16(s, s->A); break; case 0x5b: IO; s->D = s->A; nz16(s, s->D); break; case 0x7b: IO; s->A = s->D; nz16(s, s->A); break;
    case 0x20: { u16 t = f16(s); IO; push16(s, s->PC - 1); s->PC = t; break; } case 0x22: { u16 t = f16(s); push(s, s->PB); IO; u8 b = f8(s); push16(s, s->PC - 1); s->PC = t; s->PB = b; break; }
    case 0xfc: { u16 t = f16(s); IO; push16(s, s->PC - 1); t += s->X; s->PC = rd(s, s->PB << 16 | t) | rd(s, s->PB << 16 | (u16)(t + 1)) << 8; break; }
    case 0x4c: s->PC = f16(s); break; case 0x5c: { u32 t = f24(s); s->PC = t; s->PB = t >> 16; break; } case 0x6c: { u16 t = f16(s); s->PC = r16z(s, t); break; } case 0x7c: { u16 t = f16(s) + s->X; IO; s->PC = rd(s, s->PB << 16 | t) | rd(s, s->PB << 16 | (u16)(t + 1)) << 8; break; } case 0xdc: { u16 t = f16(s); u16 p = r16z(s, t); s->PB = rd(s, (u16)(t + 2)); s->PC = p; break; }
    case 0x40: IO; IO; setp(s, pop(s)); s->PC = pop16(s); if (!s->E) s->PB = pop(s); break; case 0x60: IO; IO; s->PC = pop16(s) + 1; IO; break; case 0x6b: IO; IO; s->PC = pop16(s) + 1; s->PB = pop(s); break;
    case 0x24: bit_(s, LDM(a_d(s))); break; case 0x2c: bit_(s, LDM(a_abs(s))); break; case 0x34: bit_(s, LDM(a_di(s, s->X))); break; case 0x3c: bit_(s, LDM(a_absi(s, s->X, 0))); break;
    case 0x44: case 0x54: { u8 db = f8(s), sb = f8(s); s->DB = db; u8 v = rd(s, sb << 16 | s->X); wr(s, db << 16 | s->Y, v); IO; IO; int dl = op == 0x54 ? 1 : -1; if (X8) s->X = (u8)(s->X + dl), s->Y = (u8)(s->Y + dl); else s->X += dl, s->Y += dl; if (s->A-- != 0) s->PC -= 3; break; }
    case 0x64: stm(s, a_d(s), 0, M8); break; case 0x74: stm(s, a_di(s, s->X), 0, M8); break; case 0x9c: stm(s, a_abs(s), 0, M8); break; case 0x9e: stm(s, a_absi(s, s->X, 1), 0, M8); break;
    case 0x84: stm(s, a_d(s), s->Y, X8); break; case 0x8c: stm(s, a_abs(s), s->Y, X8); break; case 0x94: stm(s, a_di(s, s->X), s->Y, X8); break; case 0x86: stm(s, a_d(s), s->X, X8); break; case 0x8e: stm(s, a_abs(s), s->X, X8); break; case 0x96: stm(s, a_di(s, s->Y), s->X, X8); break;
#define LDX_(a) ({ u32 q = (a); X8 ? rd(s, q) : r16(s, q); })
    case 0xa0: setx(s, &s->Y, X8 ? f8(s) : f16(s)); break; case 0xa4: setx(s, &s->Y, LDX_(a_d(s))); break; case 0xac: setx(s, &s->Y, LDX_(a_abs(s))); break; case 0xb4: setx(s, &s->Y, LDX_(a_di(s, s->X))); break; case 0xbc: setx(s, &s->Y, LDX_(a_absi(s, s->X, 0))); break;
    case 0xa2: setx(s, &s->X, X8 ? f8(s) : f16(s)); break; case 0xa6: setx(s, &s->X, LDX_(a_d(s))); break; case 0xae: setx(s, &s->X, LDX_(a_abs(s))); break; case 0xb6: setx(s, &s->X, LDX_(a_di(s, s->Y))); break; case 0xbe: setx(s, &s->X, LDX_(a_absi(s, s->Y, 0))); break;
    case 0xc0: cmp(s, s->Y, X8 ? f8(s) : f16(s), X8); break; case 0xc4: cmp(s, s->Y, LDX_(a_d(s)), X8); break; case 0xcc: cmp(s, s->Y, LDX_(a_abs(s)), X8); break; case 0xe0: cmp(s, s->X, X8 ? f8(s) : f16(s), X8); break; case 0xe4: cmp(s, s->X, LDX_(a_d(s)), X8); break; case 0xec: cmp(s, s->X, LDX_(a_abs(s)), X8); break;
    case 0x88: IO; setx(s, &s->Y, s->Y - 1); break; case 0xc8: IO; setx(s, &s->Y, s->Y + 1); break; case 0xca: IO; setx(s, &s->X, s->X - 1); break; case 0xe8: IO; setx(s, &s->X, s->X + 1); break;
    case 0x8a: IO; seta(s, s->X); break; case 0x98: IO; seta(s, s->Y); break; case 0xa8: IO; setx(s, &s->Y, s->A); break; case 0xaa: IO; setx(s, &s->X, s->A); break; case 0x9b: IO; setx(s, &s->Y, s->X); break; case 0xbb: IO; setx(s, &s->X, s->Y); break; case 0xba: IO; setx(s, &s->X, s->S); break; case 0x9a: IO; s->S = s->E ? 0x100 | (u8)s->X : s->X; break;
    case 0xc2: { u8 v = f8(s); IO; setp(s, s->P & ~v); break; } case 0xe2: { u8 v = f8(s); IO; setp(s, s->P | v); break; }
    case 0xeb: IO; IO; s->A = s->A >> 8 | s->A << 8; nz8(s, s->A); break; case 0xfb: { u8 c = s->P & 1; IO; s->P = (s->P & ~1) | s->E; s->E = c; if (c) { s->P |= FM | FX; s->X &= 255; s->Y &= 255; s->S = 0x100 | (u8)s->S; } break; }
    case 0xf4: push16(s, f16(s)); break; case 0xd4: push16(s, r16z(s, a_d(s))); break;
    case 0xea: IO; break; case 0x42: f8(s); break; case 0xcb: IO; IO; s->wai = 1; break; case 0xdb: s->dead = 3; s->PC--; IO; break;
    default: fprintf(stderr, "op %02X\n", op); s->dead = 9; }
}
/* 跑到下一次 vblank 開始 (第 225 線)。手把在這時鎖定。 */
#define LL(s) ((s)->line == 240 && (((s)->frame + PAR) & 1) || (s)->line == 224 ? 1360 : (s)->line == 225 ? 1368 : 1364) /* 224/225：NMI 比線起點早 4 clock 被看到 */
static int NK = 2, IK = -6; /* NMI / IRQ 訊號要早於指令結束幾個 clock 才會被接受 (用 BizHawk 紀錄校正) */
/* 經驗規則：RAM 迴圈以最後週期前為準；遊戲本體 (ROM) 用固定門檻才與 BizHawk 4,669 幀全同 (原因未查明) */
#define LCX(s) ((s)->PC < 0x2000 && !((s)->PB & 0x40) ? (s)->lc - 6 : 0)
#define NMIOK(s) ((s)->line != 225 || (s)->cyc - 40 - LCX(s) >= NK)
#define IRQOK(s) ((s)->line != (s)->r42[9] || (s)->cyc - 40 - LCX(s) >= ((s)->r42[0] >> 4 & 1 ? 538 - (((s)->total + DR) & 7) : 0) + IK) /* H 模式：遊戲的 HTIME=136 剛好落在 DRAM 更新處 */
static void line_ev(S *s) { u8 lc = s->lc; int ll = LL(s); s->cyc -= ll; s->total += ll; s->line++;
  if (s->line == 262) { s->line = 0; s->nmif = 0; s->frame++; hdma_init(s); }
  if (s->line < 225) { if (s->hdmaen) hdma_run(s); } s->cyc += 40; s->lc = lc;
  int m = s->r42[0] >> 4 & 3; if (m == 2 && s->line == (s->r42[9] | (s->r42[10] & 1) << 8)) s->irqf = 1; if (m == 1) s->irqf = 1; if (m == 3 && s->line == (s->r42[9] | (s->r42[10] & 1) << 8)) s->irqf = 1; }
/* 一幀 = 從第 225 線 (觸發 NMI、鎖定手把) 到下一次第 225 線之前，與 BizHawk 的切點相同 */
static void frame(S *s, u16 p1, u16 p2) {
  if (s->line == 225) { s->nmif = 1; if (s->r42[0] & 0x80) s->nmi = 1; if (s->r42[0] & 1) { s->pad[0][0] = p1; s->pad[0][1] = p1 >> 8; s->pad[1][0] = p2; s->pad[1][1] = p2 >> 8; } }
  for (;;) {
    while (s->cyc >= LL(s)) { line_ev(s); if (s->line == 225) return; }
    if (s->lock) s->lock--; else if (s->nmi && NMIOK(s)) { s->nmi = 0; s->wai = 0; intr(s, s->E ? 0xfffa : 0xffea); }
    else if (s->irqf && !(s->P & FI) && IRQOK(s)) { s->wai = 0; intr(s, s->E ? 0xfffe : 0xffee); }
    if (s->irqf) s->wai = 0;
    if (s->wai) { s->cyc = LL(s); continue; }
    if (s->PC == 0x80a1 && (s->PB & 0x7f) == 0 && !s->w[0xb9d]) { int k = (LL(s) - s->cyc) / 44; if (k > 1) s->cyc += 44 * (k - 1); }
    if (s->PC == 0x8097 && (s->PB & 0x7f) == 0) { s->dead |= 0x10; s->cyc = LL(s); continue; }
    step(s); }
}
static void loadrom(const char *p) { FILE *f = fopen(p, "rb"); if (!f) { perror(p); exit(1); } ROM = malloc(0x200000); ROMN = fread(ROM, 1, 0x200000, f); fclose(f); }
static void reset(S *s) { memset(s, 0, sizeof *s); s->E = 1; s->P = FM | FX | FI; s->S = 0x1ff; s->PC = ROM[0x7ffc] | ROM[0x7ffd] << 8; memset(s->w, 0x55, sizeof s->w); }
/* 由 BizHawk 存下的 128KB WRAM 接著跑：主迴圈閒置時，所有工作的狀態都在 WRAM */
static int import(S *s, const char *p) { memset(s, 0, sizeof *s); FILE *f = fopen(p, "rb"); if (!f) return 0; fread(s->w, 1, 0x20000, f); fclose(f); s->PC = 0x80a1; s->PB = 0x80; s->DB = 0x86; s->S = 0x2ff; s->P = 0x32; s->fast = 1; s->r42[0] = s->w[0xc2]; s->line = 225; s->total = 0; return 1; }
