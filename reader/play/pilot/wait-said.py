import sys; K,p,i,o,h,t=sys.argv[1:7]; exec(open(K+'/round.py').read().split("if __name__=='__main__':")[0].replace("at='1805-06-15T00:00'",f"at='1805-06-14T{t}'").replace("at='1805-06-15T02:00'",f"at='1805-06-14T{t[:-1]}5'"))
w=world(p,float(i),float(o),'',start=f'1805-06-14T{h}:00'); come_in(w,p); say(w,'come to an anchor'); until(w,lambda w:w.at_anchor,.5); w.run(1200); show(w); print('#####'); say(w,'let the pilot take her out'); until(w,lambda w:False,2)
for x in ('ask the pilot when we weigh','the pilot','the port'): read(w,x)
