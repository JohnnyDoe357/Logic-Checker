import argparse, random, time
from parsers.text_parser import parse_netlist
from core.testgen import generate
from core.checker import check, toggle_coverage
from core.faults import inject_fault
from core.localizer import localize


def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return parse_netlist(f.read())


def campaign(golden, packed, n, trials=100, seed=1):
    rng = random.Random(seed)
    caught = top1 = top3 = 0
    for _ in range(trials):
        bad, (gname, _, _) = inject_fault(golden, rng)
        rep = check(bad, golden, packed, n)
        if rep.n_failed == 0:
            continue          # undetected (redundant or masked fault)
        caught += 1
        names = [s.gate for s in localize(bad, packed, n, rep.expected)]
        top1 += names[:1] == [gname]
        top3 += gname in names[:3]
    return {"trials": trials, "caught": caught, "top1": top1, "top3": top3}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("netlist")
    ap.add_argument("--golden", help="reference netlist (default: the netlist itself)")
    ap.add_argument("--mode", default="auto")
    ap.add_argument("--n", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--inject", action="store_true", help="inject a random fault first")
    ap.add_argument("--campaign", type=int, default=0, help="run N random fault injections")
    a = ap.parse_args()

    golden = load(a.golden or a.netlist)
    dut = load(a.netlist)
    if a.inject:
        dut, desc = inject_fault(golden, random.Random(a.seed))
        print("Injected fault:", desc)

    packed, n, mode = generate(golden, a.mode, a.n, a.seed)
    print(f"{len(dut.inputs)} inputs, {len(dut.gates)} gates -> {n} vectors ({mode})")

    if a.campaign:
        print(campaign(golden, packed, n, a.campaign, a.seed))
        return

    t = time.perf_counter()
    rep = check(dut, golden, packed, n)
    dt = time.perf_counter() - t
    print(f"{dt:.3f}s | failed {rep.n_failed}/{n} | coverage {toggle_coverage(rep.wires, n, dut):.0%}")
    if rep.n_failed == 0:
        print("PASS")
        return
    print("FAIL on outputs:", [o for o, d in rep.diff.items() if d])
    for k in rep.failing_indices(5):
        print("  vector", k, {nm: (packed[nm] >> k) & 1 for nm in dut.inputs})
    print("Suspect gates (best repair first):")
    for s in localize(dut, packed, n, rep.expected):
        print(f"  {s.gate:<10} {s.fix:<18} mismatches left: {s.remaining}")


if __name__ == "__main__":
    main()
