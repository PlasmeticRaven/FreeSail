exec(open(__import__('os').environ['S']+'/dz/f.py').read())
if M=='stop':
    for o in ('disengage','cease firing'):
        w,f,_=fight(); tally(w,f,300,'engaged'); t=w.clock.tick; q(w,o); tally(w,f,600,'after '+o); q(w,'fire as they bear','fire'); tally(w,f,300,'told to fire'); q(w,'engage the corvette to larboard'); tally(w,f,300,'engaged again'); print('  hands at quarters',bt(w)['quarters']); log(w,t,'disengag|guns\\.|hold|action.fired|cast|marine',lim=14)
if M=='arms':
    PN[0]=.05; w,f,_=fight(marines=False,foe_fires=False,open_=False); w.submit('hold your fire'); q(w,'engage the corvette to larboard','marines fire at will','small arms fire at will',n=160); tally(w,f,60,'musketry alone'); t=w.clock.tick; q(w,'disengage'); tally(w,f,300,'after'); log(w,t-60,'musket|volley|fired|small arms',lim=8); q(w,'marines fire at will'); tally(w,f,60,'marines told')
if M=='forms':
    w,f,_=fight(marines=True)
    for o in ('disengage','disengage her','disengage from her','disengage from the corvette','disengage from the Gloire','disengage the enemy','disengage the frigate','disengage the Harpy','engage nothing','engage no one','engage nobody','break off the action','break off the engagement','break off action','leave off the action','leave off engaging','leave off engaging her','Disengage!','disengage and make sail','disengage the guns','disengage the boarders','break off','stop engaging','do not engage her','break off the chase','engage none'):
        q(w,'engage the corvette to larboard',n=0); b=battery_of(w.ship); e=w.submit(o); print('  ',o,'->',e.kind,'|',e.text[:190],'| mark',b.target,str(b.mode)); w.run(2)
if M=='none':
    w,f,_=fight(open_=False,foe_fires=False); q(w,'disengage','engage nothing','disengage her'); print(bt(w)); q(w,'marines fire at will','disengage'); print(bt(w)); q(w,'fire a shot across the corvette\'s bows','disengage'); w.run(200); log(w,w.clock.tick-200,'fired|guns',lim=5); q(w,'engage the corvette to larboard','disengage her','disengage her')
    w=_sea_at(49.5,-5.5,FR,datetime(1805,6,12,10,0),climatology=True); q(w,'disengage')
if M=='stand':
    for so in ('standing order "open": every 2 minutes then engage the corvette to larboard','standing order "open": every 2 minutes then fire as they bear','standing order "open": at an enemy within 1 mile then engage her to larboard'):
        w,f,_=fight(); q(w,so,n=150); tally(w,f,130,'with the book'); t=w.clock.tick; q(w,'disengage'); tally(w,f,420,'after'); log(w,t,'standing|engage|order.acc',lim=8)
if M=='who':
    for cap,off in (('disengage','engage the corvette to larboard'),('disengage','fire as they bear'),('cease firing','engage the corvette to larboard'),('engage the corvette to larboard','disengage')):
        for a in ('the officer of the watch','the captain'):
            w,f,_=fight(marines=False); w.submit(cap); w.run(5); print('## captain:',cap,'| then',a,':',off); q(w,off,actor=a); print('    ',bt(w))
if M=='rules':
    w,f,_=fight(marines=False); q(w,'captain: carry on'); w.run(120); print(w.captain.state,w.captain.aside,bt(w)); t=w.clock.tick; q(w,'disengage'); print(w.captain.aside); tally(w,f,600,'the captain had her, then our disengage'); log(w,t,'captain|order|guns',lim=14); q(w,'captain: carry on'); tally(w,f,420,'carry on'); log(w,t+600,'captain|order.acc|guns',lim=10)
