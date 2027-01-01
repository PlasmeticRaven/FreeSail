from lib import *
def run(title,sails,words,verbs,quarters=True):
    print('##',title)
    for ph in words:
        for v in verbs:
            w=scene(sails)
            if quarters:
                for o in('beat to quarters','clear for action'): w.submit(o)
                w.run(1)
            its={i['id']:i for i in w.readings['strangers']['items']}
            if v==verbs[0] and ph==words[0]: [print('     ',k,'|',i['words'][:100]) for k,i in its.items()]
            p=its['enemy']['bearing']; e=w.submit(v.format(ph.format(p=p))); d=str(e.data); ids=[x for x in its if f"'{x}'" in d or f'sail:{x}' in d]
            print(f'   {v.format(ph.format(p=p))[:88]:88s} -> {",".join(ids) or "-":7s} {e.text[:150]}')
V=['engage {} to starboard','give chase to {}','hail {}: what ship is that?']
# the lookout said of the enemy "distant five cables" a minute ago; she has closed to four; a friend of ours is at five
E=('enemy','frigate','france',34,0.40); F=('friend','frigate','britain',31,0.51)
run('the enemy, five cables a minute ago, is at four; a friend of her kind is at five on the same point',[E,F],['the frigate on the starboard bow, distant five cables','the frigate on the starboard bow, bearing {p}, distant five cables','the sail on the starboard bow, distant five cables','the French frigate on the starboard bow, distant five cables','the frigate on the starboard bow'],V)
run('the same a mile off and more: the enemy, two miles a while ago, at a mile; a friend at two',[('enemy','frigate','france',33,1.2),('friend','frigate','britain',31,2.1)],['the sail on the starboard bow, distant two miles','the ship on the starboard bow, distant two miles'],V[1:2])
