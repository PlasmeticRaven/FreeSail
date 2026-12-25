import ast,glob,re
for f in sorted(glob.glob('tests/test_*.py')):
    s=open(f).read()
    for n in ast.parse(s).body:
        if isinstance(n,ast.FunctionDef) and n.name.startswith('test'):
            t=ast.get_source_segment(s,n)
            if re.search(r'shore|quay',t) and re.search(r"""["'](tell|say to|ask) """,t): print(f'{f}::{n.name}')
