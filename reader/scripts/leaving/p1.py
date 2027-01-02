exec(open(__import__('os').environ['S']+'/dz/f.py').read())
if M=='pipe':
    w,f,_=fight(); tally(w,f,120,'engaged'); t=w.clock.tick; q(w,'pipe down'); tally(w,f,600,'piped down'); q(w,'beat to quarters'); tally(w,f,300,'at quarters again'); q(w,'fire as they bear'); tally(w,f,300,'told to fire'); log(w,t,'action.fired|quarters|guns|piped',lim=14)
if M=='pipe2':
    w,f,_=fight(); tally(w,f,120,'engaged'); q(w,'pipe down'); go(w,f,60); q(w,'beat to quarters','engage the corvette to larboard'); tally(w,f,240,'engaged again'); print('-- held before'); w,f,_=fight(); go(w,f,60); q(w,'cease firing','pipe down','beat to quarters','engage the corvette to larboard'); tally(w,f,240,'after')
if M=='word':
    w,f,_=fight(open_=False); q(w,'hold your fire','engage the corvette to larboard','fire No. 5 larboard gun','fire','pipe down',n=200); tally(w,f,300,'a word and a gun waiting, piped down'); print(battery_of(w.ship).single,battery_of(w.ship).word)
if M=='arms':
    PN[0]=.05; w,f,_=fight(marines=False,foe_fires=False,open_=False); w.submit('hold your fire'); q(w,'engage the corvette to larboard','marines fire at will','small arms fire at will',n=100); tally(w,f,60,'musketry alone'); q(w,'pipe down'); tally(w,f,300,'after')
if M=='none':
    w,f,_=fight(open_=False,foe_fires=False); q(w,'pipe down',n=600); w=_sea_at(49.5,-5.5,FR,datetime(1805,6,12,10,0),climatology=True); w.submit('call all hands'); w.run(300); q(w,'pipe down','pipe down',n=600)
if M=='officer':
    w,f,_=fight(); go(w,f,60); q(w,'pipe down',actor='the officer of the watch'); tally(w,f,300,'after'); q(w,'beat to quarters','fire as they bear',actor='the officer of the watch'); tally(w,f,200,'again')
if M=='other':
    for o in ('secure the guns','captain: carry on'):
        w,f,_=fight(); go(w,f,60); q(w,o); tally(w,f,300,o)
