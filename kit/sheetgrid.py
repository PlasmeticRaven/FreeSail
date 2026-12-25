import sys; from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=40_000_000
d,a,b,cols,w,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
ims=[]
for n in range(a,b):
    try: im=Image.open(f"{d}/p{n}.jpg").convert("L"); im.thumbnail((w,w)); ims.append((n,im))
    except Exception as e: print(n,e)
h=max(i.height for _,i in ims); rows=(len(ims)+cols-1)//cols; S=Image.new("L",(cols*w,rows*h),255); D=ImageDraw.Draw(S)
for k,(n,i) in enumerate(ims): S.paste(i,((k%cols)*w,(k//cols)*h)); D.text(((k%cols)*w+4,(k//cols)*h+4),str(n),fill=0)
S.save(out); print(S.size)
