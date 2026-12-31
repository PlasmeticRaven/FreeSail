import sys, os, ctypes, gc, pickle, numpy as np
D = '/KIT/sight'; what = sys.argv[1]; cg = ctypes.CDLL(D+'/cg.so')
os.chdir(D+'/../apply'); sys.path[:0] = [os.getcwd(), '/home/user/wt-kit/kit/pace', D]
if what == 'today':
    import scene; w = scene.build('convoy'); V = w.vessels; v = next(x for x in V.vessels if getattr(x, 'brain', None) is not None)
    f = lambda: [V.strangers_of(w, v, set()) for _ in range(50)]; n = 400
else:
    from walk import Sight; from freesail.world.chart import load_chart
    L = next(x for x in load_chart('channel-west').heights if x.key == '2'); g = np.load(D+'/g.npz'); S = Sight(None, [(40, g['a']), (5, g['b'])], lambda r, c: L.value(165600+r, 207600+c))
    ls = [((a-48)*1200, (b+7)*1200, (c-48)*1200, (d+7)*1200, x) for a,b,c,d,x in pickle.load(open(D+'/p.pkl','rb'))[what]]
    f = lambda: [S.hides(*l, 35.9, 35.9) for l in ls]; n = len(ls)
f(); gc.collect(); gc.disable(); cg.cg_on(); f(); cg.cg_off(); cg.cg_dump(); print('N', n)
