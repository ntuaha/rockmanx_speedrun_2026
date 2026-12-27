/* fakeconsole.c : 在 simavr 裡跑真的韌體，另一頭假裝成主機。序列埠接到 pty。
   fakeconsole pad.hex sfc|fc 幀數 每幀Latch數 速度(1=即時,0=最快) 輸出.bin [每幾幀一個沒有讀的幀] [DPCM雜訊=1] [開機延遲秒]
   輸出: 每次 Latch 4 byte (和按鍵流同格式)。時序: SFC 取自 SNESdev 的自動讀取 (Latch 12us, Clock 週期 12us)；FC 取自 SMB1 讀法 (每位元 15.6us, 低電位約 0.3us)。 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <time.h>
#include <termios.h>
#include <simavr/sim_avr.h>
#include <simavr/sim_hex.h>
#include <simavr/avr_ioport.h>
#include <simavr/avr_uart.h>
#include <simavr/avr_timer.h>
extern int posix_openpt(int), grantpt(int), unlockpt(int); extern char *ptsname(int);
static avr_t *A; static int pt; static avr_irq_t *D2, *D3, *K2, *UI_; static int d6 = 1, d7 = 1; static avr_cycle_count_t edge; static int side; static long worst[2];
static void pins(void) { int p = A->data[0x2B], d = A->data[0x2A], n6 = d & 0x40 ? !!(p & 0x40) : 1, n7 = d & 0x80 ? !!(p & 0x80) : 1;      /* 沒有輸出時, 主機的上拉讓它是高電位 */
    if (edge && ((n6 != d6 && side == 0) || (n7 != d7 && side == 1))) { long w = A->cycle - edge; if (w > worst[side]) worst[side] = w; } d6 = n6; d7 = n7; }
static void tx(struct avr_irq_t *i, uint32_t v, void *p) { char c = v; if (write(pt, &c, 1) < 0) {} }
/* simavr 沒做 EIFR 的「寫 1 清除」，也不會在中斷關閉時設旗標，這裡照晶片手冊補上 */
static void eifr(struct avr_t *a, avr_io_addr_t ad, uint8_t v, void *p) { a->data[ad] &= ~v; if (v & 1) for (int i = 0; i < a->interrupts.vector_count; i++) if (a->interrupts.vector[i]->vector == 1) avr_clear_interrupt(a, a->interrupts.vector[i]); }
static void d3up(struct avr_irq_t *i, uint32_t v, void *p) { if (v && !i->value) A->data[0x3C] |= 2; }
static double T0; static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
static double sp; static int bad; static avr_cycle_count_t nextrx, c0;
static void run(double us) { avr_cycle_count_t e = A->cycle + (avr_cycle_count_t)(us * 16 + .5);
    while (A->cycle < e) { avr_run(A); pins();
        if (A->cycle >= nextrx) { nextrx = A->cycle + 1389; unsigned char c; if (read(pt, &c, 1) == 1) { static long nr; if (bad && ++nr % bad == 0) c ^= 0x10; avr_raise_irq(UI_, c); }     /* 115200: 86.8us 一個 byte */
            if (sp > 0) { double w = T0 + (A->cycle - c0) / 16e6 / sp - now(); if (w > .002) usleep(w * 1e6); } } } }
