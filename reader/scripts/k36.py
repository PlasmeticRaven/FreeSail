"""Plants for package 152's mended last_line. Run in a scratch worktree. usage: k36.py <new|old> <plant> [patience]"""
import sys,subprocess,pathlib,re
which,plant=sys.argv[1:3]; pat=sys.argv[3] if len(sys.argv)>3 else "3"
P=pathlib.Path("tools/door_probe.py"); T=pathlib.Path("tests/test_door_probe.py")
subprocess.run(["git","checkout","-q","d046eeee","--",str(P),str(T)],check=True)
if which=="old": T.write_text(subprocess.run(["git","show","6f30f8a4:tests/test_door_probe.py"],capture_output=True,text=True,check=True).stdout)
W='f.write(f"{LAST}{self.so_far()}\\n")'
R={"none":W,"no line":"pass","wrong start":'f.write(f"THUS FAR: {self.so_far()}\\n")',"wrong words":'f.write(f"{LAST}nothing yet\\n")',"no newline":'f.write(f"{LAST}{self.so_far()}")',"an event after it":W+'; f.write("{\\"event\\": \\"stray\\"}\\n")',"not after end":W+' if event != "end" else None',"not after woken":W+' if event != "woken" else None',"late by 0.3 s":'f.flush(); time.sleep(0.3); '+W}
s=P.read_text(); assert s.count(W)==1; P.write_text(s.replace(W,R[plant]))
t=T.read_text(); T.write_text(re.sub(r"PATIENCE_S = 60","PATIENCE_S = "+pat,t))
o=subprocess.run([sys.executable,"-m","pytest","-n","2","-p","no:cacheprovider",str(T)],capture_output=True,text=True).stdout
print(f"{which:4}{plant:18}",[l for l in o.splitlines() if re.search(r"\d+ (passed|failed)",l)][-1],"|",sorted({re.sub(r".*::test_|\[.*| - .*","",l)[:44] for l in o.splitlines() if l.startswith("FAILED")}) if which=="new" else "",flush=True)
subprocess.run(["git","checkout","-q","d046eeee","--",str(P),str(T)],check=True)
