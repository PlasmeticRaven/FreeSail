"""What she has set and what is in hand or waits, minute by minute, with who is on deck: lip_q.py (as lip.py's arguments), FROM as its last."""
import sys,os; sys.path.insert(0,os.getcwd())
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lip.py')).read()
src=src.replace("        for e in L[n:]: print(","        R=w.ship.extra['evolutions'] if 'evolutions' in w.ship.extra else w.evolutions; print('   set:', [s.id for s in w.ship.sails.values() if s.is_set]); print('   work:', [(i.inst_id, i.subject_id.split('.')[-3:] if i.subject_id else '', 'waits' if i.waiting else 'held' if i.paused else 'hands %s' % (i.assignment.got if i.assignment else None), i.waiting_for) for i in sorted(R.instances, key=lambda i: i.order)]); print('   on deck', len(R._on_deck(R._crew(w.ship))))\n        for e in L[n:]: print(")
exec(src)