int main(int c, char **v) {
    int fc = !strcmp(v[2], "fc"), n = atoi(v[3]), L = atoi(v[4]), lag = c > 7 ? atoi(v[7]) : 0, gl = c > 8 ? atoi(v[8]) : 0; double wait = c > 9 ? atof(v[9]) : 0; sp = atof(v[5]); FILE *f = fopen(v[6], "wb");
    if (getenv("BAD")) bad = atoi(getenv("BAD"));        /* 每 BAD 個 byte 弄壞一個 */
    A = avr_make_mcu_by_name("atmega328p"); avr_init(A); A->frequency = 16000000; uint32_t sz, st; uint8_t *h = read_ihex_file(v[1], &sz, &st); avr_loadcode(A, h, sz, st); A->pc = st; A->codeend = sz;
    uint32_t fl = 0; avr_ioctl(A, AVR_IOCTL_UART_GET_FLAGS('0'), &fl); fl &= ~(AVR_UART_FLAG_STDIO | AVR_UART_FLAG_POLL_SLEEP); avr_ioctl(A, AVR_IOCTL_UART_SET_FLAGS('0'), &fl);
    pt = posix_openpt(O_RDWR | O_NOCTTY); grantpt(pt); unlockpt(pt); struct termios t; int sl = open(ptsname(pt), O_RDWR | O_NOCTTY); tcgetattr(sl, &t); cfmakeraw(&t); tcsetattr(sl, TCSANOW, &t); fcntl(pt, F_SETFL, O_NONBLOCK); printf("%s\n", ptsname(pt)); fflush(stdout);
#define P(p, b) avr_io_getirq(A, AVR_IOCTL_IOPORT_GETIRQ(p), b)
    D2 = P('D', 2); D3 = P('D', 3); K2 = P('B', 0); avr_irq_t *IC = avr_io_getirq(A, AVR_IOCTL_TIMER_GETIRQ('1'), TIMER_IRQ_IN_ICP); avr_connect_irq(K2, IC);
    avr_register_io_write(A, 0x3C, eifr, 0); avr_irq_register_notify(D3, d3up, 0);
    UI_ = avr_io_getirq(A, AVR_IOCTL_UART_GETIRQ('0'), UART_IRQ_INPUT); avr_irq_register_notify(avr_io_getirq(A, AVR_IOCTL_UART_GETIRQ('0'), UART_IRQ_OUTPUT), tx, 0);
    { avr_ioport_external_t e; int o = getenv("DIP") ? 0 : 0x10; memset(&e, 0, sizeof e);         /* 指撥開關: 環境變數 DIP=1 → 按住第一鍵 */
      e.name = 'D'; e.mask = 0x30; e.value = 0x20 | o; avr_ioctl(A, AVR_IOCTL_IOPORT_SET_EXTERNAL('D'), &e); e.name = 'B'; e.mask = 0x1e; e.value = 0x1e; avr_ioctl(A, AVR_IOCTL_IOPORT_SET_EXTERNAL('B'), &e); e.name = 'C'; e.mask = 0x3f; e.value = 0x3f; avr_ioctl(A, AVR_IOCTL_IOPORT_SET_EXTERNAL('C'), &e); }
    avr_raise_irq(D2, 1); avr_raise_irq(D3, 1); avr_raise_irq(K2, 1); T0 = now(); c0 = A->cycle; run(1000); avr_raise_irq(D2, 0); run(wait * 1e6);      /* 韌體設定好觸發方式之前 Latch 維持高電位，避開 simavr 的低電位觸發 */
    for (int k = 0; k < n; k++) {
        avr_cycle_count_t s = A->cycle; if (lag && k % lag == lag - 1) goto end;
        for (int l = 0; l < L; l++) {
            unsigned a = 0, b = 0; int nb = fc ? 8 : 16; int o6 = d6, o7 = d7; avr_raise_irq(D2, 1); run(fc ? 3.35 : 12); avr_raise_irq(D2, 0); run(fc ? 5 : 6);
            if (!fc) for (int i = 0; i < 16; i++) { a = a << 1 | !d6; b = b << 1 | !d7; avr_raise_irq(D3, 0); avr_raise_irq(K2, 0); run(6); side = i & 1; edge = A->cycle; avr_raise_irq(D3, 1); avr_raise_irq(K2, 1); run(6); edge = 0; }
            else for (int p = 0; p < 2; p++) for (int i = 0; i < 8; i++) { avr_raise_irq(p ? K2 : D3, 0); run(.3); if (p) b = b << 1 | !d7; else a = a << 1 | !d6; avr_raise_irq(p ? K2 : D3, 1); side = p; edge = A->cycle; if (gl && !(k % 7) && i == 3) { run(.56); avr_raise_irq(p ? K2 : D3, 0); run(.3); avr_raise_irq(p ? K2 : D3, 1); } run(15); edge = 0; }
            if (fc) { a <<= 8; b <<= 8; } unsigned char q[4] = { a >> 8, a, b >> 8, b }; fwrite(q, 1, 4, f); run(fc ? 40 : 100);
        }
end:    { double u = (A->cycle - s) / 16.; if (u < 16639.3) run(16639.3 - u); }
    }
    fclose(f); fprintf(stderr, "上升緣到 Data 改變, 最慢: 1P %.2f us, 2P %.2f us\n", worst[0] / 16., worst[1] / 16.); return 0;
}
