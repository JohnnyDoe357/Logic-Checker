import random
from core.netlist import Circuit, Gate

MULTI = ["AND", "OR", "NAND", "NOR", "XOR", "XNOR"]


def alternatives(g):
    if len(g.inputs) == 1:
        return ["BUF" if g.type == "NOT" else "NOT"]
    return [t for t in MULTI if t != g.type]


def inject_fault(circuit, rng):
    """Returns (faulty_copy, (gate_name, old_type, new_type))."""
    g = rng.choice(circuit.gates)
    new_t = rng.choice(alternatives(g))
    gates = [Gate(x.name, new_t if x is g else x.type, list(x.inputs)) for x in circuit.gates]
    bad = Circuit(list(circuit.inputs), list(circuit.outputs), gates)
    return bad, (g.name, g.type, new_t)
