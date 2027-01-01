S=SCRATCH; cd $S
P=falmouth,plymouth,marseille,ferrol,portsmouth
timeout 3000 v311b/bin/python sw34.py p1 out34/fig-base.json $P ways:under > out34/fig-base.log 2>&1
ls_() { for n in PILOT_CONN_AT_MARK_M PILOT_CASTING_M PILOT_STRIKES_M PILOT_LOOKS_OUT_NM PILOT_LEAVE_AGAINST_KN PILOT_LEAVE_AGAINST_FREE_KN PILOT_NO_WAY_KN PILOT_STEERS_KN PILOT_BOX_OFF_S; do echo $n=0.8; echo $n=1.2; done; }
ls_ | xargs -P 2 -I{} sh -c 'timeout 3000 v311b/bin/python sw34.py p1 out34/fig-{}.json '$P' {} ways:under > out34/fig-{}.log 2>&1'
touch out34/fig.done
