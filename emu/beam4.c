/* beam3.c : 同 beam.c，但保留各種「格子裡還留著大數字」的狀態，並記下任何時候的觸發。火花山貘關最快觸發溢位的路線 : ROM 起點 輸出 每層保留數 每步幀數 [種子] */
#include "snes.h"
#include <omp.h>
#include <math.h>
#define ML 1200
typedef struct { int par; u16 act; int sc; u32 key; short x, y; u16 vs; u8 tr; } C;
static int FVT[512][256]; static u8 CNT[512][256][32]; static int PX_[2000], PY_[2000], PL_[2000], PN; static int prog(int x, int y) { float best = -1e9; for (int i = 0; i + 1 < PN; i++) { float dx = PX_[i + 1] - PX_[i], dy = PY_[i + 1] - PY_[i], n = dx * dx + dy * dy, t = n ? ((x - PX_[i]) * dx + (y - PY_[i]) * dy) / n : 0; t = t < 0 ? 0 : t > 1 ? 1 : t; float ex = fabsf(x - PX_[i] - t * dx), ey = fabsf(y - PY_[i] - t * dy), d = ex + ey; if (d > 90) continue; float g = PL_[i] + t * (PL_[i + 1] - PL_[i]) - d * .6f - (d > 36 ? (d - 36) * 3 : 0); if (g > best) best = g; } return best < -1e8 ? -1 : (int)(best * 4) + 400; }
static int WIN = 40, CAP = 6, GS = 3;
static const u16 ACT[] = {0x0100, 0x8100, 0xC100, 0x4100, 0x0000, 0x8000, 0x0200, 0x8200, 0x0900, 0x0800, 0x8800, 0x8900, 0x0400, 0x0600};
#define NA (sizeof ACT / sizeof *ACT)
static int cmpc(const void *a, const void *b) { return ((C *)b)->sc - ((C *)a)->sc; }
static int *PAR_[ML]; static u16 *AC_[ML];
#define W16(s, a) ((s)->w[a] | (s)->w[(a) + 1] << 8)
int main(int c, char **v) { loadrom(v[1]); { FILE *f = fopen("tmp/v/path.txt", "r"); while (fscanf(f, "%d %d %d", PX_ + PN, PY_ + PN, PL_ + PN) == 3) PN++; fclose(f); } int K = atoi(v[4]), F = atoi(v[5]); uint64_t sd = c > 6 ? atoi(v[6]) : 1; S *A = malloc(sizeof(S) * (size_t)K), *B = malloc(sizeof(S) * (size_t)K); import(A, v[2]); if (c > 7) WIN = atoi(v[7]); if (c > 8) CAP = atoi(v[8]); if (c > 9) GS = atoi(v[9]); int n = 1, best = 1 << 30; C *q = malloc(sizeof(C) * K * NA); double t0 = omp_get_wtime();
  for (int L = 0; L < ML; L++) { int m = n * NA;
#pragma omp parallel
    { S *s = malloc(sizeof *s);
#pragma omp for schedule(dynamic, 16)
      for (int j = 0; j < m; j++) { memcpy(s, A + j / NA, sizeof *s); u16 a = ACT[j % NA]; int bad = 0; q[j].tr = 0; for (int k = 0; k < F; k++) { u16 p = a; if ((a & 0x4000) && k * 2 >= F) p &= ~0x4000; frame(s, p, 0); if (s->ramexec && !s->dead) { q[j].tr = k + 1; bad = 1; break; } if (s->ramexec || s->dead || !s->w[0xbcf] || (s->w[0xbcf] & 0x80) || s->w[0xd2] != 4) { bad = 1; break; } }
        int x = W16(s, 0xbad), y = W16(s, 0xbb0); q[j].par = j; q[j].act = a;  q[j].x = x; q[j].y = y; q[j].vs = (s->w[0xbc3] & 0x80 ? 1 : 0) | (s->w[0xbc2] | s->w[0xbc3] ? 2 : 0); for (int z = 0; z < 3; z++) if (s->w[0xe68 + 64 * z + 0x37] >= 0x40) q[j].vs |= 4 << z;
        u32 h = x * 7919u + y * 104729u + s->w[0xbac] * 31u; for (int k = 0xba8; k < 0xbe0; k++) h = h * 16777619u ^ s->w[k]; for (int z = 0; z < 3; z++) h = h * 31 + (s->w[0xe68 + 64 * z + 0x37] >= 0x40); q[j].key = h ? h : 1; q[j].sc = bad || x > 0xc00 || y > 0x7ff ? -1 : (int)((h ^ (u32)sd * 0x9E3779B9u) * 2654435761u >> 24); }
      free(s); }
    /* 依高度帶 (16px) 分組保留 x 最大者 */
    static u32 seen[1 << 20]; memset(seen, 0, sizeof seen); memset(CNT, 0, sizeof CNT); int *pick = malloc(sizeof(int) * K), np = 0, t1 = L * F + 1, mxx = 0;
    for (int j = 0; j < m; j++) if (q[j].sc >= 0) { int *f = &FVT[q[j].x >> GS][q[j].y >> GS]; if (!*f) *f = t1; int st = t1 - *f; if (st > WIN) q[j].sc = -1; else { int g = prog(q[j].x, q[j].y); if (g < 0) { q[j].sc = -1; continue; } q[j].sc += g * 64 + (WIN - st) / 4 + W16(A + q[j].par / NA, 0xbcf) % 256 * 16; } }
    static int NT = 0, FL = 0; for (int j = 0; j < m; j++) if (q[j].tr && NT < 200) { int len = L * F + q[j].tr; static u16 b[ML * 16]; int id = j / NA; for (int l = L - 1; l >= 0; l--) { for (int z = 0; z < F; z++) { u16 p = AC_[l][id]; if ((p & 0x4000) && z * 2 >= F) p &= ~0x4000; b[l * F + z] = p; } id = PAR_[l][id]; }
      for (int z = 0; z < q[j].tr; z++) { u16 p = q[j].act; if ((p & 0x4000) && z * 2 >= F) p &= ~0x4000; b[L * F + z] = p; } char nm[200]; sprintf(nm, "%s.t%03d", v[3], NT++); FILE *g = fopen(nm, "w"); for (int z = 0; z < len; z++) fprintf(g, "%04X 0000\n", b[z]); fclose(g); if (len < best) best = len; if (NT < 20) printf("** 觸發：%d 幀 x %04X y %04X %s\n", len, q[j].x, q[j].y, nm); fflush(stdout); if (!FL) FL = L; }
    if (NT >= 200 || FL && L > FL + 25) break;
    qsort(q, m, sizeof *q, cmpc);
    for (int cap = 1; cap <= CAP && np < K; cap++) for (int j = 0; j < m && np < K; j++) { if (q[j].sc < 0) break; if (q[j].vs & 0x8000) continue; u8 *cn = &CNT[q[j].x >> GS][q[j].y >> GS][q[j].vs & 31]; if (*cn >= cap) continue; u32 h = q[j].key & 0xfffff; int dup = 0; while (seen[h]) { if (seen[h] == q[j].key) { dup = 1; break; } h = (h + 1) & 0xfffff; } q[j].vs |= 0x8000; if (dup) continue; seen[h] = q[j].key; ++*cn; pick[np++] = j; if (q[j].x > mxx) mxx = q[j].x; if (np == 1) printf("  首 %04X,%04X 進度 %d hp %d st %02X\n", q[j].x, q[j].y, prog(q[j].x, q[j].y) / 4, (A + q[j].par / NA)->w[0xbcf], (A + q[j].par / NA)->w[0xbaa]); }
    PAR_[L] = malloc(4 * np); AC_[L] = malloc(2 * np);
#pragma omp parallel for schedule(dynamic, 16)
    for (int i = 0; i < np; i++) { C *e = q + pick[i]; memcpy(B + i, A + e->par / NA, sizeof(S)); for (int k = 0; k < F; k++) { u16 p = e->act; if ((p & 0x4000) && k * 2 >= F) p &= ~0x4000; frame(B + i, p, 0); } PAR_[L][i] = e->par / NA; AC_[L][i] = e->act; }
    free(pick); S *t = A; A = B; B = t; n = np; if (!n) { printf("空了\n"); break; }
    if (L % 10 == 0) { int h[8] = {0}; for (int i = 0; i < n; i++) { int z = 0; for (int k = 0; k < 3; k++) if (A[i].w[0xe68 + 64 * k + 0x37] >= 0x40) z |= 1 << k; h[z]++; } for (int k = 0; k < 8; k++) printf("%d ", h[k]); printf("幀 %d 保留 %d 最遠 x %04X  %.0f 秒\n", (L + 1) * F, n, mxx, omp_get_wtime() - t0); fflush(stdout); }
    if (mxx > 0x680) { static int nt = 0; int nb = n, nspawn = 0, nstale = 0;
#pragma omp parallel for schedule(dynamic, 1) reduction(+:nspawn, nstale)
      for (int i = 0; i < nb; i++) { int x0 = W16(A + i, 0xbad); if (x0 < 0x681 || x0 > 0x6d0) continue; S *s = malloc(sizeof *s); static __thread u16 in[80];
        for (int m = 0; m < 24; m++) { memcpy(s, A + i, sizeof *s); int sp = -1, k; int jump = m & 1, per = 4 + (m >> 1) % 3 * 2, ph = (m / 6) * per / 4;     /* 往左、連射，可按住跳 */
          for (k = 0; k < 70 && (L + 1) * F + k < best + 12; k++) { u16 p = 0x200 | (jump ? 0x8000 : 0) | ((k + ph) % per < per / 2 ? 0x4000 : 0); in[k] = p; frame(s, p, 0); if (s->ramexec || s->dead) break;
            if (sp < 0) for (int z = 0; z < 15; z++) { u8 *e = s->w + 0xe68 + 64 * z; if (e[0] && e[10] == 0x37 && e[11] == 1 && (e[5] | e[6] << 8) < 0x610) { sp = k; if (e[0x37] >= 0x40 && e[0x37] != 0xff) nstale++; nspawn++; break; } }
            if (sp >= 0 && k > sp + 16) break; }
          if (s->ramexec && !(s->dead && s->dead != 17)) {
#pragma omp critical
            { int len = (L + 1) * F + k + 1; if (len < best) best = len; if (nt < 300) { static u16 b[ML * 16]; int id = i; for (int l = L; l >= 0; l--) { for (int z = 0; z < F; z++) { u16 p = AC_[l][id]; if ((p & 0x4000) && z * 2 >= F) p &= ~0x4000; b[l * F + z] = p; } id = PAR_[l][id]; } char nm[200]; sprintf(nm, "%s.t%03d", v[3], nt++); FILE *g = fopen(nm, "w"); for (int z = 0; z < (L + 1) * F; z++) fprintf(g, "%04X 0000\n", b[z]); for (int z = 0; z <= k; z++) fprintf(g, "%04X 0000\n", in[z]); fclose(g); printf("** 觸發：%d 幀 (往回 %d) 掉頭 x %04X m%d %s dead%d\n", len, k + 1, x0, m, nm, s->dead); fflush(stdout); } } } }
        free(s); }
      if (nspawn) { printf("  幀 %d 折返測試：燈出現 %d 次，格子有大數字 %d\n", (L + 1) * F, nspawn, nstale); fflush(stdout); }
      if ((L + 1) * F > best + 12) break; } }
  printf("最佳 %d\n", best); }
