import sys
from PIL import Image
# peek.py file out [maxh]  -> side-by-side columns of a tall screenshot
f,out=sys.argv[1],sys.argv[2]; colh=int(sys.argv[3]) if len(sys.argv)>3 else 3000
im=Image.open(f); W,H=im.size; sc=0.5 if W>1000 else 0.5
cols=[im.crop((0,y,W,min(H,y+colh))) for y in range(0,H,colh)]
cw=int(W*sc); c=Image.new('RGB',(cw*len(cols)+10*len(cols),int(colh*sc)),'white')
for i,cc in enumerate(cols): c.paste(cc.resize((cw,int(cc.size[1]*sc))),(i*(cw+10),0))
c.save(out); print(c.size)
