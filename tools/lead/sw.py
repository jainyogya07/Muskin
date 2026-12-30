"""sw.py OUT COLS names…: lit swatch of finished textures (grazing light with the normal map, spec from roughness/metal)"""
import sys, numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/s/544605272764/scratchpad/tex/'; out,C=sys.argv[1],int(sys.argv[2]); W=640; N=sys.argv[3:]; R=(len(N)+C-1)//C; S=Image.new('RGB',(C*W,R*W))
for q,n in enumerate(N):
    f=lambda k: np.asarray(Image.open(f'{T}{n}_{k}.png').convert('RGB').resize((1024,1024),Image.LANCZOS),np.float32)[:W-4,:W-4]/255
    a,nn,r=f('a')**2.2,f('n')*2-1,f('r'); y,x=np.mgrid[0:W-4,0:W-4]/(W-4.); P=np.stack([x,1-y,0*x],-1); L=np.array([.25,1.05,.42])-P; d=np.linalg.norm(L,axis=-1,keepdims=True); L/=d; V=np.array([.6,.4,1.4])-P; V/=np.linalg.norm(V,axis=-1,keepdims=True); H=L+V; H/=np.linalg.norm(H,axis=-1,keepdims=True); nn/=np.linalg.norm(nn,axis=-1,keepdims=True)
    nl=np.clip((nn*L).sum(-1),0,1); nh=np.clip((nn*H).sum(-1),0,1); al=np.clip(r[...,1],.05,1)**2; D=al**2/(np.pi*(nh**2*(al**2-1)+1)**2); m=r[...,2:3]; f0=.04*(1-m)+a*m; c=(a*(1-m)*nl[...,None]*1.15+f0*(D*nl*.9)[...,None])/(d**2)*np.array([1,.86,.66])*1.1+a*.10*r[...,:1]
    c=c/(1+c*.35); im=Image.fromarray((np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8)); S.paste(im,((q%C)*W,(q//C)*W)); ImageDraw.Draw(S).text(((q%C)*W+6,(q//C)*W+6),n,fill=(255,255,0))
S.save(out,quality=92)
