import time, csv
from parsers.text_parser import parse_netlist
from core.testgen import generate
from core.checker import check
from generators.circuits import *

CASES = [
    ("adder-4", make_adder(4)), ("adder-8", make_adder(8)),
    ("adder-16", make_adder(16)), ("adder-32", make_adder(32)),
    ("mult-4x4", make_multiplier(4)), ("mult-8x8", make_multiplier(8)),
    ("parity-64", make_parity(64)),
]


def main():
    rows = []
    for name, text in CASES:
        c = parse_netlist(text)
        packed, n, mode = generate(c, n_random=100000)
        t = time.perf_counter()
        rep = check(c, c, packed, n)
        dt = time.perf_counter() - t
        rows.append([name, len(c.inputs), len(c.gates), n, mode, round(dt, 3), rep.n_failed])
        print(rows[-1])
    with open("benchmarks.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["circuit", "inputs", "gates", "vectors", "mode", "seconds", "failures"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
