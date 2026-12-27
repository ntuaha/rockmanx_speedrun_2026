# 用電腦當手把，再把畫面送回電腦

電腦 → Uno（假裝成 1P、2P 手把）→ 紅白機／超任 → AV 轉 HDMI → 擷取卡 → 電腦

**狀態（2026-12-27）：程式都寫好了，在模擬環境通過測試；還沒有接過真的主機。**

- 要買什麼：[SHOPPING.md](SHOPPING.md)
- 怎麼接：[WIRING.md](WIRING.md)

## 怎麼運作
1. 電腦先送一批按鍵給 Uno 存著，最多 255 筆，約 4 秒。
2. 主機每次讀手把，會先發一個 Latch 訊號。Uno 收到就換下一筆。**節奏由主機決定**，電腦慢一點沒關係。
3. Uno 快用完時，電腦補貨。真的用完就送「全部放開」並亮燈。
4. 畫面錄回電腦，和模擬器的錄影比，找出從哪一幀開始不同。

畫面回到電腦會慢好幾幀，所以只用來事後檢查，不拿來決定下一個按鍵。

## 分階段做
| 階段 | 做什麼 | 完成標準 |
|---|---|---|
| 0 不用買 | 把韌體燒進 Uno，執行 `rig.py listen`。用跳線把 D2 碰一下 5V | 畫面上的 Latch 數有增加 |
| 1 量測 | 主機拔電，用電表找出每條線。先只接 GND、Latch、Clock，執行 `listen` | 超任每秒約 60 次、每次 16 個 Clock；紅白機每次 8 個 |
| 2 超任 1P | 加接 Data。用鍵盤 `rig.py live` 或指撥開關 | 每顆鍵都對，連按 5 分鐘沒有誤動作 |
| 3 雙手把 | 加接 2P，播放 10 秒短片段 | 連續成功 10 次 |
| 4 影像回傳 | AV → HDMI → 擷取卡，用 `capture.sh` 錄 | 1280×720、60 fps，有聲音 |
| 5 自動比對 | `compare.py 模擬器.mkv 擷取.mkv` | 一般通關 TAS 整段找不到不同 |
| 6 ACE | 瑪利歐一代 → 三代 → 洛克人 X | 播出結局 |

洛克人 X 放最後：它在模擬器裡差 2 個時鐘就失敗，現有的按鍵檔在真機上很可能要重調。

## 指令
```sh
# 燒錄。Arduino IDE 開 firmware/pad/pad.ino，或:
avrdude -c arduino -p atmega328p -P /dev/ttyUSB0 -b 115200 -D -U flash:w:firmware/pad.hex:i

python3 host/rig.py listen /dev/ttyUSB0
python3 host/rig.py live /dev/ttyUSB0 sfc
python3 host/rig.py convert 檔案.bk2 run.pads --reads reads.csv
python3 host/rig.py play /dev/ttyUSB0 run.pads --log play.csv     # 看到「已預填」再開主機
bash host/capture.sh out.mkv 300
```
打不開序列埠時，要把自己加進 `dialout` 群組。

## 沒有讀手把的幀
遊戲忙的時候，有些幀不讀手把；也有遊戲一幀讀好幾次。所以按鍵要照「第幾次讀取」排。在 BizHawk 播放電影檔時執行 `host/reads.lua`，會輸出每幀讀了幾次，再交給 `convert --reads`。

實測（BizHawk）：
| 按鍵檔 | 幀 | 沒有讀 |
|---|---|---|
| 洛克人 X v1 | 15,568 | 2 幀，都在開機時 |
| 瑪利歐 2-1 | 5,600 | 8 幀，其中一幀在第 5,213 幀，遊戲途中 |

**不能直接刪掉模擬器標的「延遲幀」。** 洛克人 X 溢位後有 9 幀被標成延遲幀（第 15,341–15,349 幀），但硬體仍在自動讀手把。刪掉就會整段錯位。

瑪利歐三代一幀讀四次以上，用 `--window 8`：8 毫秒內重複讀，都給同一筆。

真機開機時的讀取次數可能和模擬器不同。用 `--skip N` 略過開頭 N 次，邊試邊調。

## 測試結果
「假主機」是在 AVR 模擬器（simavr）裡執行真正的韌體檔，照主機時序送 Latch 和 Clock。重跑：`python3 test/run_tests.py`。

| 測試 | 結果 |
|---|---|
| 超任、紅白機雙手把，各 900 筆亂數按鍵 | 通過，0 錯 |
| 一幀讀四次（瑪利歐三代）、一幀讀三次各換一筆 | 通過，0 錯 |
| 每 10 幀有一幀不讀、多餘的 Clock、每 500 byte 壞一個 | 通過，0 錯 |
| 電腦停住 6 秒 | 通過：中間送「全部放開」，之後接著送，沒有跳掉 |
| 鍵盤控制、只聽模式 | 通過 |
| 洛克人 X v1 整份 15,566 筆、瑪利歐 2-1 整份 5,592 筆，真實速度 | 通過，0 錯 |
| 影片比對：合成的擷取影片，相同／第 700 幀起不同／第 1,500 幀起不同 | 通過：沒找到／找到 700／找到 1,502 |

**沒有測到的：** 真的 Uno、USB 晶片、主機、線材雜訊、擷取卡，以及用 Arduino IDE 編譯（只用 avr-gcc 5.4 編過）。

## 檔案
| 檔案 | 用途 |
|---|---|
| `firmware/pad/pad.c`、`firmware/pad.hex` | Uno 韌體與編譯結果 |
| `host/rig.py` | 轉檔、播放、只聽、鍵盤控制 |
| `host/reads.lua` | 從 BizHawk 匯出每幀讀取次數 |
| `host/capture.sh`、`host/compare.py` | 錄影、比對 |
| `test/` | 假主機與測試 |
| `wiring.py` | 產生接線圖 |
