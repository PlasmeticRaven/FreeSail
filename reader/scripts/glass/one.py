from lib import *
SC={
 'speck: a brig a mile off and made out; a sail nine miles off on the same bow':([('near','brig-sloop','france',30,1.0),('speck','corvette','britain',34,9.5)],11),
 'speck, the near one a frigate at two miles; the speck on the same point':([('near','frigate','france',30,2.0),('speck','corvette','britain',30,10)],11),
 'two brigs on one point, near and far':([('near','merchant brig','britain',30,0.8),('far','merchant brig','britain',30,2.6)],11),
 'two brigs a point apart':([('near','merchant brig','britain',24,1.0),('far','merchant brig','britain',38,1.6)],11),
 'a brig on the bow, a ship right ahead beyond':([('near','brig-sloop','britain',-20,3.0),('far','frigate','britain',-3,3.4)],8),
 'three: brig near, ship, a speck, all on the starboard bow':([('near','merchant brig','britain',25,0.8),('ship','corvette','britain',35,2.0),('speck','brig-sloop','france',45,9)],11),
 'night: two':([('near','merchant brig','britain',25,0.6),('far','corvette','britain',40,1.5)],23),
}
P=['the sail on the starboard bow','the sail ahead','a sail right ahead','the ship on the starboard bow','the ship right ahead','the stranger on the starboard bow','the brig on the starboard bow','the sail to windward','the sail to leeward','the sail','the sail distant a mile','the sail on the starboard bow, distant a mile','the brig on the starboard bow, distant three miles']
for name,(s,h) in SC.items():
    w=scene(s,hour=h); print('##',name)
    items=w.readings["strangers"]["items"]
    for i in items: print('      ',i['id'],'|',{k:i.get(k) for k in('words','relative','bearing','level','distance')})
    ps=list(P)
    for i in items: ps.append(f"a sail bearing {i['bearing']}")
    for p in dict.fromkeys(ps):
        e=w.submit('the glass on '+p); print(f'   {p:55s} -> {who(w,e) if e.kind!="order.rejected" else "refused: "+e.text[:90]}')
