from dataclasses import dataclass
from core.simulator import simulate
from core.topo import topological_order
from core.faults import alternatives


@dataclass
class Suspect:
    gate: str
    fix: str
    remaining: int   # mismatching output bits left after applying this repair


def fan_in_cone(circuit, wires):
    by_out = {g.name: g for g in circuit.gates}
    seen, stack = set(), list(wires)
    while stack:
        w = stack.pop()
        if w in seen or w not in by_out:
            continue
        seen.add(w)
        stack.extend(by_out[w].inputs)
    return seen


def localize(circuit, packed, n, expected, top=5):
    order = topological_order(circuit)

    def mismatches(w):
        return sum((w[o] ^ expected[o]).bit_count() for o in circuit.outputs)

    base = simulate(circuit, packed, n, order)
    bad = [o for o in circuit.outputs if base[o] != expected[o]]
    if not bad:
        return []
    cone = fan_in_cone(circuit, bad)
    best = {}
    for g in order:
        if g.name not in cone:
            continue
        trials = [(f"retype {g.type}->{t}", {"retype": {g.name: t}}) for t in alternatives(g)]
        trials += [("stuck-at-0", {"stuck": {g.name: 0}}), ("stuck-at-1", {"stuck": {g.name: 1}})]
        for desc, kw in trials:
            r = mismatches(simulate(circuit, packed, n, order, **kw))
            if g.name not in best or r < best[g.name].remaining:
                best[g.name] = Suspect(g.name, desc, r)
    return sorted(best.values(), key=lambda s: s.remaining)[:top]
