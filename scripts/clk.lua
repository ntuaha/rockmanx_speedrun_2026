local out=io.open(os.getenv("RX_OUT"),"w"); pcall(function() client.speedmode(6400) end); local from=tonumber(os.getenv("RX_FROM")); local on=false
local function hk(a,n) event.on_bus_exec(function() if on then out:write(string.format("%d %s %.0f V%d H%d S%X\n",emu.framecount(),n,emu.totalexecutedcycles(),emu.getregister("V"),emu.getregister("H"),emu.getregister("S"))) end end,a) end
hk(0x808168,"nmi"); hk(0x8168,"nmi"); hk(0x8084a1,"irq"); hk(0x84a1,"irq"); hk(0x8081e2,"rti"); hk(0x808207,"dma1"); hk(0x80819b,"joy0"); hk(0x8081a1,"joy1"); hk(0x80852c,"irti")
while emu.framecount()<from do emu.frameadvance() end; on=true
for i=1,50 do emu.frameadvance() end; out:close(); client.exit()
