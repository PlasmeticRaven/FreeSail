from lib import *
print('=== G remove by post; the visiting captain and our letter; the refusal names')
w,v,h=two_frigates(); us=w.players; cap=h.people.captain
# another letter in each captain's hands: a refusal aboard us names whose?
wo(w,'aboard: a letter from the port admiral to the captain, on the cabin table: "Two."'); ask(w,us,'go to the cabin','take the letter from the port admiral','come on deck','read the letter'); 
ask(w,h,'read the letter')
# another ship's captain is taken out of the game: does ours lose his letters?
try:
    with w.as_hull(h): h.people.remove(cap)
    print('   her captain removed; letters',letters(w), [ (t.name,t.place,t.spot,t.keeper) for t in TH.things_of(w)])
except Exception as e: print('   remove:',type(e).__name__,e)
