from lib import *
for after in (['no, wait'],['wait'],['not yet'],['belay that'],['call me before you tack ship'],['do not tack ship'],['a fine night'],['heave to']):
    w,h=seated(); w.submit('ask the captain may I tack ship?',actor=HIS); w.submit('tell the officer aye')
    for a in after: w.submit('tell the officer '+a)
    print('   aye, then',after,'-> may tack:',tools.told_order(w,OFFICER,'tack ship'),leaves(h))
w,h=seated(); w.submit('ask the captain may I tack ship?',actor=HIS); w.submit('tell the officer aye'); print('   refused by the ship:',w.submit('tack ship',actor=HIS).text[:110],'| left',leaves(h)); 
w,h=seated(); w.submit('ask the captain may I set the royals?',actor=HIS); w.submit('tell the officer aye'); w.submit('set the royals',actor=HIS); print('   given once: left',leaves(h),'again:',tools.told_order(w,OFFICER,'set the royals'))
w,h=seated(); w.submit('ask the captain may I tack ship?',actor=HIS); print('   answer by order:',w.submit('tell the officer you may').text[:200]); 
for d in('draft a book called Night: at sunset take in the royals','write the night orders'):
    w,h=seated(); e=w.submit(d); w.run(5); print('   ',d,'->',e.text[:200],'| officer has deck',h.agent.deck, w.people.captain.where)
