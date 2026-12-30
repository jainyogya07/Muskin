from PIL import Image; import os, sys
S="/tmp/claude-0/s/544605272764/scratchpad/"; fs=["pl_r","pl_y","pl_b","pl_g","pl_w","con_b","con_p","con_y","mudcrack","chalk"]; W=Image.new("RGB",(5*420,2*420),(70,76,90))
for i,n in enumerate(fs):
    f=S+"tex/"+n+"_a.png"
    if not os.path.exists(f): print("no",n); continue
    im=Image.open(f).convert("RGBA").resize((414,414),Image.LANCZOS); W.paste(im,(i%5*420,i//5*420),im)
W.save(S+"work/lead/pic/pg0.jpg",quality=90); f=S+"tex/fair_a.png"
if os.path.exists(f): Image.open(f).convert("RGB").resize((1600,1600),Image.LANCZOS).save(S+"work/lead/pic/pg1.jpg",quality=88)
