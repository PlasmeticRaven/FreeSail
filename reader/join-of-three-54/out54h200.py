# out54.py TREE JOB..: JOB=port:wind:order(0 plain,1 starboard):min:mark[:react]; the owner's road out of Carrick Road and the Sound. REACT: what a player does when the lookout first hails what she runs on
import sys,os,math; S='SCRATCH'; t=sys.argv[1]; v='-v' in sys.argv; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import at_anchor_in,events,THE_SOUND,CARRICK_ROAD
for job in [a for a in sys.argv[2:] if a!='-v']:
    port,wd,o,mn,mark,react=(job.split(':')+[''])[:6]; wd=float(wd)
    w=at_anchor_in(CARRICK_ROAD if port=='falmouth' else THE_SOUND,heading=200,wind=wd,start=datetime(1805,6,14,10,0))
    w.submit('get under way'+(' on the starboard tack' if o=='1' else ''))
    k=0
    while w.at_anchor and k<4000: w.run(10); k+=10
    w.run(int(float(mn)*60)); at=w.clock.tick; r=w.submit(f'shape a course for {mark}'); said=r.text; hail=None; end='afloat'; n=len(w.log); did=''
    for s in range(3000):
        w.run(1)
        for e in list(w.log)[n:]:
            if v and e.kind in('helm.set','helm.order','helm.course_given','ship.tacked','ship.wore','lookout.closing','lookout.land_ahead','ship.aground','ship.under_way','ship.missed_stays','evolution.failed','work.belayed','ship.aback'): print('    ',e.tick-at,e.kind,e.text[:260])
            if hail is None and (e.kind=='lookout.land_ahead' or e.kind=='lookout.closing' and any(q in e.text for q in('five cables','eight cables','four cables','six cables','seven cables'))):
                hail=(e.tick-at,e.text[:90])
                if react:
                    for x in react.split('+'): did+=f' | {x}: '+w.submit(x.replace('_',' ')).text[:150]
        n=len(w.log)
        g=events(w,'ship.aground')
        if g: end=f'ASHORE {(g[0].tick-at)//60}m '+g[0].text[g[0].text.find('on '):][:60]; break
    print(t,job,end,'| u %.1f'%(w.ship.dyn.u*1.944),'| hail',hail,'|',said[:420],did,flush=True)
