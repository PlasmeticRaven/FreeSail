"""The merchant brig's long-boat astern and the jolly boat home from an errand: the one record names the jolly boat. Cut adrift, lost in tow, hoisted in, sailed on. two-boats.py K"""
import sys; A=sys.argv[:]; s=open(A[1]+'/reached.py').read().split("if 'new'")[0]; sys.argv=[A[0],A[1],'x']; exec(s)
w0=brig(); go(w0,['veer the boat astern','send the boat to the Juno with the mate']); w0.run(1500); print('home',show(w0)); c=lambda: replay.trial_copy(w0,raising=True)
for o in (['cut the boat adrift','hoist in the boat','the boat','send the boat ashore'],['cut the long-boat adrift','hoist in the boat','cut the long-boat adrift'],['send the boat ashore'],['go to the boat','come alongside','hoist in the boat'],['lay out the kedge to the north']):
    w=c(); print('==',o); go(w,o)
w=c(); print('== the boat swamped, by the owner\'s order'); W(w,'aboard: the boat swamped'); print('  ',show(w)); go(w,['the boat','hoist in the boat','go to the boat'])
