def to_dot(circuit, suspects=()):
    out = set(circuit.outputs)
    L = ["digraph G {", "rankdir=LR;"]
    for i in circuit.inputs:
        L.append(f'"{i}" [shape=circle, style=filled, fillcolor=lightblue];')
    for g in circuit.gates:
        bad = g.name in suspects
        L.append(f'"{g.name}" [label="{g.type}\\n{g.name}", shape=box, '
                 f'color={"red" if bad else "black"}, penwidth={3 if bad else 1}'
                 f'{", peripheries=2" if g.name in out else ""}];')
        for i in g.inputs:
            L.append(f'"{i}" -> "{g.name}";')
    L.append("}")
    return "\n".join(L)
