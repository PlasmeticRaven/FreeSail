from lib import *
print('=== F fetches')
w,v,h=two_frigates(); us=w.players
P=lambda who,hull: hull.people.find(who)
hs,os_=P('the surgeon',h),P('the surgeon',w); om=P('the master',w); hm=P('the master',h)
print('   ours',os_.name,om.name,'hers',hs.name,hm.name)
goes(w,'Lynx',hs.name,'the frigate'); print('   hers came',wait(w,lambda: hs.hull==us.id and not h.dealings.boat.away))
def fetch(ship,who,f):
    r=wo(w,f'ship "{ship}": order send the boat to the frigate for {who}'); wait(w,f,60); wait(w,lambda: not h.dealings.boat.away,60)
fetch('Lynx','the surgeon',lambda: hs.hull==h.id or os_.hull!=us.id); print('   for "the surgeon": hers is in',hs.hull,'| ours in',os_.hull)
if os_.hull==h.id: print('   OURS CARRIED OFF')
# ours over there, and hers of the same post there
ask(w,us,f'send the boat to the Lynx with {om.name}'); wait(w,lambda: om.hull==h.id and not us.dealings.boat.away)
ask(w,us,'send the boat to the Lynx for the master'); wait(w,lambda: om.hull==us.id or hm.hull==us.id,80); wait(w,lambda: not us.dealings.boat.away,60)
print('   for "the master": ours in',om.hull,'| hers in',hm.hull)
if om.hull!=us.id:
    ask(w,us,f'send the boat to the Lynx for {om.name}'); wait(w,lambda: om.hull==us.id,80); print('   for his name: ours in',om.hull,'hers in',hm.hull)
# both of one name
hs.name='Mr Bailey'; hs.surname='Bailey'; 
goes(w,'Lynx',"the surgeon",'the frigate'); wait(w,lambda: hs.hull==us.id and not h.dealings.boat.away); print('   (hers renamed Mr Bailey, as ours) aboard us:',hs.hull==us.id)
fetch('Lynx','Mr Bailey',lambda: hs.hull==h.id or os_.hull!=us.id); print('   for "Mr Bailey": hers in',hs.hull,'| ours in',os_.hull)
