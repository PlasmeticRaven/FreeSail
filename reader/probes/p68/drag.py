"""V67: a ship that drags, one that weighs, one on a kedge, and a boat beside one at anchor, with a stated current and without. from a tree's root."""
import sys; L=sys.argv[1]; exec(open(L+'/scene.py').read())
def go(cur,wind,after=(),orders=("let go the best bower",)):
    w=sea(cur,(),pos='50 09.1 N 5 02.2 W',cap=0,orders=orders,wind=wind); w.run(600); a=w.first_hull.position
    for o in after:
        t=w.submit(o); print("      ",o,"|",t.text[:110]); w.run(600)
    w.run(1800); b=w.first_hull.position; e=a.offset_to(b); m=w.own.position.offset_to(b)
    return f"{e[0]:.0f} E {e[1]:.0f} N m, anchored {w.first_hull.at_anchor}, own off {m[0]:.0f},{m[1]:.0f}", [x.text[:120] for x in w.first_hull.log if x.kind.startswith(('anchor','ship.a'))][-3:]
for name,wind,after in (("a gale on short scope",(270,45),()),("weighs",(270,10),("weigh the anchor",)),("the launch lying by",(270,8),("go to the launch",))):
    for cur in (None,(2.0,90.0)): print(name,cur,*go(cur,wind,after),flush=True)
