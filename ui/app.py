import sys, pathlib, random, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import streamlit as st
import pandas as pd
from parsers.text_parser import parse_netlist
from core.testgen import generate
from core.checker import check, toggle_coverage
from core.faults import inject_fault
from core.localizer import localize
from core.viz import to_dot
from generators.circuits import make_adder, make_multiplier, make_parity

st.set_page_config(page_title="Logic Detective", layout="wide")
st.title("Logic Detective")
st.caption("Automated digital circuit verification and bug localization")

kind = st.sidebar.selectbox("Circuit", ["Example file", "Generated adder",
                                        "Generated multiplier", "Generated parity", "Upload"])
text = None
if kind == "Example file":
    files = sorted(pathlib.Path("examples").glob("*.net"))
    pick = st.sidebar.selectbox("File", files, format_func=lambda p: p.name)
    text = pick.read_text(encoding="utf-8-sig")
elif kind == "Generated adder":
    text = make_adder(st.sidebar.slider("Bits", 2, 64, 8))
elif kind == "Generated multiplier":
    text = make_multiplier(st.sidebar.slider("Bits", 2, 16, 4))
elif kind == "Generated parity":
    text = make_parity(st.sidebar.slider("Inputs", 2, 128, 16))
else:
    up = st.sidebar.file_uploader("Netlist (.net / .txt)")
    if up:
        text = up.read().decode("utf-8-sig")

mode = st.sidebar.selectbox("Test mode", ["auto", "exhaustive", "random"])
n_rand = st.sidebar.number_input("Random vectors", 100, 1_000_000, 10_000, step=1000)
inject = st.sidebar.checkbox("Inject random fault")
seed = st.sidebar.number_input("Seed", 0, 9999, 1)

if text is None:
    st.info("Pick or upload a circuit.")
    st.stop()

try:
    golden = parse_netlist(text)
except ValueError as e:
    st.error(f"Netlist error: {e}")
    st.stop()

dut, desc = golden, None
if inject:
    dut, desc = inject_fault(golden, random.Random(seed))

if st.button("Run verification", type="primary"):
    packed, n, used = generate(golden, mode, int(n_rand), int(seed))
    t = time.perf_counter()
    rep = check(dut, golden, packed, n)
    dt = time.perf_counter() - t

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Gates / inputs", f"{len(golden.gates)} / {len(golden.inputs)}")
    c2.metric("Vectors", f"{n:,}", used)
    c3.metric("Failures", f"{rep.n_failed:,}")
    c4.metric("Time", f"{dt:.3f}s")
    st.write(f"Toggle coverage: **{toggle_coverage(rep.wires, n, dut):.0%}**")

    suspects = []
    if rep.n_failed == 0:
        st.success("PASS: all outputs match the reference.")
    else:
        st.error(f"FAIL: {rep.n_failed:,} of {n:,} vectors mismatch.")
        if desc:
            st.caption(f"(Hidden injected fault: gate {desc[0]} {desc[1]} -> {desc[2]})")
        rows = []
        for k in rep.failing_indices(15):
            row = {nm: (packed[nm] >> k) & 1 for nm in dut.inputs}
            row["wrong outputs"] = ", ".join(o for o, d in rep.diff.items() if (d >> k) & 1)
            rows.append(row)
        st.subheader("Failing vectors (first 15)")
        st.dataframe(pd.DataFrame(rows), use_container_width=True)
        suspects = localize(dut, packed, n, rep.expected)
        st.subheader("Suspect gates")
        st.dataframe(pd.DataFrame([s.__dict__ for s in suspects]), use_container_width=True)

    if len(dut.gates) <= 60:
        st.subheader("Circuit")
        st.graphviz_chart(to_dot(dut, {s.gate for s in suspects[:1]}))
    else:
        st.caption("Circuit too large to draw; see the stats above.")
