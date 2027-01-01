"""Does a captain's helm order take her back from the pilot? overrule.py K in|out 'ORDER' MINUTES"""
import sys; K,way,order,m=sys.argv[1:5]; exec(open(K+'/round.py').read().split("if __name__=='__main__':")[0].replace("at='1805-06-15T00:00'","at='1805-06-14T09:12'").replace("at='1805-06-15T02:00'","at='1805-06-14T09:15'"))
w=world('falmouth',225,315 if way=='out' else 225,'',start='1805-06-14T08:00')
if way=='in': come_in(w,'falmouth',.05); w.run(int(float(m)*60)); show(w)
else:
    come_in(w,'falmouth'); say(w,'come to an anchor'); until(w,lambda w:w.at_anchor,.5); w.run(1200); 
    say(w,'get under way'); until(w,lambda w:not w.at_anchor and w.ship.dyn.u*1.944>2,1.2,every=0); say(w,'let the pilot take her out'); w.run(int(float(m)*60)); show(w)
print('#####'); where(w); say(w,order); print('   he has the conn:',w.dealings.conn); until(w,lambda w:not w.dealings.conn,.25,every=0); print('   he has the conn:',w.dealings.conn); where(w)
