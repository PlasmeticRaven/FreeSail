import json,os,re
S=os.environ['S']; m=json.load(open(f'{S}/hl/fuzz.mend.json'))
neg=re.compile(r"\b(leaves|leaving|past|beyond|out of|quits|loses|clears|opens|never|not|cannot|can't|won't|scarcely|hardly|without|before|until|still|yet|refuses|fails|stops|avoids|escapes|too|far|lost|no|last|expects|awaits|wants|waits|soon|almost)\b")
g=[u for u in m if m[u][0]]
print('with a no or an opposite, taken:',[(u,m[u][0]) for u in g if neg.search(u)][:60])
near=re.compile(r"\b(near\w*|reach\w*|inside|under|into?|within|just|at|gains|close\w*|comes|coming|draws|enters|approach\w*|lies|stands|runs|falls|passes|able|about|ready|enough|can|could|may|might|must|shall|will|should|be)\b")
print('nearness, taken for a hail:',[(u,m[u][0]) for u in g if near.search(u) and m[u][0]!='a sail within hail'][:80])
print('=====')
w=r"^(?:a|the) (?:\w|'|-)+ "
rest=[(u,m[u][0]) for u in g if neg.search(u) and not re.match(r"^(a|the) (last|lost|far)\b",u)]
print(len(rest),[r for r in rest if not re.match(r"^(a|the) (never|not|cannot|can't|won't|scarcely|hardly|without|before|until|still|yet|leaves|leaving|past|beyond|quits|loses|clears|opens|refuses|fails|stops|avoids|escapes|expects|awaits|wants|waits)\b",r[0])][:40])
print(sum(1 for r in rest if r[0].startswith(('a ','the '))))
print('near but a hail, not nonsense:',[(u,m[u][0]) for u in g if near.search(u) and m[u][0]!='a sail within hail' and not re.match(r"^(a|the) (near|the)?\w* ?",u)][:40])
