import os; exec(open(os.environ['S']+'/b2s/lib.py').read()); m=sys.argv[1]
Q=('what ship is that?','where from?','where bound?','what cargo?','who commands?','how many days out?','heave to!')
if m=='nations':
    for when in (datetime(1803,6,12,10,0),datetime(1806,7,12,10,0)):
        for desc,nat in (('frigate','britain'),('corvette','france'),('frigate','spain'),('frigate','batavian-republic'),('frigate','united-states'),('frigate','portugal'),('frigate','denmark'),('frigate','morocco'),('xebec','algiers'),('frigate','sweden'),('frigate','russia')):
            w=sea(when=when)
            try: v=put(w,desc,nat,at(w,90,.2),'bound for Falmouth',name='Ariel')
            except Exception as e: print('##',when.year,desc,nat,'no:',str(e)[:90]); continue
            print('##',when.year,desc,nat); [print('   ',x,'->',answer_by_table(w,v,x)) for x in Q]
if m=='roles':
    for lab,desc,nat,goal,intent in (('trader intent','merchant brig','britain','bound for Falmouth','trade 60 tons of wine from Oporto to Plymouth'),('trader bound','merchant brig','britain','bound for Falmouth','bound for Plymouth'),('fisher','smack','britain','fishing off the Lizard','fish off the Lizard within 10 miles'),('privateer','lugger','france','bound for Falmouth','cruise for prizes off the Lizard within 10 miles'),('man of war bound','brig-sloop','britain','bound for Falmouth','bound for Plymouth'),('blockader','frigate','britain','bound for Falmouth','keep the station off the Lizard within 30 miles'),('packet','packet','britain','bound for Falmouth','bound for Falmouth'),('indiaman','indiaman','britain','bound for Plymouth','bound for Plymouth')):
        w=sea()
        try: v=put(w,desc,nat,at(w,90,.15),goal,intent=intent,name='Ariel')
        except Exception as e: print('##',lab,'no:',str(e)[:150]); continue
        w.submit('heave to'); w.run(61); print('##',lab,'| crew',v.crew is not None,'goal',v.goal)
        for x in Q: q(w,'hail her: '+x,n=260)
