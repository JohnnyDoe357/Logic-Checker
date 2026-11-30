from core.netlist import Gate, Circuit, GATE_TYPES, SINGLE_INPUT


def parse_netlist(text):
    inputs, outputs, gates, driven = [], [], [], set()
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#")[0].strip()
        if not line:
            continue
        tok = line.split()
        kw = tok[0].upper()
        if kw == "INPUT":
            inputs += tok[1:]
            continue
        if kw == "OUTPUT":
            outputs += tok[1:]
            continue
        if kw not in GATE_TYPES:
            raise ValueError(f"line {n}: unknown gate type '{tok[0]}'")
        if len(tok) < 3:
            raise ValueError(f"line {n}: gate needs an output and inputs")
        out, ins = tok[1], tok[2:]
        if kw in SINGLE_INPUT and len(ins) != 1:
            raise ValueError(f"line {n}: {kw} takes exactly 1 input")
        if kw not in SINGLE_INPUT and len(ins) < 2:
            raise ValueError(f"line {n}: {kw} needs at least 2 inputs")
        if out in driven:
            raise ValueError(f"line {n}: wire '{out}' has two drivers")
        driven.add(out)
        gates.append(Gate(out, kw, ins))
    clash = driven & set(inputs)
    if clash:
        raise ValueError(f"wires driven by a gate and declared INPUT: {sorted(clash)}")
    known = set(inputs) | driven
    for g in gates:
        for i in g.inputs:
            if i not in known:
                raise ValueError(f"gate '{g.name}' uses undefined wire '{i}'")
    for o in outputs:
        if o not in known:
            raise ValueError(f"OUTPUT '{o}' is never driven")
    return Circuit(inputs, outputs, gates)
