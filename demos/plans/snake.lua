local W=32; local function occ(c) return rd(0x800+c) end
local D={{1,1,"Right"},{2,-1,"Left"},{4,32,"Down"},{8,-32,"Up"}}
local function free(c) local o=occ(c); return o==0 or o==4 end
local function bfs(s,g) local q,from,h={s},{[s]=0},1; while h<=#q do local c=q[h]; h=h+1; if c==g then while from[c]~=s do c=from[c] end return c end; for _,d in ipairs(D) do local n=c+d[2]; if not from[n] and free(n) then from[n]=c; q[#q+1]=n end end end end
local function area(s) local q,seen,h={s},{[s]=true},1; while h<=#q do local c=q[h]; h=h+1; for _,d in ipairs(D) do local n=c+d[2]; if not seen[n] and free(n) then seen[n]=true; q[#q+1]=n end end end return #q end
hold("",20); shot("s0"); log("頭",rw(0x14),"果",rw(0x1a),"方向",rd(0x10)); local sc=-1; local n=0
while rd(0x22)==0 and n<9000 do local h,f=rw(0x14),rw(0x1a); local nx; if h~=f then nx=bfs(h,f) end; local cur=rd(0x10)
 if not nx then local best=-1; for _,d in ipairs(D) do if free(h+d[2]) then local a=area(h+d[2]); if a>best then best=a; nx=h+d[2] end end end end
 local k=""; for _,d in ipairs(D) do if nx and nx-h==d[2] and d[1]~=cur then k=d[3] end end
 hold(k,1); n=n+1; if rd(0x1c)~=sc then sc=rd(0x1c); log("分數",string.format("%02X",sc)); if sc==5 or sc==0x10 then shot("s"..sc) end end end
hold("",240); shot("s99"); log("結束 狀態",rd(0x22),"分數",string.format("%02X",rd(0x1c)),"共",n)
