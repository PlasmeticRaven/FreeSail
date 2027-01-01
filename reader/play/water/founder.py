"""The captain's first ship has seams working and nobody at the pumps; he goes in his launch to a brig, takes command, and his first ship founders behind him. He sails on a day. Beside it the same game where her seams hold. The brig's weather, sun and place in both, and where one place lies on the weather's plane. Saved an hour after, opened by three roads. founder.py K HOURS [current_kn toward]"""
import sys,json,tempfile as T; exec(open(sys.argv[1]+'/scene.py').read()); from freesail.world import knowledge; from freesail.core import replay
H=int(sys.argv[2]); cur=(float(sys.argv[3]),float(sys.argv[4])) if len(sys.argv)>4 else None
FLY=dict(id='fly',description='merchant brig',name='Fly',nation='britain',position='50 09.0 N 5 02.25 W',lies='at anchor',goal='patrolling off Falmouth within 5 miles',free_intent='lie at an anchor and wait')
def begun(seams):
    w=sea(cur,(FLY,),pos='50 08.9 N 5 02.4 W',weather=dict(climatology=True),start='1805-06-12T08:00',orders=('let go the best bower',)); w.run(120); me=knowledge.players_person(w); W=lambda o: w.world_order(o,source=knowledge.OWNER_SOURCE)
    print(W('command: a new command for Captain Bowen: the merchant brig "Fly" at Falmouth').text[:120])
    for k in range(seams): e=W('aboard: a seam found working')
    say(w,'go to the boat'); say(w,'come alongside the Fly')
    for k in range(120):
        w.run(60)
        if str(me.hull)=='fly': break
    say(w,'take command of her'); w.run(60); print('the players ship',w.players.id,w.clock.ship_time); return w
def sky(x): h=x.players; c=h.conditions; t=x.sun_times(); return (c.sky,c.weather,c.visibility,round(c.pressure_hpa,2),round(h.wind.base_speed*1.944,3),str(t.sunrise)[11:19],str(t.sunset)[11:19],f'{h.position.lat_deg:.4f} {h.position.lon_deg:.4f}')
a,b=begun(500),begun(0); down=None; n=apart=0; SAVED=None; most=0
for k in range(H*6):
    a.run(600); b.run(600); f=a.first_hull; g=(getattr(f.ship,'extra',{}) or {}).get('foundered')
    if g and down is None:
        down=k; print(f'FOUNDERED at tick {g}:',[(e.tick,e.text[:160]) for e in f.log if e.kind=='ship.foundered']); print('   told in the brig:',[(e.tick,e.kind,e.text[:160]) for e in a.players.log if e.tick>=g and ('gone down' in e.text or 'lost' in e.kind)][:4])
        for x in (a,b):
            for o in ('weigh anchor','make sail','steer south'): x.submit(o); x.run(240)
    if down is None: continue
    P=a.players.position; A2,B2=a.weather_plane(P),b.weather_plane(P); off=math.hypot(A2[0]-B2[0],A2[1]-B2[1]); most=max(most,off); s,t=sky(a),sky(b); n+=1; apart+=s!=t
    if k in (down,down+6,down+36,down+72,down+108) or k==H*6-1: print(f'{a.clock.ship_time} same {s==t}\n    hers gone   {s}\n    hers afloat {t}'); print(f'    one place on the weather\'s plane in the two games: {off:.1f} m apart | first ship',format_position(f.position),'and afloat',format_position(b.first_hull.position))
    if k==down+6: D=T.mkdtemp(); replay.save_to_file(a,D+'/f.json'); SAVED=a.clock.tick
    if k==down+12: END=sky(a),a.clock.tick,[(e.tick,e.kind,e.text) for e in a.players.log]
print('looks apart',apart,'of',n,'| the plane at most',round(most,1),'m apart')
for road in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS) if SAVED else ():
    try: x=replay.load_report(D+'/f.json',ship_factory)[0] if road=='checkpoint' else replay.replay(json.load(open(D+'/f.json')),ship_factory,road=road)
    except Exception as z: print('opened by',road,'REFUSED',type(z).__name__,str(z)[:300]); continue
    t0=x.clock.tick; x.run(END[1]-t0); print('opened by',road,'at',t0,'saved',SAVED,'| an hour on the same sky',sky(x)==END[0],'the same log',[(e.tick,e.kind,e.text) for e in x.players.log]==END[2])
print('ended 0')
