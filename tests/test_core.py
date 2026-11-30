import random
from parsers.text_parser import parse_netlist
from core.testgen import generate
from core.checker import check
from core.faults import inject_fault
from core.localizer import localize
from core.topo import topological_order
from generators.circuits import *
import pytest


def run(text, ref, **kw):
    c = parse_netlist(text)
    packed, n, _ = generate(c, **kw)
    return c, packed, n, check(c, ref, packed, n)


def test_adders_match_reference():
    for n in (1, 4, 6):
        _, _, _, rep = run(make_adder(n), adder_reference(n))
        assert rep.n_failed == 0


def test_multiplier_matches_reference():
    for n in (2, 3, 4):
        _, _, _, rep = run(make_multiplier(n), multiplier_reference(n))
        assert rep.n_failed == 0


def test_parity_and_random_mode():
    _, _, _, rep = run(make_parity(32), parity_reference(32), mode="random", n_random=2000)
    assert rep.n_failed == 0


def test_loop_detected():
    c = parse_netlist("INPUT a\nOUTPUT x\nAND x a y\nAND y a x\n")
    with pytest.raises(ValueError):
        topological_order(c)


def test_bad_netlist_errors():
    with pytest.raises(ValueError):
        parse_netlist("INPUT a\nOUTPUT x\nFOO x a a\n")


def test_localizer_finds_injected_fault():
    gold = parse_netlist(make_adder(4))
    packed, n, _ = generate(gold)
    hits = 0
    for seed in range(20):
        bad, (g, _, _) = inject_fault(gold, random.Random(seed))
        rep = check(bad, gold, packed, n)
        if rep.n_failed:
            hits += g in [s.gate for s in localize(bad, packed, n, rep.expected, top=3)]
    assert hits >= 15
