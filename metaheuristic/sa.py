"""Simulated annealing multiobjetivo: varios vectores de pesos aleatorios, enfriamiento geometrico,
movimientos 2-opt / swap / insercion, y archivo de Pareto global (semilla aleatoria reproducible)."""
import math, random
from common.pareto import Archive
INF = float("inf")

def solve(g, seed=0, n_weights=12, iters=2500, init=None):
    rng = random.Random(seed)
    arch = Archive()
    base = list(range(1, g.n+1)); starts = []
    fallback = [t for _, t in init.items] if init and init.items else []
    ref = None
    for _ in range(3000):                      # arranque aleatorio (independiente de la heuristica geometrica)
        rng.shuffle(base); o = g.evaluate(base)
        if o: ref = o; break
    if ref is None and fallback: ref = g.evaluate(fallback[0])
    scale = [max(x, 1.0) for x in ref]
    for k in range(n_weights):
        w = [rng.random()+0.05 for _ in range(3)]; s = sum(w); w = [x/s for x in w]
        f = lambda o: sum(a*b/c for a, b, c in zip(w, o, scale))
        cur = None
        for _ in range(3000):
            rng.shuffle(base)
            if g.evaluate(base): cur = list(base); break
        if cur is None: cur = list(fallback[k % len(fallback)])
        co = g.evaluate(cur); cf = f(co); arch.add(co, cur)
        T0, Tf = 0.05, 0.0005; alpha = (Tf/T0)**(1/iters); T = T0
        for _ in range(iters):
            c = list(cur); a, b = sorted(rng.sample(range(len(c)), 2)) if len(c) > 1 else (0, 0)
            m = rng.random()
            if m < 0.5: c[a:b+1] = c[a:b+1][::-1]
            elif m < 0.8: c[a], c[b] = c[b], c[a]
            else: c.insert(b, c.pop(a))
            o = g.evaluate(c)
            if o is not None:
                fo = f(o)
                if fo < cf or rng.random() < math.exp((cf-fo)/T):
                    cur, co, cf = c, o, fo; arch.add(o, c)
            T *= alpha
    return arch
