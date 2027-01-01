"""A player weighs and shapes a course, impatient. impatient.py KP PORT WIND HOUR : every pattern in one port and wind; each an hour and a quarter. Nothing of the game's is touched."""
import sys; KP=sys.argv[1]; exec(open(KP+'/round.py').read().split("if __name__=='__main__':")[0]); port,wind,hour=sys.argv[2],float(sys.argv[3]),sys.argv[4]
AT=dict(falmouth=('50 09.79 N 5 02.07 W','SE by S','SSE','S by E'),plymouth=('50 20.52 N 4 08.9 W','S by E','S','SSW'),brest=('48 20.5 N 4 29 W','W','W by N','WSW'),portsmouth=('50 45.9 N 1 07.5 W','SE by E','ESE','SE')); pos,C,C2,C3=AT[port]; NAT['portsmouth']='britain'
PAT={'twice':['get under way','@weighed','+120',f'steer {C}','+60',f'steer {C}'],'thrice':['get under way','+60',f'steer {C}','+120',f'steer {C}','@weighed',f'steer {C}'],'changes his mind':['get under way','@weighed','+120',f'steer {C}','+45',f'steer {C2}','+45',f'steer {C3}'],
'to and fro':['get under way','@weighed','+120',f'steer {C}','+60','steer N','+60',f'steer {C}'],'then tack':['get under way','@weighed','+120',f'steer {C}','+60','tack ship'],'then wear':['get under way','@weighed','+120',f'steer {C}','+60','wear ship'],
'in stays':['get under way','@weighed','+600','tack ship','+40',f'steer {C}','+60',f'steer {C}'],'box and steer':['get under way','@weighed','+120',f'steer {C}','+60','box her off','+60',f'steer {C}'],'loose and go':['set the topsails','weigh anchor','+120',f'steer {C}','@weighed',f'steer {C}','+60','trim sails',f'steer {C}']}
import hashlib
for name,P in PAT.items():
    w=world(port,wind,wind,'',pos=pos,heading=wind,orders=('let go the best bower',),speed=0,start=f'1805-06-14T{hour}:00'); w.run(900); t0=w.clock.tick
    for x in P:
        if x[0]=='+': w.run(int(x[1:]))
        elif x=='@weighed':
            for _ in range(240):
                if not w.at_anchor: break
                w.run(15)
        else: w.submit(x)
    for k in range(75):
        if aground(w): break
        w.run(60)
    L=[e for e in w.log if e.tick>t0]; wore=sum(e.kind=='ship.wore' for e in L); tack=sum(e.kind in('ship.tacked','ship.went_about') for e in L); let=[e.text for e in L if 'is not wanted' in e.text]
    print(f"{port} {wind:.0f} {hour} | {name:16} | {'AGROUND '+str((w.clock.tick-t0)//60) if aground(w) else 'anchor' if w.at_anchor else 'afloat'} | head {w.ship.heading*57.2958%360:.0f} {w.ship.dyn.u*1.944:.1f}kn {format_position(w.position)} water {depth(w)} | wore {wore} tacked {tack} | let go {let} | {w.log.digest()[:8]}",flush=True)
    import os as _o
    if len(sys.argv)>5: open(f"{sys.argv[5]}/{port}-{wind:.0f}-{hour}-{name.replace(' ','_')}","w").write('\n'.join(f'{e.tick} {e.kind} {e.text}' for e in L))
