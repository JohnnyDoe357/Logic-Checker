from collections import deque


def topological_order(circuit):
    by_out = {g.name: g for g in circuit.gates}
    indeg = {g.name: sum(1 for i in g.inputs if i in by_out) for g in circuit.gates}
    users = {}
    for g in circuit.gates:
        for i in g.inputs:
            if i in by_out:
                users.setdefault(i, []).append(g.name)
    q = deque(n for n, d in indeg.items() if d == 0)
    order = []
    while q:
        n = q.popleft()
        order.append(by_out[n])
        for u in users.get(n, []):
            indeg[u] -= 1
            if indeg[u] == 0:
                q.append(u)
    if len(order) != len(circuit.gates):
        raise ValueError("combinational loop detected")
    return order
