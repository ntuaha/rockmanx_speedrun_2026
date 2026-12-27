#include "snes.h"
#include <omp.h>
typedef unsigned long long u64;
/* solve2 ROM 起點 按鍵檔|- 輸出檔 目標位址 "偏移:值 ..." : 固定樣板，只有「離開迴圈」那兩步需要試 */
#define W 64
static u32 rs(u64 *r) { *r ^= *r << 13; *r ^= *r >> 7; *r ^= *r << 17; return *r >> 20; }
typedef struct { S s; u16 h[1200][2]; int n; } N; static N *cur, *nxt; static int cn; static int T; static int S0;
static int ok(S *s) { return !s->dead && s->PB == 0 && s->PC >= 0xa7 && s->PC <= 0xb0 && s->S == S0 && s->D == 0 && s->DB == 0x80 && !s->E && (s->P & 0x38) == 0x30 && (u8)s->X == 0 && (s->r42[0] & 0x81) == 0x81 && !(s->w[0xa2] | s->w[0xa3] | s->w[0xa4]); }
static u8 wr_[64], wv[64]; static int wn;
static int mem(S *s) { for (int i = 0; i < wn; i++) if (s->w[T + wr_[i]] != wv[i]) return 0; return 1; }
#define P(l, h) ((h) << 8 | (l))
/* kind: 終點條件 pc / a(-1 不管) */
static int step1(const char *nm, u16 (*gen)(u64 *, int, int, u16 *), int arg, int pc, int a, int maxn, int need) { int nn = 0; double t0 = omp_get_wtime();
#pragma omp parallel
  { S *t = malloc(sizeof *t); u64 rr = 0x9E3779B97F4A7C15ull * (omp_get_thread_num() + 17) ^ (u64)(t0 * 1e6), *r = &rr; for (int i = 0; i < 9; i++) rs(r); u16 h[8][2];
    while (nn < need && omp_get_wtime() - t0 < (maxn > 1 ? 40 : 1)) { int bi = rs(r) % cn, L = maxn > 1 ? 1 + rs(r) % maxn : 1, i; *t = cur[bi].s; for (i = 0; i < L; i++) { u16 d; u16 c = gen(r, arg, L > 1 && i < L - 1 || maxn > 1 && rs(r) % 2, &d); h[i][0] = c; h[i][1] = d; frame(t, c, d); if (!ok(t)) break; }
      if (i < L || pc && t->PC != pc || a >= 0 && (u8)t->A != a || !mem(t)) continue;
#pragma omp critical
      if (nn < need) { nxt[nn].s = *t; memcpy(nxt[nn].h, cur[bi].h, sizeof cur[bi].h); nxt[nn].n = cur[bi].n; for (i = 0; i < L; i++) nxt[nn].h[nxt[nn].n][0] = h[i][0], nxt[nn].h[nxt[nn].n++][1] = h[i][1]; nn++; } } free(t); }
  if (!nn) { printf("  卡在 %s\n", nm); return 0; } N *q = cur; cur = nxt; nxt = q; cn = nn; return 1; }
