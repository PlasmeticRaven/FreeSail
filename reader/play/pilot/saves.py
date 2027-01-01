"""Saves with the pilot at work. saves.py K OUT KIND(out|wait|in): plays, saves, and prints the digest an hour on, played straight through."""
import sys; K,O,kind=sys.argv[1:4]; exec(open(K+'/round.py').read().split("if __name__=='__main__':")[0].replace("at='1805-06-15T00:00'","at='1805-06-14T09:12'").replace("at='1805-06-15T02:00'","at='1805-06-14T09:15'")); from freesail.core import replay
def keep(w,name,on=3600): replay.save_to_file(w,f'{O}/{name}.json'); t=w.clock.tick; d=w.log.digest()[:20]; w.run(on); print(f'{name} saved tick {t} digest {d} | played on to {w.clock.tick} log {len(w.log)} digest {w.log.digest()[:20]} aground {aground(w)}')
if kind=='in':
    for p,wi in (('falmouth',225),('lisbon',300)):
        w=world(p,wi,wi,'',start='1805-06-14T08:00')
        for _ in range(1):
            come_in(w,p,0.25 if p=='falmouth' else .6)
        keep(w,'in-'+p)
else:
    w=world('falmouth',225,315 if kind=='out' else 180,'',start='1805-06-14T08:00'); come_in(w,'falmouth'); say(w,'come to an anchor'); until(w,lambda w:w.at_anchor,.5); w.run(1200); show(w); say(w,'let the pilot take her out'); w.run(900)
    if kind=='out': replay.save_to_file(w,f'{O}/weighing.json'); print('weighing saved',w.clock.tick,w.log.digest()[:20]); w.run(1200)
    keep(w,kind)
