import sys; ARG=sys.argv[1:]; sys.path.insert(0,'/home/user/Muskin/tools/art'); import museum as M, numpy as np, time
from PIL import Image
sys.path.insert(0,'/tmp/claude-0/s/544605272764/scratchpad/work/lead'); from pk import S
V=np.array
T={"8DFA665E43022":((939,-3),(0,1234),(470,616)),"151623_01":((1598,-6),(9,2490),(803,1242)),"0949B79063022":((1499,-6),(9,1750),(754,875)),"5A9DED8458542":((942,0),(9,1375),None),"1979-91-605-a":((448,3),(0,588),(222,295)),"161522_01":((709,0),(0,1251),(354,625)),"160715_01":((1569,3),(-3,1644),(783,823)),"849368525C0C2":((903,12),(-12,940),(442,474)),"F5F447E9D07C2":((1500,-9),(23,1569),(760,783)),"161281_02":((858,3),(-3,1128),(427,564)),"C6276123DD312":((1329,15),(-12,1395),(659,705)),"0FDC110820622":((2695,-58),(38,1826),(1366,884)),"1980-73-26":((1698,-8),(0,2464),(849,1228)),"1972-47-1":((1251,20),(-20,2094),None)}
def f(k):
    t=time.time(); a=M.load(k,S[k]); L=T[k]; r=M.refine(a,[v for v in (L if L[2] else L[:2])]); A,B=r[0],r[1]; h=r[2] if L[2] else None; c,n=M.cell(a,A,B,h,(700,int(700*np.hypot(*B)/np.hypot(*A)))); im=np.tile(c,(2,2,1)); Image.fromarray((im*255).astype(np.uint8)).save(f'/tmp/claude-0/s/544605272764/scratchpad/work/lead/pic/tl_{k}.png'); return k,[np.round(q,1).tolist() for q in r],n,round(time.time()-t,1)
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    W=ARG or list(T)
    with ProcessPoolExecutor(4) as p:
        for r in p.map(f,W): print(*r,flush=True)
    C=5; w=470; R=(len(W)+C-1)//C; s=Image.new('RGB',(C*w,R*620))
    for i,k in enumerate(W): im=Image.open(f'/tmp/claude-0/s/544605272764/scratchpad/work/lead/pic/tl_{k}.png'); im.thumbnail((w-6,612)); s.paste(im,((i%C)*w,(i//C)*620))
    s.save('/tmp/claude-0/s/544605272764/scratchpad/work/lead/pic/w10.jpg',quality=90)
