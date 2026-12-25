import sys,os,time; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests"); sys.path.insert(0,"/scratch")
import test_captains as T
w,v=T._hope_off_the_lizard()
for words in ("bound for Dartmouth","bound for 50 40 N 4 00 W","bound for Torbay","bound for Roscoff","bound for St Malo"):
    t=time.time(); r=v.brain.refuses(words); print(words,"|",r,"| %.2f s"%(time.time()-t))
w,v,off=T._in_the_iroise()
for words in ("bound for Roscoff","bound for 48 20 N 3 30 W","bound for 50 40 N 4 00 W"):
    t=time.time(); r=v.brain.refuses(words); print("Iroise",words,"|",r,"| %.2f s"%(time.time()-t))
