"""Generacion/carga de instancias y modelo del grafo dirigido ponderado w=<distancia, riesgo, consumo>."""
import json, math, random
from .geometry import segment_blocked, point_in_polygon, point_segment_dist
INF = float("inf")

def generate(n, seed=0, path=None):
    rng = random.Random(seed)
    polys = [[[20,22],[28,23],[25,31]], [[62,60],[72,59],[70,70],[60,69]], [[25,68],[33,66],[32,77],[23,75]]]
    hub = [50, 50]
    zones = [[35,45],[70,40],[48,75]]
    pts = []
    while len(pts) < n + 3:
        p = [round(rng.uniform(5,95),2), round(rng.uniform(5,95),2)]
        if not any(point_in_polygon(p, q) for q in polys) and math.dist(p, hub) > 6:
            pts.append(p)
    inst = {"n": n, "hub": hub, "destinations": pts[:n], "stations": pts[n:], "no_fly": polys,
            "sensitive_zones": zones, "battery_capacity": None, "seed": seed}
    cap_ratio = 0.5
    g = Graph(inst)
    nn = g.nn_consumption()
    inst["battery_capacity"] = round(cap_ratio * nn, 2)
    if path: json.dump(inst, open(path, "w"), indent=1)
    return inst

class Graph:
    """Nodo 0 = hub, 1..n = destinos. Matrices D, R, C (dirigidas; INF si la arista cruza una zona no-fly)."""
    def __init__(self, inst):
        self.inst = inst
        self.n = inst["n"]
        self.P = [tuple(inst["hub"])] + [tuple(p) for p in inst["destinations"]]
        self.S = [tuple(p) for p in inst["stations"]]
        self.polys = [[tuple(v) for v in p] for p in inst["no_fly"]]
        self.zones = [tuple(z) for z in inst["sensitive_zones"]]
        self.cap = inst.get("battery_capacity") or INF
        m = self.n + 1
        self.D = [[INF]*m for _ in range(m)]; self.R = [[INF]*m for _ in range(m)]; self.C = [[INF]*m for _ in range(m)]
        for i in range(m):
            for j in range(m):
                if i != j:
                    self.D[i][j], self.R[i][j], self.C[i][j] = self.edge(self.P[i], self.P[j])
        # via[i][j]: coste de i->estacion->j si hay que recargar
        self.via = [[None]*m for _ in range(m)]
        for i in range(m):
            for j in range(m):
                if i == j: continue
                best = None
                for s in self.S + [self.P[0]]:   # estaciones + hub
                    a = self.edge(self.P[i], s); b = self.edge(s, self.P[j])
                    if a[0] < INF and b[0] < INF:
                        cand = (a[0]+b[0], a[1]+b[1], b[2])   # bateria restante tras recargar = consumo s->j
                        if best is None or cand[0] < best[0]: best = cand
                self.via[i][j] = best
        self.min_out_D = [min(self.D[i][j] for j in range(m) if j != i) for i in range(m)]
        self.min_out_R = [min(self.R[i][j] for j in range(m) if j != i) for i in range(m)]

    def edge(self, p, q):
        if any(segment_blocked(p, q, poly) for poly in self.polys):
            return INF, INF, INF
        d = math.dist(p, q)
        risk = 0.0
        for k in range(5):                      # muestreo de 5 puntos medios del segmento
            t = (k+0.5)/5
            x = (p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1]))
            risk += sum(math.exp(-math.dist(x, z)/8.0) for z in self.zones) * d/5
        ang = math.atan2(q[1]-p[1], q[0]-p[0])
        cons = d * (1 + 0.25*math.sin(ang))      # viento: consumo asimetrico
        return d, risk, cons

    def step(self, i, j, bat):
        """Coste de volar i->j con bateria usada 'bat'. Devuelve (d, r, recargas, nueva_bat) o None."""
        if self.D[i][j] == INF: return None
        c = self.C[i][j]
        if bat + c <= self.cap:
            return self.D[i][j], self.R[i][j], 0, bat + c
        v = self.via[i][j]
        if v is None: return None
        return v[0], v[1], 1, v[2]

    def evaluate(self, tour):
        """tour: permutacion de 1..n. Ciclo 0->tour->0. Devuelve (dist, riesgo, recargas) o None."""
        d = r = k = 0; bat = 0.0; cur = 0
        for nxt in list(tour) + [0]:
            s = self.step(cur, nxt, bat)
            if s is None: return None
            d += s[0]; r += s[1]; k += s[2]; bat = s[3]; cur = nxt
        return (d, r, k)

    def nn_consumption(self):
        cur, left, tot = 0, set(range(1, self.n+1)), 0
        while left:
            j = min(left, key=lambda x: self.D[cur][x]); tot += self.C[cur][j] if self.C[cur][j] < INF else 0
            left.discard(j); cur = j
        return tot
