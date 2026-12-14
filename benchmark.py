"""Experimentos: 5 replicas por algoritmo/instancia; tiempo medio, memoria pico (tracemalloc), frontera, HV y diversidad."""
import json, time, tracemalloc, statistics
from common.instance import Graph
from common.pareto import normalise, hypervolume3, diversity
from geo_heuristic import geo
from exact_bb import bb
from metaheuristic import sa
TL = 5.0
import csv
res = {}
for n in (10, 15, 20, 25):
    g = Graph(json.load(open(f"instances/inst_{n}.json")))
    algos = {"geo": lambda s: geo.solve(g, s),
             "bb": lambda s: bb.solve(g, TL, geo.solve(g, s)),
             "sa": lambda s: sa.solve(g, s, init=geo.solve(g, s))}
    out = {}
    for name, fn in algos.items():
        times, fronts, flags = [], [], []
        for rep in range(5):
            t0 = time.perf_counter(); a = fn(rep); done = True
            if isinstance(a, tuple): a, st = a; done = st["complete"]; flags.append(done)
            times.append(time.perf_counter()-t0); fronts.append(a.front())
        tracemalloc.start(); _x = fn(0); peak = tracemalloc.get_traced_memory()[1]/1e6; tracemalloc.stop()
        out[name] = {"time": statistics.mean(times), "time_sd": statistics.pstdev(times), "mem_mb": peak, "fronts": fronts, "times": times, "complete": (all(flags) if flags else None)}
        print(f"{n};{name};{out[name]['time']:.3f};{out[name]['mem_mb']:.3f}", flush=True)
    allp = [p for v in out.values() for f in v["fronts"] for p in f]
    ideal = [min(p[i] for p in allp) for i in range(3)]
    ref = [max(p[i] for p in allp)*1.1 + (1 if i == 2 else 0) for i in range(3)]
    for name, v in out.items():
        hvs = [hypervolume3(normalise(f, ideal, ref)) for f in v["fronts"]]
        divs = [diversity(normalise(f, ideal, ref)) for f in v["fronts"]]
        v["hv"] = statistics.mean(hvs); v["hv_sd"] = statistics.pstdev(hvs); v["div"] = statistics.mean(divs)
        v["front"] = v["fronts"][0]; v["nsol"] = statistics.mean(len(f) for f in v["fronts"]); del v["fronts"]
    res[n] = out
with open("results/results.csv", "w", newline="") as fh:
    w = csv.writer(fh, delimiter=";"); w.writerow(["N","algoritmo","tiempo_medio_s","tiempo_min_s","tiempo_max_s","mem_pico_MB","n_soluciones","hipervolumen","hv_sd","diversidad","completo"])
    for n, o in res.items():
        for a, v in o.items(): w.writerow([n, a, round(v["time"],4), round(min(v["times"]),4), round(max(v["times"]),4), round(v["mem_mb"],4), v["nsol"], round(v["hv"],4), round(v["hv_sd"],4), round(v["div"],4), v["complete"]])
json.dump(res, open("results/results.json", "w"), indent=1)
print("DONE", flush=True)
