from lib import *
def t(title,sails,ps,hour=11):
    w=scene(sails,hour=hour); print('##',title); 
    for i in w.readings["strangers"]["items"]: print('      ',i['id'],'|',i['words'][:110])
    for p in ps:
        e=w.submit('the glass on '+p); print(f'   {p:66s} -> {who(w,e) if e.kind!="order.rejected" else "refused"}')
E1=('enemy','frigate','france',35,0.35); SP=('speck','corvette','britain',40,9.5)
t('enemy close, speck beyond',[E1,SP],['the sail on the starboard bow','the sail to leeward','the ship on the starboard bow'])
t("the owner's: brig on the bow, a ship right ahead beyond",[('brig','brig-sloop','britain',-26,3.0),('ship','frigate','britain',-9,3.4)],['a sail right ahead','a ship right ahead','a sail on the larboard bow','a sail on the starboard bow','a brig right ahead'],hour=8)
t('a point apart',[('near','merchant brig','britain',24,1.0),('far','merchant brig','britain',38,1.6)],['the brig on the starboard bow, bearing N by E','the brig on the starboard bow, bearing NNE'])
t('one point, alike but for the distance',[('near','merchant brig','britain',30,1.1),('far','merchant brig','britain',30,2.0)],['the brig on the starboard bow, bearing N by E, distant two miles','the brig on the starboard bow, distant a mile'])
