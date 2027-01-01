from lib import *
V=['give chase to {}','make out {}','take a bearing of {}','the bearing of {}','hail {}: what ship is that?','keep station two cables astern of {}','lay her aboard: {}','send the boat to {} with the master','show the private signal to {}','take possession of {}','steer for {}','engage {}','aim at {}','fire at {}','bring {} on the starboard beam']
def run(title,sails,phrases,hour=11,orders=(),quarters=False,verbs=V):
    print('##',title)
    for ph in phrases:
        for v in verbs:
            w=scene(sails,hour=hour,orders=orders)
            if quarters:
                for o in('beat to quarters','cast loose the guns'): w.submit(o)
                w.run(400)
            if v==verbs[0] and ph==phrases[0]:
                for i in w.readings["strangers"]["items"]: print('      ',i['id'],'|',i['words'][:150])
            a=v.format(ph); e=w.submit(a); t=e.text
            print(f'   {a[:70]:70s} -> {e.kind[:22]:22s} {t[:230]}')
which=sys.argv[1] if len(sys.argv)>1 else ""
E1=('enemy','frigate','france',35,0.35); SP=('speck','corvette','britain',40,9.5)
if which=='a': run('an enemy frigate close on the bow, colours shown; a speck nine miles off on the same bow',[E1,SP],['the sail on the starboard bow'],quarters=True,orders=())
if which=='b': run('a brig a mile off, a speck on the same bow',[('near','brig-sloop','france',30,0.7),SP],['the sail to leeward'],verbs=V[:11])
if which=='c':
    run('guns: the enemy on the beam at three cables, a speck beyond',[('enemy','frigate','france',85,0.3),('speck','corvette','britain',88,9.5)],['the sail to leeward','the sail abeam to starboard'],quarters=True,verbs=['engage {} to starboard','give chase to {}'])
    run('"the ship": a frigate close, made out a frigate; a ship two miles and a half beyond',[E1,('far','corvette','britain',38,2.6)],['the ship on the starboard bow','the ship to leeward'],verbs=['give chase to {}','hail {}: what ship is that?','the glass on {}'])
    run('a point of swing: two brigs, the far one said in full',[('near','merchant brig','britain',24,1.0),('far','merchant brig','britain',38,1.6)],['the brig on the starboard bow, bearing NNE, distant a mile','the brig on the starboard bow, bearing N by E, distant a mile'],verbs=['give chase to {}'])
    run('our consort near, a stranger far, both brigs',[('Archer','brig-sloop','britain',30,0.8),('far','brig-sloop','france',33,2.6)],['a brig on the starboard bow','a sail on the starboard bow'],verbs=['give chase to {}'])
