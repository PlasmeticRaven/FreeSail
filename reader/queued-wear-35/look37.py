import json,sys
DEG=dict(N=0,NE=45,E=90,SE=135,S=180,SSW=202.5,SW=225,NW=315); DEG['SE by S']=146.25; DEG['W by N']=281.25
def judge(o):
    if str(o['end']).startswith('ERR'): return 'err'
    acc=[s for s in o['said'] if s[1]!='order.rejected']
    if not acc or not acc[-1][0].startswith('steer '): return 'skip'
    if any(s[0] in('heave to',) for s in acc) and not any(s[0]=='fill away' for s in acc[[i for i,s in enumerate(acc) if s[0]=='heave to'][-1]:]): pass
    L=DEG[acc[-1][0][6:]]; near=abs((L+180)%360-180)<72
    if o['mode']=='heading' and o['target'] is not None and abs((o['target']-L+180)%360-180)<2: return 'ok'
    if near and (o['mode']!='heading'): 
        side='larboard' if (L%360)<180 else 'starboard'
        side={'larboard':'larboard','starboard':'starboard'}[side]
        return 'ok' if o['tack']==side else 'wrong tack'
    if near and o['mode']=='heading': # by the wind by compass
        return 'ok' if abs((o['target']-L+180)%360-180)<75 and (o['target']<180)==(L<180) else 'NOT'
    return 'NOT'
if __name__=='__main__':
    import glob,collections
    for f in sorted(glob.glob('out37/*-7.json')):
        D=json.load(open(f)); c=collections.Counter(judge(o) for o in D); g=sum(o['end']=='aground' for o in D); print(f[6:-5],len(D),dict(c),'aground',g)
