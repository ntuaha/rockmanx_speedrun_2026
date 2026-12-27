-- 重播並記錄：CPU 執行到 RAM 的位址、每幀狀態；RX_FROM 之後才記；RX_SHOT=幀,幀 截圖
local f=io.open(os.getenv("RX_OUT"),"w"); local function w(s) f:write(s.."\n"); f:flush() end
local from=tonumber(os.getenv("RX_FROM") or "0"); local D=os.getenv("RX_DIR"); local rd=function(a) return memory.read_u8(a,"WRAM") end
pcall(function() client.speedmode(6400) end); local sh={}; for x in (os.getenv("RX_SHOT") or ""):gmatch("%d+") do sh[tonumber(x)]=true end
local n,hits=0,0; for x in (os.getenv("RX_EXEC") or ""):gmatch("%x+") do local a=tonumber(x,16); event.on_bus_exec(function() if n>=from and hits<400 then hits=hits+1; w(string.format("exec %06X frame %d S %X A %X X %X pad %02X%02X %02X%02X",a,n+1,emu.getregister("S"),emu.getregister("A"),emu.getregister("X"),rd(0xa8),rd(0xa7),rd(0xae),rd(0xad))) end end,a) end
local last=""; local N=movie.length()+tonumber(os.getenv("RX_EXTRA") or "0")
for i=1,N do n=i-1; emu.frameadvance()
 if i>=from then local s=string.format("%02X%02X%02X st %02X hp %02X",rd(0xd1),rd(0xd2),rd(0xd3),rd(0x1f7a),rd(0xbcf)); if s~=last then w(i.." "..s..string.format(" x %04X y %04X PC %X",rd(0xbad)+256*rd(0xbae),rd(0xbb0)+256*rd(0xbb1),emu.getregister("PC"))); last=s end end
 if sh[i] then client.screenshot(D.."/shot"..i..".png") end end
w("end PC "..string.format("%X",emu.getregister("PC"))); f:close(); client.exit()
