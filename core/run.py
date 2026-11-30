import argparse, time
from parsers.text_parser import parse_netlist
from core.testgen import generate
from core.checker import check, toggle_coverage


def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return parse_netlist(f.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("netlist")
    ap.add_argument("--golden")
    ap.add_argument("--mode", default="auto")
    ap.add_argument("--n", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    dut = load(a.netlist)
    golden = load(a.golden) if a.golden else dut
    packed, n, mode = generate(dut, a.mode, a.n, a.seed)
    print(f"{len(dut.inputs)} inputs, {len(dut.gates)} gates -> {n} vectors ({mode})")
    t = time.perf_counter()
    rep = check(dut, golden, packed, n)
    print(f"{time.perf_counter()-t:.3f}s | failed {rep.n_failed}/{n} | "
          f"coverage {toggle_coverage(rep.wires, n, dut):.0%}")
    print("PASS" if rep.n_failed == 0 else "FAIL")


if __name__ == "__main__":
    main()
