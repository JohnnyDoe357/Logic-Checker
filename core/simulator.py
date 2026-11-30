from core.topo import topological_order


def eval_gate(t, v, mask):
    if t == "NOT":
        return ~v[0] & mask
    if t == "BUF":
        return v[0]
    r = v[0]
    if t in ("AND", "NAND"):
        for x in v[1:]:
            r &= x
    elif t in ("OR", "NOR"):
        for x in v[1:]:
            r |= x
    else:
        for x in v[1:]:
            r ^= x
    return ~r & mask if t in ("NAND", "NOR", "XNOR") else r


def simulate(circuit, packed, n, order=None, stuck=None, retype=None):
    """packed: input name -> int (bit k = value in vector k). Returns all wires.
    stuck={wire: 0/1} and retype={wire: new_type} are used for what-if repairs."""
    mask = (1 << n) - 1
    wires = dict(packed)
    for g in (order or topological_order(circuit)):
        if stuck and g.name in stuck:
            wires[g.name] = mask if stuck[g.name] else 0
            continue
        t = retype.get(g.name, g.type) if retype else g.type
        wires[g.name] = eval_gate(t, [wires[i] for i in g.inputs], mask)
    return wires
