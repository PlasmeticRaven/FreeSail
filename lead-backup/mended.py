"""mended.py: mark faults MENDED in docs/dev/FaultIndex.md where the hash given is under HEAD.
usage: python mended.py <repo> "N:hash:label" ...   (label = which merge)"""
import subprocess, sys
repo = sys.argv[1]; p = repo + '/docs/dev/FaultIndex.md'
s = open(p, encoding='utf-8').read(); L = s.split('\n')
cols = ['8b', '8c', '8d', 'beside the gates', 'later', 'none given']
def row(name):
    j = [k for k, l in enumerate(L) if l.startswith(f'| {name} |')]; assert len(j) == 1, name; return j[0]
def cells(k): return [c.strip() for c in L[k].strip().strip('|').split('|')]
def setcells(k, c): L[k] = '| ' + ' | '.join(c) + ' |'
def bump(name, gate, d):
    k = row(name); c = cells(k); i = 1 + cols.index(gate)
    c[i] = str(int(c[i] or 0) + d) if (int(c[i] or 0) + d) else ''
    c[7] = str(int(c[7]) + d); setcells(k, c)
done = []
for a in sys.argv[2:]:
    n, h, label = a.split(':', 2)
    r = subprocess.run(['git', '-C', repo, 'merge-base', '--is-ancestor', h, 'HEAD'])
    if r.returncode: print('NOT UNDER HEAD, left:', n, h); continue
    j = [k for k, l in enumerate(L) if l.startswith(f'| {n} |')]; assert len(j) == 1, n
    parts = L[j[0]].split(' | ')
    state = parts[2]; gate = parts[4].strip()
    if state.startswith('MENDED'): print('already:', n); continue
    old = 'OPEN' if state.startswith('OPEN') else 'IN HAND' if state.startswith('IN HAND') else None
    assert old, (n, state); assert gate in cols, (n, gate)
    parts[2] = f'MENDED: {h[:8]}, merged ({label})'
    L[j[0]] = ' | '.join(parts)
    bump(old, gate, -1); bump('MENDED', gate, +1); done.append(n)
open(p, 'w', encoding='utf-8').write('\n'.join(L))
print('marked:', ' '.join(done))
for nme in ('OPEN', 'IN HAND', 'MENDED', '**All**'): print(L[row(nme)])
