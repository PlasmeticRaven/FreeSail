# the ships the 32 left at sea, sailed on to ten hours
import sys; S='SCRATCH'; s=open(S+'/br49.py').read()
s=s.replace("for nm,wd in (('S',180),('SW',225),('W',270),('NW',315)):","for nm,wd in (('S',180),('SW',225),('W',270),('NW',315)):\n        if f'{h:02d}{nm}' not in sys.argv[2].split(','): continue").replace('range(210)','range(600)').replace("/br-{t}","/on-{t}")
exec(s)
