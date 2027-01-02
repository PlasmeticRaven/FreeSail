exec(open(__import__('os').environ['S']+'/qy/q.py').read())
from freesail.orders.vocabulary import load_vocabulary
from freesail.agents import tools as T
V=load_vocabulary(); text=str(T._grammar_topic().text if hasattr(T._grammar_topic(),'text') else T._grammar_topic()); L=[l for l in text.replace('\\n','\n').split('\n') if l.strip().startswith('send the boat')]
print(len(text),L[0][:900] if L else 'none')
page=L[0]; names=re.search(r"her name: ([^)]*)\)",page); forms=['send the boat']+[x.strip() for x in page.split('(also: ')[1].split(';')[0].rstrip(')').split(',')]
if names:
    N=[x.strip() for x in names[1].split(',')]; bad=[]; k=0
    for f in forms:
        for n in N:
            for a in('the','a'):
                if f' {a} boat' in f:
                    k+=1; g=f.replace(f' {a} boat',f' {a} {n}')
                    if V.phrase_to_verb.get(g)!='send the boat': bad.append(g)
    print('forms of the page',len(forms),'names',len(N),'by the rule',k,'not taken',bad)
    hers={'launch':'the launch','barge':'the barge','pinnace':'the pinnace','cutter':'the first cutter','first cutter':'the first cutter','second cutter':'the second cutter','jolly boat':'the jolly boat'}; wrong=[]; n_=0
    for i,f in enumerate(forms):
        n=list(hers)[i%7]; a='the' if ' the boat' in f else 'a'; g=f.replace(f' {a} boat',f' {a} {n}'); tail=' purser' if f.endswith('the') else ' the purser' if f.endswith('with') else ' the prices' if f.endswith('for') else ''
        w=at_anchor_in(CARRICK_ROAD); e=w.submit(g+tail); w.run(3); d=w.dealings.boat; n_+=1
        if not d.away or d.boat_name!=hers[n]: wrong.append((g+tail,e.text[:140],d.boat_name if d.away else None))
    print('given at the prompt',n_,'wrong:',wrong)
json.dump(sorted(s for s,v in V.phrase_to_verb.items() if v=='send the boat'),open(os.environ['S']+f'/qy/forms.{M}.json','w'))
json.dump(dict(V.phrase_to_verb),open(os.environ['S']+f'/qy/all.{M}.json','w'))
from freesail.world import leave
w=at_anchor_in(CARRICK_ROAD)
for no,g in (('send the boat ashore','send the boat ashore'),('send the boat ashore','send the jolly boat ashore'),('send the launch ashore','send the boat ashore'),('send the launch ashore','send the cutter ashore'),('send the boat','send the barge ashore')):
    try: print('  a no to',no,'| shuts',g,'->',leave.is_forbidden(w.ship,V,no,g))
    except Exception as e: print('   ',no,g,type(e).__name__,e)
