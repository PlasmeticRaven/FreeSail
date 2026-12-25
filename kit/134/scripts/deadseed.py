"""Tests that take a seed and do not sail by it: a function with a parameter (or a parametrize name) 'seed'
that is never read in its body, or read only to be written to an attribute of another object. Reads only."""
import ast, sys, pathlib
root=pathlib.Path(sys.argv[1])
for f in sorted(root.glob("tests/**/*.py")):
    t=ast.parse(f.read_text(encoding="utf-8"))
    for fn in ast.walk(t):
        if not isinstance(fn,(ast.FunctionDef,ast.AsyncFunctionDef)): continue
        a=fn.args; names=[x.arg for x in a.posonlyargs+a.args+a.kwonlyargs if "seed" in x.arg]
        for n in names:
            uses=[x for x in ast.walk(fn) if isinstance(x,ast.Name) and x.id==n and isinstance(x.ctx,ast.Load)]
            if not uses: print(f"UNUSED {f.relative_to(root)}:{fn.lineno} {fn.name}({n})")
            for st in ast.walk(fn):
                if isinstance(st,ast.Assign) and isinstance(st.targets[0],ast.Attribute) and isinstance(st.value,ast.Name) and st.value.id==n:
                    print(f"ATTR   {f.relative_to(root)}:{st.lineno} {fn.name}: {ast.unparse(st)}")
    for st in ast.walk(t):
        if isinstance(st,ast.Assign) and isinstance(st.targets[0],ast.Attribute) and "seed" in st.targets[0].attr:
            print(f"SET    {f.relative_to(root)}:{st.lineno} {ast.unparse(st)}")
        if isinstance(st,ast.Assign) and isinstance(st.targets[0],ast.Subscript) and "seed" in ast.unparse(st.targets[0].slice):
            print(f"KEY    {f.relative_to(root)}:{st.lineno} {ast.unparse(st)[:140]}")
