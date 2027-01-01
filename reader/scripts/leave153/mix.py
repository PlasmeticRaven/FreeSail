# ON THE OLDER TREE: mixtures: a player's orders all in one second in a random turn (seed), then aboard her one more. mix.py <seed> <file>
import sys,random
seed=int(sys.argv[1]); out=sys.argv[2]; r=random.Random(seed)
src=open(sys.argv[0].replace('mix.py','make.py')).read(); head,tail=src.split("G='you may heave to'")[0],src[src.index("w.run(120); print('  her captain in'"):]
sys.argv=['make.py','zmix' if seed%2 else 'mix',out]; exec(head)
W=['you may tack ship','you may heave to','you may furl the royals','you may not heave to','tell the officer of the watch to set the royals','you may wear ship','you may set the royals','tell the officer of the watch: you may not tack ship','you may not set the royals']
plan=[('X',r.choice(W)) for _ in range(r.randint(2,5))]+[('O',r.choice(['heave the log','you may tack ship','tell the officer of the watch to set the royals'])) for _ in range(r.randint(0,2))]
r.shuffle(plan)
if r.random()<.85: plan.insert(r.randint(0,len(plan)),('O',f'send the boat to the X with {me.name}'))
for who,t in plan: w.follow('X' if who=='X' else 'the ship'); say(t)
if any('boat' in t for _,t in plan) and r.random()<.6: until(lambda:str(me.hull)==str(x.id) and not away()); w.follow('X'); say(r.choice(W))
exec(tail)
