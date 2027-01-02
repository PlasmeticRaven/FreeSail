import sys,os; sys.argv=[sys.argv[0],'x']+sys.argv[1:]; exec(open(os.environ['S']+'/b2s/popes.py').read().split("if M=='seeds'")[0])
import shutil; f=F/'pair-tr.json'; who=lambda w,n:[(p.name,p.role) for p in w.vessels.find(n).crew.people.people]
SH=[('corvette','Britain','Ariel','49 30.3 N 5 29.6 W'),('frigate','France','Flore','49 30.9 N 5 28.6 W')]
if sys.argv[2]=='mk':
    w=mk(7)
    for d,n,nm,at in SH: w.world_order(f'ship: a {d} "{nm}" of {n} at {at}, bound for Falmouth, intent: bound for Falmouth','t')
    w.run(61); P.save_to_file(w,f); [print(nm,who(w,nm)[:9]) for *_,nm,_ in SH]
else:
    for how in('checkpoint','replay','until'):
        g=F/f'pair-{how}.json'; shutil.copy(f,g); shutil.copy(P.checkpoint_path(f),P.checkpoint_path(g)) if how=='checkpoint' else P.checkpoint_path(g).unlink(missing_ok=True)
        w,r=P.load_report(g,ship_factory,**({'until_tick':62} if how=='until' else {})); print(how,r.how); [print('  ',nm,who(w,nm)[:9]) for *_,nm,_ in SH]
