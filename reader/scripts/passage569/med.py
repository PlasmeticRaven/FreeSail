from batch import *
import batch
import w as W
AE=lambda *p: dict(chart='atlantic-east',ports=list(p))
W.PORTS.update({'palermo':(AE('palermo'),(38.26,13.46),(38.32,13.40),'britain'),
 'favignana':(AE('favignana','marsala'),(37.89,12.34),(37.84,12.34),'britain'),
 'st-malo':(dict(region='channel-west',ports=['st-malo']),(48.80,-2.30),(48.86,-2.34),'france'),
 'dartmouth':(dict(region='channel-west',ports=['dartmouth','plymouth']),(50.24,-3.42),(50.18,-3.36),'britain'),
 'toulon':(AE('toulon','hyeres','marseille'),(42.96,6.02),(42.90,6.10),'france'),
 'messina':(AE('messina','naples'),(38.33,15.72),(38.38,15.70),'britain'),
 'cagliari':(AE('cagliari'),(39.04,9.14),(39.0,9.22),'britain')})
J=[(p,f,h) for p in sys.argv[3].split(',') for h in(5,13) for f in(180,225,270,315,45,90)]
n,m=int(sys.argv[1]),int(sys.argv[2])
for i,j in enumerate(J):
    if i%m==n:
        try: one(*j)
        except Exception as e: print('ERR',j,type(e).__name__,str(e)[:300]); sys.stdout.flush()