static u16 g_fix(u64 *r, int a, int x, u16 *d) { static const u16 F[][2] = {{P(0x80, 0xfe), P(0x80, 0xf8)}, {P(0xe0, 0x02), P(0x80, 0xf7)}, {P(0x80, 0xfe), P(0x80, 0xfe)}, {P(0x80, 0x06), P(0x80, 0xfe)}, {P(0, 2), P(0x80, 0xf7)}}; *d = F[a][1]; return a == 4 ? T >> 8 << 8 | (T & 0xf0) : F[a][0]; }
static u16 g_v(u64 *r, int v, int x, u16 *d) { *d = P(0xa0, v); return P((rs(r) & 0xe0) | 0x10, 0x98); }
static u16 g_w(u64 *r, int y, int x, u16 *d) { *d = P(0xa0, y); return P(rs(r) & 1 ? 0xc0 : 0xe0, 0x99); }
static u16 g_out(u64 *r, int a, int x, u16 *d) { if (!x) { *d = P(0x80, 0xf8); return P(0x80, 0xfe); } static const u8 H[] = {0xfe, 0xf8, 0xf7, 0xfa, 0xfc, 0xf9, 0, 2, 4, 6, 0xea, 0x98}; *d = P(rs(r) & 3 ? 0x80 : rs(r) & 0xf0, rs(r) % 3 ? H[rs(r) % 12] : rs(r)); return P(rs(r) & 1 ? 0x80 : rs(r) & 0xf0, rs(r) % 3 ? H[rs(r) % 12] : rs(r)); }
int main(int c, char **v) { loadrom(v[1]); cur = calloc(W, sizeof(N)); nxt = calloc(W, sizeof(N)); T = strtol(v[5], 0, 16); S *s = &cur[0].s; import(s, v[2]); cn = 1; S0 = 0x2f0;
  if (v[3][0] == '-') { memset(s->w + 0xa0, 0, 0x20); s->w[0xad] = 0x80; s->w[0xae] = 0xfe; s->w[0xaf] = 0x80; s->w[0xb0] = 0xfe; s->PB = 0; s->DB = 0x80; s->D = 0; s->S = S0; s->PC = 0xad; s->P = 0x70; s->A = 0x2f0; s->w[0xc2] = s->r42[0] = 0xb1; s->r42[7] = 0x88; s->r42[9] = 0x47; s->w[0x1f48] = 0; s->w[0xba2] = 0x80; s->w[0xba5] = s->w[0xb9d] = s->w[0xba0] = 0xff; s->cyc = 200; memset(s->w + 0x200, 0xff, 0x100); }
  else { FILE *f = fopen(v[3], "r"); unsigned p, p2; char l[99]; while (fgets(l, 99, f)) { p2 = 0; sscanf(l, "%x %x", &p, &p2); frame(s, p, p2); } s->dead = 0; } S0 = s->S;
  printf("起始 PC %02X%04X S%04X P%02X %s\n", s->PB, s->PC, s->S, s->P, ok(s) ? "可用" : "不合"); if (!step1("進入 A7", g_out, 0, 0xa7, -1, 3, W)) return 1;
  for (char *p = v[6]; p && *p;) { unsigned y, b; if (sscanf(p, "%x:%x", &y, &b) != 2) break; double t0 = omp_get_wtime();
    if (!step1("A9", g_fix, 1, 0xa9, -1, 1, 16)) return 1; if (!step1("V", g_v, b, 0, b, 1, W)) return 1; if (!step1("離開V", g_out, 0, 0xa7, b, 3, W)) return 1;
    if (!step1("park", g_fix, 2, 0xa7, b, 1, 16)) return 1; if (!step1("AF", g_fix, 3, 0xaf, b, 1, 16)) return 1; if (!step1("addr", g_fix, 4, 0xaf, b, 1, 16)) return 1; wr_[wn] = y; wv[wn++] = b; if (!step1("W", g_w, y, 0, b, 1, W)) return 1; if (!step1("離開W", g_out, 0, 0xa7, -1, 3, W)) return 1;
    int m = 0; for (int i = 1; i < cn; i++) if (cur[i].n < cur[m].n) m = i; printf("寫入 +%02X = %02X 完成，累計 %d 幀，%.1f 秒\n", y, b, cur[m].n, omp_get_wtime() - t0); fflush(stdout); FILE *f = fopen(v[4], "w"); for (int i = 0; i < cur[m].n; i++) fprintf(f, "%04X %04X\n", cur[m].h[i][0], cur[m].h[i][1]); fclose(f); p = strchr(p, ' '); if (!p) break; p++; } 
  /* 第二段：JMP $0200 → 載入器每幀收 1 byte → 跳到 P */
  if (c > 7) { FILE *f = fopen(v[7], "rb"); u8 P_[256]; int pn = fread(P_, 1, 256, f); fclose(f);
    if (!step1("park", g_fix, 2, 0xa7, -1, 1, 16) || !step1("AF", g_fix, 3, 0xaf, -1, 1, 16) || !step1("addr", g_fix, 4, 0xaf, -1, 1, 16)) return 1;
    N *n = &cur[0]; for (int i = 1; i < cn; i++) if (cur[i].n < n->n) n = &cur[i]; S *t = malloc(sizeof *t), *q = malloc(sizeof *q);
#define FR(a, b) { n->h[n->n][0] = (a); n->h[n->n++][1] = (b); frame(&n->s, (a), (b)); }
    FR(P(0xe0, 0x4c), P(0, 0xff)); printf("跳進載入器 PC %02X%04X S%04X\n", n->s.PB, n->s.PC, n->s.S);
    for (int i = 0; i < pn; i++) { u16 a = P(0, P_[i]), d = P(0, 0x10 + i); int g = 0; for (int k = 0; k < 3 && !g; k++) { *t = n->s; u16 pre[2][2]; int m = 0; if (k >= 1) { pre[m][0] = n->h[n->n - 1][0]; pre[m++][1] = P(0, 0xff); } if (k == 2) { pre[m][0] = a; pre[m++][1] = P(0, 0xff); } for (int j = 0; j < m; j++) frame(t, pre[j][0], pre[j][1]); frame(t, a, d); int bad = 0; for (int j = 0; j <= i; j++) if (t->w[T + 0x10 + j] != P_[j]) bad = 1; if (!bad && t->PC >= T && t->PC < T + 9 && t->S == S0) { for (int j = 0; j < m; j++) FR(pre[j][0], pre[j][1]); FR(a, d); g = 1; } } if (!g) { for (int j = 0; j < 32; j++) printf("%02X ", n->s.w[T + j]); printf("| t PC %02X%04X S%04X P%02X Y%02X dead%X A8 %02X AE %02X [%02X]\n", t->PB, t->PC, t->S, t->P, t->Y, t->dead, t->w[0xa8], t->w[0xae], t->w[T + 0x10]); printf("P 第 %d byte 失敗 PC %04X\n", i, n->s.PC); return 1; } }
    printf("P 寫完，累計 %d 幀\n", n->n); FR(n->h[n->n - 1][0], P(0, 0xff)); { int bad = 0; for (int i = 0; i < pn; i++) if (n->s.w[T + 0x10 + i] != P_[i]) bad++; printf("跳進 P 前核對：%d bytes 不符\n", bad); } FR(P(0, 7), P(0, 8)); int m0 = n->n; f = fopen(v[4], "w"); for (int i = 0; i < n->n; i++) fprintf(f, "%04X %04X\n", n->h[i][0], n->h[i][1]); fclose(f);
    u32 last = 0; for (int i = 0; i < 26000; i++) { if (i % 800 == 0) printf("  %d PC %02X%04X S%04X B3 %02X 1E48 %02X %02X %02X 1F7F %02X D %02X%02X%02X 1E58 %02X%02X 0B9B %02X 0B9E %02X A0 %02X job0 %02X %02X s%02X%02X j1 %02X j2 %02X\n", i, n->s.PB, n->s.PC, n->s.S, n->s.w[0xb3], n->s.w[0x1e48], n->s.w[0x1e49], n->s.w[0x1e4a], n->s.w[0x1f7f], n->s.w[0xd1], n->s.w[0xd2], n->s.w[0xd3], n->s.w[0x1e59], n->s.w[0x1e58], n->s.w[0xb9b], n->s.w[0xb9e], n->s.w[0xa0], n->s.w[0x30], n->s.w[0x31], n->s.w[0x35], n->s.w[0x34], n->s.w[0x40], n->s.w[0x50]); if (i >= 0 && i < 40000 && i % 800 == 0 && i) { int sp = n->s.w[0x34] | n->s.w[0x35] << 8; if (i < 1700) { for (int j = 1; j < 14; j++) printf(" %02X", n->s.w[(sp + j) & 0x1fff]); puts(""); } } frame(&n->s, 0, 0); u8 *w = n->s.w; u32 k = w[0xd1] << 24 | w[0xd2] << 16 | w[0xd3] << 8 | w[0x1f7f]; if (k != last || n->s.dead) { printf("+%d D1-4 %02X%02X%02X%02X 1F7A %02X 1F7F %02X PC %02X%04X dead %X\n", i, w[0xd1], w[0xd2], w[0xd3], w[0xd4], w[0x1f7a], w[0x1f7f], n->s.PB, n->s.PC, n->s.dead); last = k; if (n->s.dead) break; } } } }
