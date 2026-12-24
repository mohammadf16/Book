"""From an OpenStreetMap export (.osm) to a small road graph (.json).
Map data (c) OpenStreetMap contributors, licence ODbL."""
import json
import sys
import xml.etree.ElementTree as ET
from math import asin, cos, radians, sin, sqrt

CAR = {"primary", "secondary", "tertiary", "unclassified", "residential",
       "living_street", "service", "primary_link", "secondary_link",
       "tertiary_link"}

def metres(a, b):
    """great-circle distance of two (latitude, longitude) pairs"""
    (p, l), (q, m) = [tuple(map(radians, x)) for x in (a, b)]
    h = sin((q - p) / 2) ** 2 + cos(p) * cos(q) * sin((m - l) / 2) ** 2
    return 2 * 6371000 * asin(sqrt(h))

def graph(file):
    root = ET.parse(file).getroot()
    at = {n.get("id"): (float(n.get("lat")), float(n.get("lon")))
          for n in root.iter("node")}
    arcs = {}
    for way in root.iter("way"):
        tag = {t.get("k"): t.get("v") for t in way.iter("tag")}
        if tag.get("highway") not in CAR or tag.get("access") == "private":
            continue
        ids = [r.get("ref") for r in way.iter("nd")]
        if tag.get("oneway") == "-1":
            ids.reverse()
        both = tag.get("oneway") not in ("yes", "1", "-1") \
            and tag.get("junction") != "roundabout"
        for a, b in zip(ids, ids[1:]):
            if a in at and b in at:
                arcs[a, b] = metres(at[a], at[b])
                if both:
                    arcs[b, a] = arcs[a, b]
    return at, arcs

def core(arcs):
    """nodes that can reach, and be reached from, the biggest part"""
    def reach(start, nxt):
        seen, todo = {start}, [start]
        while todo:
            for j in nxt.get(todo.pop(), ()):
                if j not in seen:
                    seen.add(j)
                    todo.append(j)
        return seen
    out, back = {}, {}
    for a, b in arcs:
        out.setdefault(a, []).append(b)
        back.setdefault(b, []).append(a)
    best, left = set(), set(out)
    while len(left) > len(best):
        s = min(left)
        part = reach(s, out) & reach(s, back)
        best = max(best, part, key=len)
        left -= part
    return best

if __name__ == "__main__":
    at, arcs = graph(sys.argv[1])
    keep = core(arcs)
    number = {k: n for n, k in enumerate(sorted(keep, key=int))}
    data = {"source": "(c) OpenStreetMap contributors, ODbL",
            "nodes": [[round(x, 6) for x in at[k]] for k in number],
            "arcs": [[number[a], number[b], round(m, 1)]
                     for (a, b), m in arcs.items()
                     if a in keep and b in keep]}
    json.dump(data, open(sys.argv[2], "w"), separators=(",", ":"))
    print(len(arcs), "arcs in the file;", len(data["nodes"]), "nodes and",
          len(data["arcs"]), "arcs kept")
