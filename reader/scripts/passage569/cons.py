from coast import *
def consort(port,frm,at,you,hour=8,kind='brig-sloop'):
    t=time.time(); w=make('falmouth',frm,14,hour,[(kind,'Harpy','keep the station off the Lizard within 10 miles')],at=at,you=you,nation='britain'); w.submit('fill away'); print('  ',w.submit('keep station four cables astern of the Harpy').text[:150]); w.run(1200)
    print('  ',w.world_order(f'ship "Harpy": intent bound for {port}','the director').text[:200]); run(w,'Harpy',4); out(w,'Harpy',f'consort {kind} -> {port} wind {frm}',t); print('    our ship',round(bearing_and_distance(w.position,hull(w,"Harpy")[1].position)[1]/1852,2),'nm off her; ground',[e.text[:80] for e in w.log if 'ground' in e.kind][:1]); sys.stdout.flush()
for a in [('Plymouth',200,(50.12,-4.33),(50.11,-4.34)),('Falmouth',110,(49.98,-4.95),(49.97,-4.96)),('Plymouth',110,(50.12,-4.33),(50.11,-4.34)),('Falmouth',225,(49.95,-5.05),(49.94,-5.06))]:
    try: consort(*a)
    except Exception as e: print('ERR',a,type(e).__name__,str(e)[:200])
