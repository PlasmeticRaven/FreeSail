# Verdict 54: the new year's tests (f3aa3700f, tests alone)

**PASS. No must. One should, of one line, which need not hold it: every builder's check waits on this.**

Read: only the commit's own diff of `tests/` (two files, 17 lines in, 5 out), on the trunk's code at
e506f12db with the diff applied in a scratch tree. Python 3.11, 1 January 2027 UTC.

## What ran (OBSERVED)

- The two files whole, slow tests in, under today's date: **183 passed**, none failed, none skipped.
- The three changed tests with nothing planted and with each of twelve faults planted in the game, in
  their new form under today's date and in their old form with the clock set to 30 December 2026.

| Planted in the game | New | Old (30 Dec) |
|---|---|---|
| nothing | green | green |
| the refusal names no record | red | red |
| the refusal gives the date alone | red | red |
| the refusal gives the folder, not the file | red | red |
| the refusal names another day's file | **red** | green |
| records of one day put in the wrong order | **red** | green |
| the memory of the flag outranks consent | red | red |
| one word given every time | red | red |
| a word of a wrong shape, always | red | red |
| a word of a wrong shape, one in ten | red (below) | red |
| a word drawn from only twenty | **green** | red |
| the oldest record taken for the newest | green | green |
| an older yes with the drill outranks a newer no | green | green |

## The three changes

1. **The refusal names the record.** Protected, and better than before: the file's own name and its
   date are read from the one record there, so a wrong file is now seen. No calendar in it.
2. **The memory of the flag.** What it asserts is untouched, and it is red when the memory outranks
   consent. The date was only its setting-up: the yes with a drill must be the newest record. It is so
   now by the date of the latest and the order of writing, on any day, also if midnight falls within
   the test. Two faults you named are not seen by it, **and were not seen by the old form either**:
   - the oldest record taken for the newest: `tests/test_consent.py` catches that (2 red);
   - an older yes with the drill outranking a newer no: `tests/test_consent.py` does not catch it
     (32 passed). I did not finish `test_kept_seat.py` and `test_officer.py` whole with it planted
     (out of time), so I do not say that nothing does. It is not this diff's; see the note below.
3. **The seating's word.** The claim of chance is gone and the shape is held for all 200. One thing
   was given up with it: see the should.

**SHOULD (one line).** The old test was also the only thing that saw the store of words shrink: with
words drawn from twenty the new one is green. The game's own text rests on the number ("about three
and a half million, and one try at each"). Least mend: `len(set(words)) > 190` in place of `> 1`. By
reckoning, ten repeats in 200 draws of three and a half million do not happen in the life of the
project, so it is no claim of chance in practice. It may come after the merge.

*The rare wrong shape:* in that run the new form stopped in its setting-up, which met a wrong word
first. So I ran its two lines by themselves, 300 times over: red 300 of 300 with the rare wrong shape,
green 300 of 300 with the game's own words. With `> 190` they are also green 300 of 300 with the
game's words, and red 300 of 300 with the store of twenty.

**Note, not this diff's:** a test that writes a yes with its drill, then a newer no for the same
model, and asks for the no. `consent.check` is right today; I found no test in `test_consent.py` that
would see it go wrong in that way.

## A third that turns with the calendar?

None found. READ: every year 2026 or 2027 in the code of `tests/` and `tools/`, every record written
by hand, and every place where the tests, the tools or the game ask the real date.

- Every other hand-written record is dated 26 December 2026 or earlier, so it was already past.
- Tests that assert a year set their own day (`TODAY` in `test_consent.py` and `test_officer.py`,
  `test_knowledge.py`) or read a fixed text.
- The tools' real dates are stamps of a build or a folder's name.

OBSERVED: the three changed tests are green (6 passed each time) with the clock set to noon on 30 June
2026, 31 December 2027 and 29 February 2028, and to eight seconds before midnight on 30 June 2027 (I
did not look which second of the run met midnight). A wider run of eighteen files that touch consent
and the doors, with the clock at 29 February 2028, was at 43% with nothing red when I wrote this. I
say more only if it turns red.

**EDGE:** one brief's word differing from the next, and a "wrong word" written by hand, are chances of
one in three and a half million. They hold nothing.

## The hash that merges: 561d60071dc656fc880f29cef72e9627477ce8af, PASS

Checked: its diff is the same as f3aa3700f's (one patch-id for both, 714b9d4989abd80d); it changes only
the two test files; both files at it are byte for byte the ones I ran. Its only parent is the trunk's
acef3aefd, and the trunk's game, tests, tools and client have not changed from that commit to 8f8a5b2be.
So what ran above ran on the very tree that merges, but for the lead's own pages.

## Not checked

The commits beneath f3aa3700f; the whole suite; Windows. No real command-line agent program, model or
outside service was started or called.

## Probes

The plants:

