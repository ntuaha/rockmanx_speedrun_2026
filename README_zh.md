# ROCKMAN X（超任）：3 分 29 秒進結局

[English](README.md) · [網站和影片](https://ntuaha.github.io/rockmanx_speedrun_2026/zh/)

只用兩支手把，把一段程式寫進日版《ROCKMAN X》，直接叫出結局。從開機到最後一次按鍵是 **12,567 幀（3:29.11）**。沒有改遊戲，也沒有改記憶體。

**狀態：只在 BizHawk 的 BSNESv115+ 核心成功。** Snes9x 核心在選關就對不上。真的主機還沒試過。沒有投稿，也還沒有別人驗證。

## 重播
1. 準備自己的日版卡帶檔（本專案不提供），SHA1 要是 `86C18BA1FC762B6D0BCDEE7314A29B5C97CAC082`。
2. 用 BizHawk 2.11 開啟，核心選 BSNESv115+，左右同按設為允許。
3. 播放 `runs/v2_first_lamp.bk2`。

## 原理
1. **溢位。** 火花山貘關的第一盞燈（物件型別 `37`，x=`$05F6`）。三個條件要同時成立：
   - 走過燈再折返，讓它從畫面左邊重新出現。這時它不會先算自己的長度。
   - 它住進的格子，`+$36` 還留著軌道電流（型別 `45`）的 `A604`。
   - 出現後幾幀內被子彈打中，執行關燈程式 `$87:A8DA`。

   關燈程式拿 `A604` 當長度，把 `FF` 從 `$0000` 寫到 `$0DE1`，連堆疊也蓋掉。
2. **CPU 走進手把資料。** 返回位址變成 `FFFF`，CPU 從 `$0000` 滑到 `$A8`，那裡是 1P 的按鍵。
3. **救回手把。** 遊戲當掉，但畫面中斷每幀還會來，每次多用 17 byte 堆疊。約十幀後，剛好把卡住中斷的數字清成 0，手把恢復更新。
4. **寫程式。** 用按鍵拼出 9 byte 的載入器，之後每幀寫 1 byte，共 98 byte。
5. **進結局。** 清好記憶體，把工作表指到結局 `$80:9C78`，把控制權還給遊戲。

更完整的講解：[遊戲的一幀與一生](https://ntuaha.github.io/rockmanx_speedrun_2026/zh/loop/)。

## 除了破關
同一個漏洞可以執行任何程式。`runs/` 裡另有三個按鍵檔，都從開機開始，在 BizHawk 重播過：

| 按鍵檔 | 做什麼 | 程式 |
|---|---|---|
| `demo_gear.bk2` | 全裝備、波動拳，回選關畫面繼續玩 | `demos/gear.py`，150 byte |
| `demo_mod.bk2` | 遊戲照常進行，但 X 會飛、不扣血、一直變色 | `demos/mod.py`，477 byte |
| `demo_snake.bk2` | 在主機上跑自己寫的貪食蛇 | `demos/snake.py`，1,284 byte |

先由 9 byte 的載入器送進 `demos/loader2.py`（127 byte），之後每幀從兩支手把收 3 byte。

## 內容
| 資料夾 | 內容 |
|---|---|
| `runs/` | 按鍵檔 |
| `emu/` | 自己寫的超任核心 `snes.h`（只求快、只支援這個遊戲用到的部分）、找路線的 `beam4.c`、量測工具 |
| `demos/` | 三個示範的程式、第二段載入器、操作腳本 |
| `scripts/` | 算出後續按鍵、BizHawk 驗證、影片和網站產生器 |
| `hardware/` | Arduino Uno 當兩支手把：韌體、電腦端程式、接線、採購表。**只在模擬環境測過** |

`emu/` 和多數腳本需要自己的卡帶檔和 BizHawk，還需要一份從 BizHawk 匯出的關卡起始記憶體（`scripts/dumpat.lua`）。因為裡面有遊戲資料，所以沒有放進來。這些工具主要供閱讀，沒有在別的電腦試過。`scripts/build_site.py` 需要 Python 3.12 以上。

## 出處
- 前 9,600 幀的按鍵：[TASVideos #9806](https://tasvideos.org/9806S)，EZGames69 和 warmCabin。
- Akiteru 在 2025 年 4 月[公開了洛克人 X 的另一個溢位](https://tasvideos.org/Forum/Topics/558?CurrentPage=17)（`$1928` 的清單）。那是不同的漏洞，但讓我們知道這個遊戲的清單會越界。
- 比較用的紀錄：[nrg_zam #5128](https://tasvideos.org/5128S)、[FractalFusion #3620](https://tasvideos.org/3620S)。
- 這盞燈的溢位，我們沒查到有人公開過。沒查到，不代表沒有。
- 模擬器：[BizHawk](https://github.com/TASEmulators/BizHawk)。

本專案有 AI 協助：由 ntuaha 主導，Claude Code 協助撰寫工具、分析、影片和網頁。非官方專案，與 CAPCOM、任天堂無關。ROCKMAN X 是 CAPCOM 的商標。
