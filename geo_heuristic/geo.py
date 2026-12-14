"""Heuristica geometrica: vecino mas cercano sobre el grafo de visibilidad (tests de interseccion del Tema 7)
con ponderaciones de objetivos + mejora 2-opt/swap. Genera caminos factibles rapidos."""
import random, time
from common.pareto import Archive
INF = float("inf")

def weighted_nn(g, w, rng, noise=0.0):
    cur, left, tour, bat = 0, set(range(1, g.n+1)), [], 0.0
    while left:
        best, bs = None, INF
        for j in left:
            s = g.step(cur, j, bat)
            if s is None: continue
            cost = w[0]*s[0] + w[1]*s[1] + w[2]*s[2]*30
            cost *= 1 + noise*rng.random()
            if cost < bs: best, bs = j, cost
        if best is None: return None
        bat = g.step(cur, best, bat)[3]; tour.append(best); left.discard(best); cur = best
    return tour

def local_search(g, tour, w, scale):
    f = lambda t: (lambda o: INF if o is None else sum(a*b/s for a, b, s in zip(w, o, scale)))(g.evaluate(t))
    best, bf = tour, f(tour); improved = True
    while improved:
        improved = False
        for i in range(len(best)-1):
            for j in range(i+1, len(best)):
                cand = best[:i] + best[i:j+1][::-1] + best[j+1:]
                fc = f(cand)
                if fc < bf - 1e-9: best, bf, improved = cand, fc, True
    return best

def solve(g, seed=0, n_weights=15):
    rng = random.Random(seed)
    arch = Archive()
    weights = [(1, 0, 0), (0, 1, 0), (1, 1, 0), (1, 1, 1)] + [tuple(rng.random() for _ in range(3)) for _ in range(n_weights)]
    ref = None
    for k, w in enumerate(weights):
        for rep in range(3):
            t = weighted_nn(g, w, rng, noise=0.0 if rep == 0 else 0.3)
            for _ in range(200):               # reparacion: reintentos con ruido si el NN queda atrapado
                if t is not None: break
                t = weighted_nn(g, w, rng, noise=1.0)
            if t is None: continue
            o = g.evaluate(t)
            if o is None: continue
            if ref is None: ref = o
            scale = [max(x, 1e-9) for x in ref]
            t = local_search(g, t, w, scale)
            o = g.evaluate(t)
            if o: arch.add(o, t)
    return arch
