"""Uso: python main.py instances/inst_10.json [--algo bb|geo|sa|all] [--tl 5]"""
import json, sys, time, argparse
from common.instance import Graph
from common.pareto import Archive
from geo_heuristic import geo
from exact_bb import bb
from metaheuristic import sa

def run(path, algo="all", tl=5.0, seed=0):
    g = Graph(json.load(open(path))); out = {}
    ga = geo.solve(g, seed)
    if algo in ("geo", "all"): out["geo"] = ga
    if algo in ("bb", "all"): out["bb"] = bb.solve(g, tl, ga)[0]
    if algo in ("sa", "all"): out["sa"] = sa.solve(g, seed, init=ga)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("instance"); ap.add_argument("--algo", default="all")
    ap.add_argument("--tl", type=float, default=5.0); a = ap.parse_args()
    for k, arch in run(a.instance, a.algo, a.tl).items():
        print(k, len(arch.items), "soluciones; mejor distancia:", round(min(o[0] for o in arch.front()), 1))
