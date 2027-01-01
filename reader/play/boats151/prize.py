"""A prize's crew by the men in her: taken, hands lent her, hands called home, hers asked for, then taken command of: what may she lend. prize.py K"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],'/tmp','none']; src=open(A[1]+'/boat-alone.py').read().split("if __name__")[0]; exec(src)
w,j=scene(nation='france',company=False,alone=True); W(w,'ship "Juno": a prize of the Amazon'); w.run(120); census(w,'taken')
def words(): print('   the prize:',[w.submit(o).text[:330] for o in ('the prize','the prizes')])
words()
for o in ('send the boat to the Juno with ten hands','send the boat to the Juno for five of our hands','send the boat to the Juno for her hands','send the boat to the Juno for her people','send the boat to the Juno for our hands'):
    say(w,o); home(w); census(w,'then'); words()
say(w,'send the boat to the Juno with twenty hands'); home(w); census(w,'twenty back'); words()
say(w,'send the boat to the Juno with Mr Pascoe'); home(w)
print(W(w,f'command: a new command for {me(w).name}: the frigate "Juno" at Torbay').text[:200]); say(w,'go to the launch'); say(w,'come alongside the Juno'); w.run(400); say(w,'take command of her'); w.run(60); print('  ',at(w)); census(w,'in command of the prize'); say(w,'send the boat to the Raven with five hands'); say(w,'the people'); say(w,'send the boat to the Amazon with her hands'); home(w); census(w,'sent home'); news(w,w.clock.tick-4000,12)
