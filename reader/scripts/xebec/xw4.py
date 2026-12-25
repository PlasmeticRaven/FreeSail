import os; exec(open(os.environ['S']+'/xw.py').read().split("if __name__")[0])
SETS={'fm':['foresail','mizen'],'fMm':['foresail','mainsail','mizen'],'small':['small foresail','small mizen']}
key,wind=sys.argv[1],float(sys.argv[2])
def branch(w,name,f):
    sys.stdout.flush(); pid=os.fork()
    if pid==0:
        print('  ==',name); f(w); sys.stdout.flush(); os._exit(0)
    os.waitpid(pid,0)
w=world([],off=70,wind=wind); print('####',key,wind)
for x in SETS[key]: o(w,'set the '+x)
run(w,300,False); o(w,'by the wind'); 
# find a moment she is by the wind with under two knots
for i in range(60):
    w.run(20); v=units.ms_to_knots(w.ship.dyn.u)
    if off(w)<75 and 0<v<2.0: break
w.ship.dyn.u=units.knots_to_ms(float(sys.argv[3])); w.ship.dyn.v=0.0; print('  before',st(w)); o(w,'take in the foresail'); w.run(3); print('  3 s in',st(w)); e=o(w,'tack ship')
def wear(w):
    o(w,'wear ship'); run(w,60); 
    for _ in range(5): run(w,300)
def scud(w):
    o(w,'take in the mizen'); run(w,120,False); o(w,'scud'); 
    for _ in range(3): run(w,300,False)
def wait(w): run(w,300); o(w,'wear ship'); run(w,600); run(w,600)
branch(w,'as the words say: wear ship',wear); branch(w,'take in the mizen, scud',scud); branch(w,'wait for the foresail to come in, then wear',wait)
