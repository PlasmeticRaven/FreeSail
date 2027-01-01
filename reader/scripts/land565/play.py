from lib import *
V=('merchant brig','denmark',49.945,-5.245); M=('merchant brig','france',49.955,-5.22)
O=('engage the brig to starboard','lay her aboard: the brig','lay her aboard','engage her to starboard','engage the nearest brig to starboard','engage the nearer brig to starboard','engage the merchant brig to starboard','give chase to the brig')
def case(t,seen,hid,more=(),colours=None,after=70):
    w,P=scene({'Seen':seen,'Hidden':hid}); 
    if colours is not None:
        c=vessel_locker(P['Seen']).colours; c.nation,c.adjective=colours
    w.run(130); print('##',t); show(w); l=[i['words'].split(':')[0] for i in w.readings['strangers']['items'] if i['id']==P['Seen'].id]
    hide(w,P['Hidden']); w.run(after); show(w)
    l=[i['words'].split(':')[0] for i in w.readings['strangers']['items'] if i['id']==P['Seen'].id][:1]
    for o in (*O,*more,*(f'engage {x[:1].lower()+x[1:]} to starboard' for x in l),*(f'lay her aboard: {x[:1].lower()+x[1:]}' for x in l)): g(w,o)
    return w,P
m=sys.argv[1]
if m=='1': case('a Dane in sight, a Frenchman hid',V,M,('engage the Danish brig to starboard','engage the Dane to starboard','lay her aboard: the Danish merchant brig'))
if m=='2': case('a Frenchman in sight, a Dane hid',(M[0],M[1],V[2],V[3]),('merchant brig','denmark',M[2],M[3]))
if m=='3': case('a Frenchman in sight, another Frenchman hid',(M[0],M[1],V[2],V[3]),M)
if m=='4': case('a Frenchman under British colours in sight, a Frenchman hid',(M[0],M[1],V[2],V[3]),M,('engage the British brig to starboard',),('britain','British'))
if m=='5': case('a brig showing no colours in sight, a Frenchman hid',(M[0],M[1],V[2],V[3]),M,(),('',''))
if m=='6': case('a Dane in sight, one of ours hid',V,(M[0],'britain',M[2],M[3]),('engage the Danish brig to starboard',))
if m=='7': case('one of ours in sight, a Frenchman hid',(V[0],'britain',V[2],V[3]),M)
if m=='8': # no colours, on the very bearing she was lost on
    case('no colours in sight, on the bearing the Frenchman was lost on',(M[0],M[1],49.953,-5.2175),M,(),('',''))
if m=='9': # engaged already; then thirty minutes
    w,P=scene({'Seen':V,'Hidden':M}); w.run(130); g(w,'engage the Danish brig to starboard',False); hide(w,P['Hidden']); w.run(70); show(w); g(w,'engage the brig to starboard',False); g(w,'lay her aboard: the brig',False); print('## 31 minutes on, the guns on nobody'); battery_of(w.ship).target=''; w.run(1860); show(w); g(w,'engage the brig to starboard')
if m=='10': # the hidden one is struck, a prize of ours
    w,P=scene({'Seen':(M[0],M[1],V[2],V[3]),'Hidden':M}); c=vessel_locker(P['Seen']).colours; c.nation=c.adjective=''; P['Hidden'].struck=True; w.run(130); g(w,'engage the brig to starboard'); hide(w,P['Hidden']); w.run(70); show(w); g(w,'engage the brig to starboard'); g(w,'lay her aboard: the brig')
