hold("",350); hold("Right",40); hold("B Right",16); local k=0
for i=1,1500 do local y=rw(0xbb0); if (y>0x128 and y<0x8000) then hold("Up Right",1) else hold("Right",1) end; if i%60==0 then shot("m"..i); log(state()) end end
