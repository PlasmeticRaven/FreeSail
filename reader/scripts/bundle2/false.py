import os; exec(open(os.environ['S']+'/b2s/lib.py').read())
import inspect
Q=('what ship is that?','where from?','where bound?','what cargo?','heave to!')
CASES=(('privateer station','privateer schooner','france','cruise for prizes off Ushant within 10 miles'),('privateer bound','privateer schooner','france','bound for Brest'),('cruiser','brig-sloop','france','cruise for prizes off Ushant within 10 miles'),('patrol','frigate','france','keep the station off Ushant within 30 miles'),('blockade','frigate','britain','blockade Brest'),('trader','merchant brig','france','trade 60 tons of wine from Bordeaux to Brest'),('trader bound','merchant brig','france','bound for Brest'),('British trader','merchant brig','britain','trade 60 tons of wine from Oporto to Plymouth'))
for lab,d,nat,intent in CASES:
    for col in (None,'france' if nat=='britain' else 'britain'):
        w=sea(at=(48.3,-5.7)); 
        try: v=put(w,d,nat,at(w,90,.15),'bound for Falmouth',intent=intent,name='Ariel')
        except Exception as e: print('##',lab,'no:',str(e)[:140]); break
        w.submit('heave to'); w.run(61); x=v.crew
        if col:
            from freesail.world.signals import vessel_locker
            S_=x.ship.extra['signals'] if x else vessel_locker(v)
            e=w.world_order(f'ship "Ariel": colours {"British" if col=="britain" else "French"}','t'); 
            if e.data.get('result')!='done' and x: e=x.submit(f'hoist {"British" if col=="britain" else "French"} colours')
            w.run(240); print('##',lab,'FALSE:',e.text[:110])
        else: print('##',lab,'TRUE')
        for q_ in Q[:4]: print('   ',q_,'->',answer_by_table(w,v,q_,other_world=x))
