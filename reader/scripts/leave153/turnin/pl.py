import subprocess,os,sys
S=os.environ['S']; os.chdir(S+'/pkP'); N='freesail/world/needs.py'; RP='freesail/world/reports.py'; M='freesail/world/movement.py'; PE='freesail/world/people.py'; H='freesail/agents/harness.py'
P=[('control',[]),
('turn_in gives nothing',[(N,"            deck = self._to_his_berth(p)","            p.where = self._berth(p)")]),
('sleep_below gives nothing',[(N,"            return self._to_his_berth(p)","            p.where = self._berth(p)\n            return ''")]),
('the line says it though nobody is seated',[(N,'return "" if deck == THE_OFFICERS_DECK else f"; {deck}"','return f"; {deck}"')]),
('given, and the line silent',[(N,'return "" if deck == THE_OFFICERS_DECK else f"; {deck}"','return ""')]),
('a visitor or any man turning in gives it',[(N,"        if not _is_her_captain(self.world, p):\n            return \"\"\n","")]),
('turning in from below gives it too',[(N,"        if aboard and not PLACES.get(where, PLACES[\"deck\"]).below:\n            deck","        if aboard:\n            deck")]),
('the model line drops the deck',[(H,"asleep until called{deck}.","asleep until called.")]),
('given twice: an officer who has it is given it again',[(RP,"if not seated or any(getattr(h.agent, \"deck\", False) for h in seated.values()):","if not seated:")]),
]
for name,eds in P:
    subprocess.run(['git','checkout','-q','.'],check=True)
    for f,a,b in eds:
        s=open(f).read(); assert s.count(a)==1,(name,s.count(a)); open(f,'w').write(s.replace(a,b))
    r=subprocess.run([S+'/venv/bin/python','-m','pytest','-q','--slow','-n','3','-p','no:cacheprovider','tests/test_captains_leave_153.py'],capture_output=True,text=True)
    bad=sorted({l.split(' - ')[0][7:] for l in r.stdout.splitlines() if l.startswith('FAILED')}); print('##',name,'|',len(bad),'red'); [print('    ',b.split('::')[1][:130]) for b in bad]; sys.stdout.flush()
subprocess.run(['git','checkout','-q','.'])
