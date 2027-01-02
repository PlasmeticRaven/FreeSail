exec(open(__import__('os').environ['S']+'/dz/f.py').read())
def hull(): w,f,_=fight(); go(w,f,120); return w,f
if M=='engage':
    w,f=hull(); q(w,'pipe down',n=130); go(w,f,60); q(w,'beat to quarters',n=700); q(w,'engage the corvette to larboard',n=400); tally(w,f,200,'after engage'); q(w,'engage her to larboard','fire as they bear','marines fire at will',n=250); tally(w,f,200,'after fire as they bear')
if M=='quiet':  # held already, secured, nothing engaged
    w,f=hull(); q(w,'disengage','pipe down','beat to quarters',n=700); q(w,'engage the corvette to larboard',n=300); tally(w,f,120,'engaged')
    w,f,_=fight(open_=False,foe_fires=False); q(w,'pipe down','beat to quarters','engage the corvette to larboard',n=600); tally(w,f,120,'never engaged before')
    w,f=hull(); q(w,'secure the guns'); go(w,f,1500); q(w,'pipe down','beat to quarters',n=600)
if M=='rules': # our captain by the rules after our pipe down; and one with a wreck in a fight
    w,f=hull(); w.world_order('captain: cruise for prizes off the Lizard within 10 miles','t'); go(w,f,60); t=w.clock.tick
    from freesail.evolutions.scripts import wrecks
    from freesail.evolutions.scripts import wrecks as W
    from freesail.combat import hits as H
    sp=[x for x in w.ship.spars.values() if 'topgallant' in x.id and 'mast' in x.id and 'fore' in x.id][0]; sp.wrecked=True; print('wreck made of',sp.id)
    print('wrecks',len(wrecks(w.ship)),w.captain.state); tally(w,f,900,'a captain by the rules, a wreck aloft, engaged'); print(w.captain.state); log(w,t,'piped|quarters|wreck|strike|struck',lim=14)
if M=='near':
    PN[0]=.12; w,f=fight()[:2]; go(w,f,20); q(w,'pipe down',n=90); w.world_order('captain: cruise for prizes off the Lizard within 10 miles','t'); t=w.clock.tick; tally(w,f,400,'the rules captain, a cable off'); print(w.captain.state); log(w,t,'quarters|guns\.|held|action.fired|struck',lim=12,n=200)
if M=='hand': # the player piped down, then a captain by the rules has her
    w,f=hull(); q(w,'pipe down',n=90); w.world_order('captain: cruise for prizes off the Lizard within 10 miles','t'); t=w.clock.tick; tally(w,f,600,'the rules captain has her after it'); print(w.captain.state); log(w,t,'quarters|guns\.|held|fire',lim=12,n=230)
