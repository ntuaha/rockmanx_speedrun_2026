-- 重播；進入可操作狀態 (020404) 後第 RX_WAIT 幀存整份 WRAM，並印幀數
local f=io.open(os.getenv("RX_OUT"),"w"); local D=os.getenv("RX_BIN"); local ch,up=string.char,table.unpack or unpack; pcall(function() client.speedmode(6400) end)
local function rb(n) local o={}; for k=0,n-1,4096 do local t=memory.read_bytes_as_array(k,4096,"WRAM"); if t[0] then local z={}; for j=0,4095 do z[j+1]=t[j] end; t=z end; o[#o+1]=ch(up(t,1,4096)) end; return table.concat(o) end
local rd=function(a) return memory.read_u8(a,"WRAM") end; local from,wt=tonumber(os.getenv("RX_FROM")),tonumber(os.getenv("RX_WAIT") or "30"); local at=nil
for i=1,movie.length()+2000 do emu.frameadvance(); if i>from and not at and rd(0xd1)==2 and rd(0xd2)==4 and rd(0xd3)==4 then at=i+wt end
 if at==i then local h=io.open(D,"wb"); h:write(rb(0x20000)); h:close(); f:write(string.format("%d stage %02X PC %X S %X\n",i,rd(0x1f7a),emu.getregister("PC"),emu.getregister("S"))); break end end
f:close(); client.exit()
