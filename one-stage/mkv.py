import json,textwrap,sys
J="package 90's ships and package 135's step 9 joined for the gate of milestone 8a, sailed on the joined tree: "
W=lambda s,n=94: textwrap.wrap(J+s,n,break_on_hyphens=False)
P="0000000000000000"
v={
"stranger":{"digest":"13a84c7dcab42a71","why":W("the ships' day line for line, her colours hauled down at sunset (57697) added; and step 9's with the one wait at 69863 in the ships' words. cb2dfddcfabaffdc on the ships' side, ebef78a326bbf017 on step 9")},
"gale":{"digest":P,"why":W("step 9's day with the ships' words alone, the refusals of `shorten sail` and the three waits of the braces, 1752 lines; every other line and figure the same. 20aa9bf9a5c6b733 on the ships' side, 979460a9e738ace3 on step 9")},
"thick":{"digest":P,"why":W("step 9's day with the veer at 12918 in the ships' words; every other line and figure the same. a3e04f3c6228d31d on the ships' side, 874691eb314a7cdd on step 9")},
"schooner":{"digest":P,"why":W("step 9's day with the three waits (52201, 54001, 56720) and the veer (57323) in the ships' words; every other line and figure the same. 9fe33b6f0b5c5f79 on the ships' side, 2afa27d0cdd789c5 on step 9")},
"cruise":{"digest":"d6bf34f5296b8d4d","why":W("step 9's day with the wait at 115208 in the ships' words; every other line and figure the same. 13272069d20d01bd on the ships' side, a206011e25a47e32 on step 9")},
"merchant":{"digest":P,"why":W("step 9's day with its waits for hands and its two veers in the ships' words; every other line and figure the same. a21b864fecdc4cfd on the ships' side, 40348b766468916d on step 9")},
"intent":{"digest":P,"why":W("step 9's day with its waits for hands and its veer in the ships' words; every other line and figure the same. 1aa44ec619c3f289 on the ships' side, d34689afb67f3817 on step 9")},
"fake":{"digest":P,"why":W("step 9's day with the merchant passage's waits and veers in the ships' words, as GATE_5C_MERCHANT_DIGEST's; every other line and figure the same. 88a0a82aba8c2504 on the ships' side, 69f73c6972b4d7e9 on step 9")},
"gale_lines":{"n":1752,"why":W("1752, the ships' 1751 and the colours hauled down at sunset (57582)",98)},
"lee_lines":{"n":1593,"why":W("1593, the ships' 1592 and the colours hauled down at sunset (57651)",98)}}
json.dump(v,open(sys.argv[1],"w",encoding="utf-8"),indent=1,ensure_ascii=False)
