import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
p,x0,y0,x1,y1,sc,out=sys.argv[1:8]
im=Image.open(p).convert("RGB"); print(im.size)
x0,y0,x1,y1=[int(float(v)*(1)) for v in (x0,y0,x1,y1)]
c=im.crop((x0,y0,x1,y1)); c.resize((int(c.width*float(sc)),int(c.height*float(sc))),Image.LANCZOS).save(out)
