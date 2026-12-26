import sys; sys.path.insert(0,'tools'); import windows_tests as W
from pathlib import PureWindowsPath as P
def T(h,u,tree,*ts):
    s=W.Scrubber([P(tree)],P(h),u)
    for t in ts: print(f"{u:10}",ascii(t),'->',ascii(s(s.test(t))))
H=r"C:\Users\Planted Name"
T(H,"planted name",H+r"\FreeSail","t.py::t[a_planted name_b]","t.py::t[PLANTED NAME2]",r"t.py::t[C:\\Users\\Planted Name\\x]","t.py::test_planted_name",r"t.py::t[C:/Users/PLANTE~1/x]","t.py::t[PlantedName]","tests/t.py (part 2 of 3), in t[xplanted namex]","t.py::t[Planted%20Name]","t.py::t[planted\\u0020name]")
J="C:\\Users\\Jos\xe9"
T(J,"Jos\xe9",J+r"\FreeSail",r"t.py::t[Jos\xe9]",r"t.py::t[a_Jos\xe9_b]",r"t.py::t[C:\\Users\\Jos\xe9\\x]",r"t.py::t[JOS\xc9]","t.py::t[Jose\u0301x]","t.py::t[Jos%C3%A9]",r"t.py::t[Jos\\xe9]","t.py::t[Jos\ufffd]")
T(r"D:\Data\Al","Al",r"D:\Games\FreeSail","t.py::t[al_x]","t.py::t[total-al1]","t.py::t[Alx]")
