import sys,os; sys.path.insert(0,'tools'); import windows_tests as W
keep=set(open(sys.argv[1]).read().split()); made=W.jobs_of
W.jobs_of=lambda t,l:[j for j in made(t,l) if j.what in keep]
sys.exit(W.main(sys.argv[2:]))
