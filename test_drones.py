"""Pruebas de correccion: geometria, dominancia, hipervolumen y B&B frente a fuerza bruta."""
import itertools, json, random
from common.geometry import segments_intersect, point_in_polygon, segment_blocked
from common.pareto import dominates, hypervolume3, Archive
from common.instance import generate, Graph
from geo_heuristic import geo
from exact_bb import bb
from metaheuristic import sa

def check(name, cond):
    print(("OK   " if cond else "FALLO"), name)
    assert cond, name

sq = [(0, 0), (4, 0), (4, 4), (0, 4)]
check("segmentos que se cruzan", segments_intersect((0, 0), (4, 4), (0, 4), (4, 0)))
check("segmentos paralelos", not segments_intersect((0, 0), (4, 0), (0, 1), (4, 1)))
check("segmentos colineales solapados", segments_intersect((0, 0), (2, 0), (1, 0), (3, 0)))
check("segmentos colineales disjuntos", not segments_intersect((0, 0), (1, 0), (2, 0), (3, 0)))
check("vertice sobre otro segmento (caso limite)", segments_intersect((0, 0), (2, 2), (1, 1), (3, 0)))
check("punto dentro de poligono", point_in_polygon((2, 2), sq))
check("punto fuera de poligono", not point_in_polygon((5, 2), sq))
check("punto en el borde cuenta como dentro", point_in_polygon((4, 2), sq))
check("segmento que atraviesa poligono bloqueado", segment_blocked((-1, 2), (5, 2), sq))
check("segmento que lo evita no bloqueado", not segment_blocked((-1, 5), (5, 5), sq))
check("dominancia", dominates((1, 1, 1), (2, 1, 1)) and not dominates((1, 2, 1), (2, 1, 1)))
a = Archive(); a.add((3, 3, 1), [1]); a.add((2, 2, 1), [2]); a.add((1, 5, 1), [3])
check("archivo elimina dominadas", sorted(a.front()) == [(1, 5, 1), (2, 2, 1)])
check("hipervolumen 3D conocido", abs(hypervolume3([(0.5, 0.5, 0.5)]) - 0.125) < 1e-12)

inst = generate(7, seed=3); g = Graph(inst)
brute = Archive()
for p in itertools.permutations(range(1, 8)):
    o = g.evaluate(p)
    if o: brute.add(o, p)
arch, st = bb.solve(g, 60)
check("B&B termina en N=7", st["complete"])
check("frontera de B&B == fuerza bruta (N=7)", sorted(arch.front()) == sorted(brute.front()))
for name, ar in (("geo", geo.solve(g, 0)), ("sa", sa.solve(g, 0, init=geo.solve(g, 0)))):
    ok = all(sorted(t) == list(range(1, 8)) and g.evaluate(t) == o for o, t in ar.items)
    check(f"{name}: rutas hamiltonianas y objetivos coherentes", ok)
    check(f"{name}: ninguna solucion dominada por el optimo exacto", all(any(b == o or dominates(b, o) for b in brute.front()) for o in ar.front()))
for n in (10, 15, 20, 25):
    g2 = Graph(json.load(open(f"instances/inst_{n}.json")))
    ar = geo.solve(g2, 0)
    ok = all(all(g2.D[a][b] < float("inf") for a, b in zip([0]+t, t+[0])) for _, t in ar.items)
    check(f"N={n}: ninguna arista cruza zonas no-fly", ok and len(ar.items) > 0)
print("Todas las pruebas han pasado correctamente.")
