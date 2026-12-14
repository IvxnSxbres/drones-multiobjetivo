"""Primitivas geometricas (Tema 7): giro, interseccion de segmentos, punto en poligono."""
import math

def cross(o, a, b):
    """Producto vectorial (a-o)x(b-o): >0 antihorario, <0 horario, 0 colineal."""
    return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])

def on_segment(p, q, r):
    return min(p[0], r[0]) <= q[0] <= max(p[0], r[0]) and min(p[1], r[1]) <= q[1] <= max(p[1], r[1])

def segments_intersect(p1, p2, p3, p4):
    """Interseccion (incluye casos limite colineales) de p1p2 con p3p4."""
    d1, d2 = cross(p3, p4, p1), cross(p3, p4, p2)
    d3, d4 = cross(p1, p2, p3), cross(p1, p2, p4)
    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return True
    eps = 1e-12
    return ((abs(d1) < eps and on_segment(p3, p1, p4)) or (abs(d2) < eps and on_segment(p3, p2, p4)) or
            (abs(d3) < eps and on_segment(p1, p3, p2)) or (abs(d4) < eps and on_segment(p1, p4, p2)))

def point_in_polygon(q, poly):
    """Rayo horizontal hacia la derecha; True si dentro o en el borde."""
    inside = False
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i+1) % n]
        if abs(cross(a, b, q)) < 1e-12 and on_segment(a, q, b):
            return True
        if (a[1] > q[1]) != (b[1] > q[1]):
            x = a[0] + (q[1]-a[1])*(b[0]-a[0])/(b[1]-a[1])
            if x > q[0]:
                inside = not inside
    return inside

def segment_blocked(p, q, poly):
    """El segmento pq es invalido si corta una arista del poligono o atraviesa su interior.
    Tocar solo un vertice del poligono se tolera (se puede rodear por el vertice)."""
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i+1) % n]
        if a == p or a == q or b == p or b == q:
            continue
        if segments_intersect(p, q, a, b):
            return True
    mid = ((p[0]+q[0])/2, (p[1]+q[1])/2)
    return point_in_polygon(mid, poly) and not any(abs(cross(poly[i], poly[(i+1) % n], mid)) < 1e-12 for i in range(n))

def point_segment_dist(q, a, b):
    vx, vy = b[0]-a[0], b[1]-a[1]
    L = vx*vx+vy*vy
    t = 0 if L == 0 else max(0, min(1, ((q[0]-a[0])*vx+(q[1]-a[1])*vy)/L))
    return math.hypot(q[0]-(a[0]+t*vx), q[1]-(a[1]+t*vy))
