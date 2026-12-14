"""Backtracking / Branch-and-Bound multiobjetivo con poda guiada por cotas y archivo de Pareto.
Cota inferior de un nodo parcial: coste acumulado + sum(min arista saliente de cada nodo pendiente) en d y r.
Se poda si el archivo contiene una solucion que domina debilmente la cota. Anytime con limite de tiempo."""
import time
from common.pareto import Archive
INF = float("inf")

def solve(g, time_limit=5.0, init=None):
    arch = Archive()
    if init:
        for o, t in init.items: arch.add(o, t)
    t0 = time.time(); n = g.n
    stats = {"nodes": 0, "pruned": 0, "complete": True}
    visited = [False]*(n+1)
    minD, minR = g.min_out_D, g.min_out_R
    def rec(cur, path, d, r, k, bat, remD, remR):
        if time.time() - t0 > time_limit:
            stats["complete"] = False; return
        stats["nodes"] += 1
        if len(path) == n:
            s = g.step(cur, 0, bat)
            if s: arch.add((d+s[0], r+s[1], k+s[2]), path)
            return
        # cota: cada nodo pendiente y el actual deben tener una arista saliente
        lb = (d + remD + minD[cur], r + remR + minR[cur], k)
        if arch.weakly_dominated(lb):
            stats["pruned"] += 1; return
        cands = []
        for j in range(1, n+1):
            if not visited[j]:
                s = g.step(cur, j, bat)
                if s: cands.append((s[0] + 0.5*s[1], j, s))
        cands.sort()
        for _, j, s in cands:
            visited[j] = True; path.append(j)
            rec(j, path, d+s[0], r+s[1], k+s[2], s[3], remD - minD[j], remR - minR[j])
            path.pop(); visited[j] = False
            if not stats["complete"] and time.time() - t0 > time_limit: return
    rec(0, [], 0, 0, 0, 0.0, sum(minD[1:]), sum(minR[1:]))
    return arch, stats
