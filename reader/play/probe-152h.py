import sys; d0=sys.argv[1]; sys.argv=['x','none',d0]
exec(open('probe-152c.py').read().replace("part,d=sys.argv[1],sys.argv[2]","d=sys.argv[2];part='none'").replace("sys.argv=['x','none',d]",""))
for x in ('tell the officer: shorten sail','tell the officer: set the royals'):
    b=opened(); say(b,x); print(state(b.h)); b.sit(); print(b.held()); line(b)
