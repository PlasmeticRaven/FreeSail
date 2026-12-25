import math,numpy as np
LAT0,LON0=37.585,-0.985; KY=110_990.0; KX=111_320*math.cos(math.radians(LAT0))
C={"castillo de Galeras":(1665,3045,37.58985278,-0.99445833),"castillo de los Moros":(1070,1050,37.601125,-0.97361944),"castillo de la Concepción":(930,1740,37.60025833,-0.98204167),"Hospital Real":(1037,1510,37.59958611,-0.97897222),"catedral antigua":(970,1850,37.5992,-0.9846),"Santa María de Gracia":(740,1985,37.60086667,-0.98584167),"San Diego":(633,1370,37.603803,-0.980019),"Santa Florentina":(2691,1982,37.58325,-0.9781),"Santa Ana":(2816,2032,37.582059,-0.978265),"Trincabotijas baja":(3300,1950,37.57787,-0.97527),"Navidad":(2260,2505,37.585578,-0.985684),"Podadera":(2545,2915,37.581783,-0.989327),"Escombreras isle":(5385,2068,37.55944444,-0.96861111)}
def en(la,lo): return (lo-LON0)*KX,(la-LAT0)*KY
def fit(names):
    A=[];b=[]
    for n in names:
        x,y,la,lo=C[n]; e,nn=en(la,lo); y=-y
        A+= [[x,-y,1,0],[y,x,0,1]]; b+=[e,nn]
    p,*_=np.linalg.lstsq(np.array(A,float),np.array(b,float),rcond=None); return p
def to(p,x,y):
    y=-y; e=p[0]*x-p[1]*y+p[2]; n=p[1]*x+p[0]*y+p[3]; return LAT0+n/KY,LON0+e/KX,e,n
if __name__=="__main__":
    use=list(C)
    for rnd in range(4):
        p=fit(use); print("scale %.4f m/px, turned %.2f deg, %d points"%(math.hypot(p[0],p[1]),math.degrees(math.atan2(p[1],p[0])),len(use)))
        r={}
        for n in C:
            _,_,e,nn=to(p,*C[n][:2]); ee,nnn=en(*C[n][2:]); r[n]=(math.hypot(e-ee,nn-nnn),e-ee,nn-nnn)
        for n in sorted(r,key=lambda n:-r[n][0]): print("   %-28s %5.0f m (E %+.0f N %+.0f)%s"%(n,*r[n],"" if n in use else "  not used"))
        w=max(use,key=lambda n:r[n][0])
        if r[w][0]<60: break
        use.remove(w)
    for n,x,y in (("Navidad's point",2297,2490),("Laxa del Puerto B",1984,2210),("Laxa de Santa Ana D",2760,2137),("Losas E",3550,2050),("Santa Ana's point",2815,2062),("Santa Florentina's shore",2640,2000),("Podadera's point",2585,2915),("Espalmador grande middle",1960,2560)):
        a=to(p,x,y); print("%-26s %.5f N %.5f W"%(n,a[0],-a[1]))
