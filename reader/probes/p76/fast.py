"""V75: the page as the clock runs a minute to a snapshot through a wear: her road at each frame between. From a tree's root."""
import re; src=open("/tmp/claude-0/s/189813301343/scratchpad/p76/live.py").read()
src=src.split('    both("steady")')[0]+'''
    print(d.submit("wear ship").text[:40])
    for k in range(4):
        d.tick(60)
        for i in range(5):
            pg.wait_for_timeout(350); r=pg.evaluate("() => { const w=document.getElementById('ship-gl').__shipgl.last.view.water; const R=w.road; return [FreeSailApp.state.snapshot.tick, R.length, Math.round(w.end), R.slice(1).every((p,i)=>i==0||Math.hypot(p[0]-R[i][0],p[1]-R[i][1])<12), R[10]&&R[10].slice(0,2).map(Math.round), R[40]&&R[40].slice(0,2).map(Math.round), Math.min(...R.slice(1).map(p=>p[4]))>=-0.01]; }"); print(r)
    print(errs); pg.close(); b.close(); live.close()
'''
exec(compile(src,"fast","exec"),{"__file__":"/tmp/claude-0/s/189813301343/scratchpad/p76/live.py","__name__":"x"})
