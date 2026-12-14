"""Dominancia, frontera de Pareto, hipervolumen (3D exacto por cortes) y diversidad."""
import math

def dominates(a, b):
    return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))

class Archive:
    """Archivo de soluciones no dominadas: lista de (objetivos, tour)."""
    def __init__(self): self.items = []
    def add(self, obj, tour):
        for o, _ in self.items:
            if o == obj or dominates(o, obj): return False
        self.items = [(o, t) for o, t in self.items if not dominates(obj, o)]
        self.items.append((obj, list(tour)))
        return True
    def weakly_dominated(self, lb):
        return any(all(x <= y for x, y in zip(o, lb)) for o, _ in self.items)
    def front(self): return [o for o, _ in self.items]

def normalise(front, ideal, ref):
    return [tuple((v-i)/(r-i) if r > i else 0 for v, i, r in zip(p, ideal, ref)) for p in front]

def hv2d(points, ref=(1, 1)):
    pts = sorted(set(points)); hv = 0; best_y = ref[1]
    for x, y in pts:
        if y < best_y:
            hv += (ref[0]-x)*(best_y-y); best_y = y
    return hv

def hypervolume3(front, ref=(1, 1, 1)):
    """HV exacto 3D: objetivo 3 (recargas) es discreto; se corta por niveles."""
    pts = [p for p in front if all(a < b for a, b in zip(p, ref))]
    if not pts: return 0.0
    zs = sorted(set(p[2] for p in pts)) + [ref[2]]
    hv = 0
    for k in range(len(zs)-1):
        sub = [(p[0], p[1]) for p in pts if p[2] <= zs[k]]
        hv += hv2d(sub, ref[:2]) * (zs[k+1]-zs[k])
    return hv

def diversity(front):
    if len(front) < 2: return 0.0
    s = c = 0
    for i in range(len(front)):
        for j in range(i+1, len(front)):
            s += math.dist(front[i], front[j]); c += 1
    return s/c
