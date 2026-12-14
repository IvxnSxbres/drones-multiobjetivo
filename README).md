# Rutas de drones multiobjetivo

- `make run`: ejecuta los 3 algoritmos sobre instances/inst_10.json
- `make test`: pruebas de correccion (incluye B&B vs fuerza bruta)
- `make benchmark`: experimentos (5 replicas) -> results/results.csv y results.json
- `python main.py <instancia.json> --algo bb|geo|sa|all --tl 5`

Carpetas: exact_bb/ (Branch&Bound), geo_heuristic/ (visibilidad + 2-opt), metaheuristic/ (simulated annealing), common/ (geometria, grafo, Pareto).
