from lib import *
w,v,h=two_frigates()
for t in TH.things_of(w): t.keeper_home=''
print('before:',w.submit('the people').text.split('.')[0][:200]); w.registry.rehome(h.people.find('the captain') or h.people.captain,str(w.players.id)); print(letters(w)); print(w.submit('read the letter').text[:200])