```python
import subprocess, shutil, re, sys, time, datetime as dt
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=Path("<scratch>"); C="freesail/agents/consent.py"; K="freesail/agents/kept.py"; R="freesail/agents/remote.py"
CH='    return found[-1] if found else None\n'
N3="a_no_on_record_is_refused_in_words or the_memory_of_the_flag or the_word_is_the_briefs_last_line"
W='    return f"{first} {second} {100 + secrets.randbelow(900)}"'
WH='    where = f"({_rel(record.path)}, {record.date})" if record.path else f"({record.date})"'
P={"nothing planted":[],
"1a the refusal names no record":[(C,WH,'    where = ""')],
"1b the refusal gives the date alone":[(C,WH,'    where = f"({record.date})"')],
"1c the refusal gives the folder, not the file":[(C,WH,'    where = f"({_rel(record.path.parent)}, {record.date})"')],
"1d the refusal names a file of another day":[(C,WH,'    where = f"(consent/2026-01-01-other.md, 2026-01-01)"')],
"2a the oldest record is taken for the newest":[(C,CH,'    return found[0] if found else None\n')],
"2b a yes with the drill outranks a newer no or leaving":[(C,CH,'    return next((r for r in reversed(found) if r.drilled), found[-1] if found else None)\n')],
"2c records of one day in the wrong order":[(C,"out.sort(key=lambda r: (r.date, _seq(r)))","out.sort(key=lambda r: (r.date, -_seq(r)))")],
"2d the memory of the flag outranks consent":[(R,"        return not kind and record is not None and record.proceeds\n","        return seat.asked_again or (not kind and record is not None and record.proceeds)\n")],
"3a a word of a wrong shape, always":[(K,W,W.replace("100 + secrets.randbelow(900)","secrets.randbelow(100)"))],
"3b a wrong shape one in ten":[(K,W,W.replace("100 + secrets.randbelow(900)","10 + secrets.randbelow(900)"))],
"3c one word always":[(K,W,'    return "amber apple 100"')],
"3d a word of twenty, drawn":[(K,W,'    return f"amber apple {100 + secrets.randbelow(20)}"')]}
def one(t,out,shift,k):
    L=["env"]+([f"LD_PRELOAD={S}/shim.so",f"SHIFT_S={shift}"] if shift else [])
    cmd=["bash",str(S/"safe.sh"),*L,f"PYTHONPATH={t}","timeout","250",str(S/"venv311/bin/python"),"-m","pytest","-p","no:cacheprovider","-p","no:xdist","-o","addopts=","--slow","-q","tests/test_agent_api.py","tests/test_kept_seat.py","-k",k]
    o=subprocess.run(cmd,cwd=t,capture_output=True,text=True).stdout; (S/"o26"/out).write_text(o)
    return ([l for l in o.splitlines() if ' passed' in l or ' failed' in l or ' error' in l][-1:] or ['?'])[0], sorted(set(x[:90] for x in re.findall(r'^FAILED .*?::(\S+)',o,re.M)))
def go(j):
    i,(n,es)=j; t=S/"copies"/f"q{i}"; shutil.copytree(S/"t",t,ignore=shutil.ignore_patterns(".git"))
    for f,a,b in es:
        s=(t/f).read_text(); assert s.count(a)==1,(n,s.count(a),a); (t/f).write_text(s.replace(a,b))
    new=one(t,f"p60-{i}n",0,N3)
    for f in ("test_agent_api","test_kept_seat"): shutil.copy(S/"oldt"/f"{f}.py",t/"tests"/f"{f}.py")
    old=one(t,f"p60-{i}o",int(dt.datetime(2026,12,30,12,tzinfo=dt.timezone.utc).timestamp()-time.time()),N3)
    shutil.rmtree(t); return f"{n}\n   NEW {new}\n   OLD at 30 Dec {old}"
shutil.rmtree(S/"copies",ignore_errors=True); (S/"copies").mkdir()
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(go,enumerate(P.items())): print(r,flush=True)
```

The shifted clock (preloaded; `SHIFT_S` is the seconds added to the real time):

```c
#define _GNU_SOURCE
#include <time.h>
#include <sys/time.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/syscall.h>
static long off(void){char*e=getenv("SHIFT_S");return e?atol(e):0;}
int clock_gettime(clockid_t c, struct timespec*t){int r=syscall(SYS_clock_gettime,c,t);if(!r&&(c==CLOCK_REALTIME||c==CLOCK_REALTIME_COARSE))t->tv_sec+=off();return r;}
int gettimeofday(struct timeval*v,void*z){struct timespec t;clock_gettime(CLOCK_REALTIME,&t);v->tv_sec=t.tv_sec;v->tv_usec=t.tv_nsec/1000;return 0;}
time_t time(time_t*p){struct timespec t;clock_gettime(CLOCK_REALTIME,&t);if(p)*p=t.tv_sec;return t.tv_sec;}
```
