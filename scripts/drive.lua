-- 先播完錄影，再執行 RX_PLAN (lua)：plan 裡用 hold("Right B",幀數)、rd(位址)、shot(名稱)、log(...)；自己送的按鍵存到 RX_KEYS
local out=io.open(os.getenv("RX_OUT"),"w"); function log(...) local t={...}; for i=1,#t do t[i]=tostring(t[i]) end; out:write(emu.framecount().." "..table.concat(t," ").."\n"); out:flush() end
pcall(function() client.speedmode(6400) end); local D=os.getenv("RX_DIR")
rd=function(a) return memory.read_u8(a,"WRAM") end; rw=function(a) return rd(a)+256*rd(a+1) end
while emu.framecount()<movie.length()-2 do emu.frameadvance() end
log("錄影播完 PC",string.format("%X",emu.getregister("PC"))); movie.stop()
local keys={}; local O={Up=0x800,Down=0x400,Left=0x200,Right=0x100,Select=0x2000,Start=0x1000,Y=0x4000,B=0x8000,X=0x40,A=0x80,L=0x20,R=0x10}
local function word(s) local v,t=0,{}; for k in (s or ""):gmatch("%a+") do v=v+O[k]; t[k]=true end return v,t end
function hold(a,n,b) local v,t=word(a); local v2,t2=word(b); local j={}; for k in pairs(t) do j["P1 "..k]=true end; for k in pairs(t2) do j["P2 "..k]=true end
 for i=1,n or 1 do joypad.set(j); emu.frameadvance(); keys[#keys+1]=string.format("%04X %04X",v,v2) end end
function shot(n) client.screenshot(D.."/"..n..".png") end
function state() return string.format("D %02X%02X%02X%02X st %02X hp %02X x %04X y %04X PC %X job5 %02X",rd(0xd1),rd(0xd2),rd(0xd3),rd(0xd4),rd(0x1f7a),rd(0xbcf),rw(0xbad),rw(0xbb0),emu.getregister("PC"),rd(0x80)) end
local ok,e=pcall(dofile,os.getenv("RX_PLAN")); if not ok then log("錯誤",e) end
local f=io.open(os.getenv("RX_KEYS"),"w"); f:write(table.concat(keys,"\n").."\n"); f:close(); log("完",state()); out:close(); client.exit()
