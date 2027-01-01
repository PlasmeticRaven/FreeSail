import sys; A=sys.argv[1]; sys.argv=['x','checkpoint','1','2']
exec(open(os.environ['S']+'/st/seat.py').read() if 'os' in dir() else open(__import__('os').environ['S']+'/st/seat.py').read())
import shutil
D=Path(os.environ['S'])/'st/old'
if A=='make':
    shutil.rmtree(D,ignore_errors=True); g=begin(); sv=g.driver.save('old'); p=Path(sv.data['path']); D.mkdir(); [shutil.copy(f,D/f.name) for f in p.parent.iterdir() if f.is_file()]; shutil.copytree(REC[0],D/'consent'); print('saved',sorted(x.name for x in D.iterdir()))
elif A=='open':
    REC[0]=str(D/'consent'); p=next(f for f in D.glob('*.json'))
    for how,until in(('checkpoint',None),('replay',None),('until',420)):
        cp=replay.checkpoint_path(p); off=Path(str(cp)+'.off')
        try:
            if how=='replay': cp.rename(off)
            w,_=console.start_world(argparse.Namespace(load=str(p),until=until,replay_anyway=True,scenario=None)); print('##',how,w.load_report.how,' / '.join(w.load_report.words)[:330])
            d=tmp/f'o{how}'; d.mkdir(); shutil.copytree(REC[0],d/'consent'); g=Game(d,world=w); w.consent_records_dir=str(d/'consent'); st(g,'opened'); g.driver.tick(7200); st(g,'two hours'); 
            if director_seats(w).get(KEY): session(g); g.driver.tick(600); st(g,'ten minutes of a session')
        except BaseException as e: print('##',how,type(e).__name__,str(e)[:500])
        finally:
            if off.exists(): off.rename(cp)
elif A=='new':
    g=begin(); g=night(g); g.driver.tick(600); sv=g.driver.save('new'); p=Path(sv.data['path']); shutil.rmtree(D,ignore_errors=True); D.mkdir(); [shutil.copy(f,D/f.name) for f in p.parent.iterdir() if f.is_file()]; shutil.copytree(REC[0],D/'consent')
elif A=='left':
    print('## the session ends of itself (its door stands down), then saved and opened'); g=begin(); h=g.world.agents[O]; h.stand_down('the client closed'); st(g,'stood down'); g.driver.tick(1200); st(g,'twenty minutes'); g=night(g); g.driver.tick(4000); st(g,'opened, an hour on'); 
    print('## a seat held and no door come yet'); d=tmp/'z'; d.mkdir(); g=Game(d); _granted(g,WEIGHTS,seats=3); REC[0]=str(g.records); q(g.world,f'seat: {WEIGHTS} as officer for 1 hours'); g.driver.tick(300); st(g,'waiting'); g=night(g); g.driver.tick(600); st(g,'opened')
    if director_seats(g.world).get(KEY): session(g); g.driver.tick(1800); st(g,'half an hour of it')
