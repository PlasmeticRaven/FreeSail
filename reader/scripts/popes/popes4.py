import sys,os; sys.argv=[sys.argv[0],'x']+sys.argv[1:]; exec(open(os.environ['S']+'/b2s/popes.py').read().split("if M=='seeds'")[0])
import shutil; f=F/'sleep.json'; who=lambda w,n='Ariel':[(p.name,p.role) for p in w.vessels.find(n).crew.people.people][:6]
st=lambda w:('awake' if w.vessels.find('Ariel').crew.awake else 'ASLEEP',w.vessels.find('Ariel').detail)
if sys.argv[2]=='mk':
    w=mk(7); w.world_order('ship: a corvette "Ariel" of Britain at 49 30.3 N 5 29.6 W, bound for Falmouth, intent: bound for Falmouth','t'); w.run(61); a=who(w); print('met',st(w),a)
    e=w.world_order('ship "Ariel": order shape a course for 49 45.0 N 5 10.0 W','t'); print(e.text[:160]); w.submit('make sail; steer west-southwest') ; 
    for i in range(110):
        w.run(300)
        from freesail.world.geo import bearing_and_distance as bd
        v=w.vessels.find('Ariel'); d=bd(w.position,v.position)[1]
        d=d/1852 if d>100 else d
        if d>8: break
    print('apart',round(d,1),'after',w.clock.tick,st(w)); P.save_to_file(w,f)
else:
    for how in('checkpoint','replay'):
        g=F/f'sleep-{how}.json'; shutil.copy(f,g); shutil.copy(P.checkpoint_path(f),P.checkpoint_path(g)) if how=='checkpoint' else P.checkpoint_path(g).unlink(missing_ok=True)
        w,r=P.load_report(g,ship_factory); v=w.vessels.find('Ariel'); print(how,r.how,st(w)); v.position=type(v.position)(w.position.lat_deg+.005,w.position.lon_deg+.005)
        w.run(180); print('   woken',st(w),who(w) if w.vessels.find('Ariel').crew else None)
