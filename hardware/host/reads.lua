-- reads.lua : 在 BizHawk 播放按鍵檔，記下每一幀主機讀了幾次手把 (Latch 次數)。輸出 CSV: 幀,Latch次數,自動讀取,手動Latch,BizHawk的poll次數,lag
-- 第二欄 (轉檔用的次數) = BizHawk 的 poll 次數；核心沒有提供時，改用 自動 + 手動
-- 用法: 開 ROM 和電影檔後執行；輸出位置 = 環境變數 RX_OUT，沒設就是目前資料夾的 reads.csv。RIG_END = 幾幀 (預設整部電影)
-- SFC: $4200 第 0 位元開著 → 硬體每幀自動 Latch 一次，不管遊戲有沒有用到；另外 $4016 寫 1 再寫 0 也是一次 Latch。FC: 只有 $4016。
local anypoll = false; local out = assert(io.open(os.getenv("RX_OUT") or "reads.csv", "w")); local snes = emu.getsystemid() == "SNES"
local auto, strobe, man, poll = 0, 0, 0, 0
local function w4016(a, v) v = v % 2; if strobe == 1 and v == 0 then man = man + 1 end; strobe = v end
if snes then for b = 0, 0x3f do for _, h in ipairs({0, 0x80}) do local k = (b + h) * 65536
  event.on_bus_write(function(a, v) auto = v % 2 end, k + 0x4200); event.on_bus_write(w4016, k + 0x4016) end end
else event.on_bus_write(w4016, 0x4016) end
pcall(function() event.oninputpoll(function() poll = poll + 1 end) end); pcall(function() client.speedmode(6400) end)
-- 沒有電影檔時: RIG_IN = 每行「1P 2P」十六進位 (位元 0-7 = 右左下上 Start Select B A)
local inp; if os.getenv("RIG_IN") then inp = {}; for l in io.lines(os.getenv("RIG_IN")) do local a, b = l:match("(%x+) (%x+)"); inp[#inp + 1] = {tonumber(a, 16), tonumber(b, 16)} end end
local N = {"Right", "Left", "Down", "Up", "Start", "Select", "B", "A"}; local last = tonumber(os.getenv("RIG_END") or "") or (inp and #inp) or movie.length(); local skip = tonumber(os.getenv("RIG_SKIP") or "0")
for f = skip, last - 1 do
  if inp then local t = {}; for p = 1, 2 do local v = (inp[f + 1] or {0, 0})[p]; for i = 1, 8 do t["P" .. p .. " " .. N[i]] = math.floor(v / 2 ^ (i - 1)) % 2 == 1 end end; joypad.set(t) end
  man, poll = 0, 0; emu.frameadvance(); local lag = 0; pcall(function() lag = emu.islagged() and 1 or 0 end); local a = snes and auto or 0
  anypoll = anypoll or poll > 0; out:write(string.format("%d,%d,%d,%d,%d,%d\n", f, anypoll and poll or a + man, a, man, poll, lag))
end
out:close(); client.exit()
