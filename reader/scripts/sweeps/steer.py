from lib import *
# how she is steered: the course given at the order, after they are out, or already full and by
def go(s,hour,wind,frm,crs,how,at=(49.75,-5.0),fit=None):
    w=sea(s,at=at,hour=hour,kn=wind,frm=frm,fit=fit); w.submit('set plain sail'); w.run(300)
    if how=='by the wind': w.submit('full and by')
    w.run(300); t=w.clock.tick; a=''
    if how=='before': a=w.submit(f'steer {crs}').text; w.run(300); w.submit('sweep her')
    elif how=='with': w.submit('sweep her'); a=w.submit(f'steer {crs}').text
    elif how=='after': w.submit('sweep her'); w.run(240); a=w.submit(f'steer {crs}').text
    else: w.submit('sweep her')
    H=[]
    t1=w.clock.tick; u=0
    for k in range(12): w.run(600); H.append(round(math.degrees(w.ship.dyn.heading))%360)
    bx=sum('box her off' in e.text for e in w.log if e.tick>=t); ab=sum(e.kind=='ship.aback' for e in w.log if e.tick>=t)
    print(f'{s} h{hour} wind {wind} from {frm} course {crs} {how:12} | heads {H} | boxed {bx} aback {ab} kn {kn(w)} {sw(w)} | {a[:170]}'); sys.stdout.flush()
if __name__=='__main__':
    m=sys.argv[1]
    for hour in (2,10):
        for (kn_,frm) in ((0,180),(2,180)):
            for how in('with','after','before','by the wind'):
                for crs in ((150,330) if how!='by the wind' else (None,)): go(m,hour,kn_,frm,crs,how)
