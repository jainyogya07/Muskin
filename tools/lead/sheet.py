import sys; from PIL import Image
o,c,*f=sys.argv[1:]; c=int(c); I=[Image.open(x).convert('RGB') for x in f]; w,h=I[0].size; k=min(1,1920/(w*c)); w2,h2=int(w*k),int(h*k); r=-(-len(I)//c); S=Image.new('RGB',(w2*c,h2*r)); [S.paste(i.resize((w2,h2)),(j%c*w2,j//c*h2)) for j,i in enumerate(I)]; S.save(o,quality=88)
