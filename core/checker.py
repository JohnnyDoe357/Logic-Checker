from dataclasses import dataclass
from core.simulator import simulate


@dataclass
class Report:
    n: int
    outputs: list
    actual: dict
    expected: dict
    wires: dict

    @property
    def diff(self):
        return {o: self.actual[o] ^ self.expected[o] for o in self.outputs}

    @property
    def fail_mask(self):
        m = 0
        for d in self.diff.values():
            m |= d
        return m

    @property
    def n_failed(self):
        return self.fail_mask.bit_count()

    def failing_indices(self, limit=20):
        out, m = [], self.fail_mask
        while m and len(out) < limit:
            low = m & -m
            out.append(low.bit_length() - 1)
            m ^= low
        return out


def expected_outputs(ref, outputs, packed, n):
    if callable(ref):   # ref(dict name->bit) -> dict output->bit  (slower)
        res = {o: 0 for o in outputs}
        for k in range(n):
            ins = {nm: (p >> k) & 1 for nm, p in packed.items()}
            for o, b in ref(ins).items():
                if b and o in res:
                    res[o] |= 1 << k
        return res
    w = simulate(ref, packed, n)   # ref is a golden Circuit
    return {o: w[o] for o in outputs}


def check(dut, ref, packed, n):
    w = simulate(dut, packed, n)
    exp = expected_outputs(ref, dut.outputs, packed, n)
    return Report(n, dut.outputs, {o: w[o] for o in dut.outputs}, exp, w)


def toggle_coverage(wires, n, circuit):
    """Fraction of gates that were seen at both 0 and 1."""
    mask = (1 << n) - 1
    gs = [g.name for g in circuit.gates]
    hit = sum(1 for g in gs if wires[g] != 0 and wires[g] != mask)
    return hit / len(gs) if gs else 1.0
