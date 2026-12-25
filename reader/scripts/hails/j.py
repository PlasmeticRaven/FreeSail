from lib import *
P=print
src2=Path(__file__).with_name('i.py').read_text().split("P('== the floor")[0].split("P=print\n",1)[1]; exec(src2)
P('== the player\'s own words to a director mid-turn (the older road, for comparison)')
w=load(ck); dh=lateboss(w); w.run(2); dh.deliver(Reply()); D.player_word(w,"look about you"); w.run(2); k=len(data(dh))
D.player_word(w,"word one"); w.run(5); D.player_word(w,"word two"); w.run(5); dh.deliver(sb('a watch')); w.run(2)
for t in data(dh)[k:]: P('    turn',t['tick'],t.get('reason'),'| word',[m for m in('word one','word two') if m in str(t.get('word'))],[a for a in t if a not in('log','situation')][:12])
