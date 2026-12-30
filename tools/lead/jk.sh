S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead
(SPP=16 $L/gl.sh jk "[ch, cloth.garment('jacket_chair','jacket_wet',.005,2.2)]" -.9,-1.3,1.25 0,.1,.5 34 700x600 "import bedroom as BB, cloth
SB=BB.scans(); ch=SB.geo('chair')" 2>&1 | grep -i error) & (SPP=16 $L/gl.sh jk2 "[ch, cloth.garment('jacket_chair','jacket_wet',.005,2.2)]" 1.0,1.3,1.15 0,.1,.5 34 700x600 "import bedroom as BB, cloth
SB=BB.scans(); ch=SB.geo('chair')" 2>&1 | grep -i error) & wait; python -c "
from PIL import Image
L='$L/pic/'; o=Image.new('RGB',(1400,600)); [o.paste(Image.open(L+n+'.png').convert('RGB'),(700*i,0)) for i,n in enumerate(('jk','jk2'))]; o.save(L+'jk.jpg',quality=88)"
