import subprocess,sys
T='tools/windows_tests.py'; Y='.github/workflows/whole-suite.yml'
M=[(T,'return self.finished and not self.failed and self.passed > 0','return not self.failed'),
(T,'short = scrub(short_result(version, whole, done, timed, minutes))','short = short_result(version, whole, done, timed, minutes)'),
(T,'if not (own / MARK).is_file():','if False:'),
(T,'|\\.\\.", name)','", name)'),
(T,'"--no-write-fetch-head", ',''),
(T,'env.update({name: str(tmp) for name in ("TMP", "TEMP", "TMPDIR")})','pass'),
(T,'subprocess.run(["taskkill"','subprocess.run(["taskkil"'),
(T,'_end(going)\n','pass\n'),
(T,'say(scrub(f"Testing {version}."))','say(f"Testing {version}.")'),
(T,'if code == 1 and not out.failed:','if False:'),
(Y,"|| inputs.windows && !inputs.linux) && fromJSON","|| inputs.windows) && fromJSON"),
(Y,"if: github.event_name != 'schedule' && inputs.linux","if: github.event_name != 'schedule'"),
(Y,'41 2 * * *','41 2 * * 6'),
(Y,"&& !inputs.linux && '-windows'","&& inputs.linux && '-windows'")]
for f,a,b in M:
    s=open(f).read(); assert a in s,a
    open(f,'w').write(s.replace(a,b,1))
    r=subprocess.run([S:=sys.executable,'-m','pytest','-q','-o','addopts=','-p','no:cacheprovider','tests/test_windows_tests.py','tests/test_workflows.py'],capture_output=True,text=True,timeout=120)
    open(f,'w').write(s); print('CAUGHT ' if r.returncode else 'PASSED ',a[:70],'|',r.stdout.strip().splitlines()[-1][:60])
