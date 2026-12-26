import subprocess,sys
T='tools/windows_tests.py'
M=[('|\\.\\.", name)','", name)'),
('["taskkill", "/T"','["taskkil", "/T"'),
('                self.stop()\n                pool','                pool'),
('say(scrub(f"Testing {scrub.within(version)}, on','say((f"Testing {version}, on'),
('return len(self.collected - self.answered)','return 0'),
('if end is None or code not in range(6):','if code not in range(6):'),
('done.unended.append(name)','done.died.append(name)'),
('items[:] = [i for i in items if i.nodeid not in done]','pass'),
('ran = runner.run(job, ended)','ran = runner.run(job)'),
('env["FREESAIL_SHARD"] = f"{job.part}/{job.parts}"','env["FREESAIL_SHARD"] = f"0/{job.parts}"'),
('[scrub.test(name) for name in','[name for name in'),
('            done.once.append(name)','            pass'),
('PYTHONS_OWN.get(name, "\\0") in why','name in PYTHONS_OWN'),
('    if asked:\n        _named(asked)','    if False:\n        _named(asked)'),
('    except Exception as wrong:','    except ZeroDivisionError as wrong:'),
('for part in range(parts)]','for part in range(max(1, parts - 1))]'),
('f"core.hooksPath={own / \'tmp\'}"','"core.quotePath=true"'),
('ended = take(job, ran)\n        if ran.died','ended = ended or take(job, ran)\n        if ran.died'),
]
for a,b in M:
    s=open(T).read()
    if a not in s: print('NOT THERE',a[:60]); continue
    open(T,'w').write(s.replace(a,b,1))
    try: r=subprocess.run([sys.executable,'-m','pytest','-q','-x','-o','addopts=','-p','no:cacheprovider','tests/test_windows_tests.py'],capture_output=True,text=True,timeout=300); c=r.returncode; l=r.stdout.strip().splitlines()[-1][:60]
    except subprocess.TimeoutExpired: c,l=9,'timed out'
    finally: open(T,'w').write(s)
    print('CAUGHT ' if c else 'PASSED ',a[:70].strip().replace('\n',' '),'|',l,flush=True)
print('END')
