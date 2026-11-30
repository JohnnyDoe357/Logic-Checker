import random


def pack_vectors(names, vectors):
    packed = {nm: 0 for nm in names}
    for k, v in enumerate(vectors):
        for i, nm in enumerate(names):
            if (v >> i) & 1:
                packed[nm] |= 1 << k
    return packed


def exhaustive(names):
    """All 2^k combinations; vector k has input i = bit i of k."""
    N = 1 << len(names)
    packed = {}
    for i, nm in enumerate(names):
        half = 1 << i
        block = ((1 << half) - 1) << half
        packed[nm] = block * (((1 << N) - 1) // ((1 << (2 * half)) - 1))
    return packed, N


def corner_vectors(k):
    full = (1 << k) - 1
    alt = int("01" * k, 2) & full
    vs = [0, full, alt, alt ^ full]
    vs += [1 << i for i in range(k)]            # walking ones
    vs += [full ^ (1 << i) for i in range(k)]   # walking zeros
    return vs


def generate(circuit, mode="auto", n_random=10000, seed=1, max_exhaustive=20):
    """Returns (packed_inputs, n_vectors, mode_used)."""
    names = circuit.inputs
    if mode == "auto":
        mode = "exhaustive" if len(names) <= max_exhaustive else "random"
    if mode == "exhaustive":
        packed, N = exhaustive(names)
        return packed, N, mode
    rng = random.Random(seed)
    corners = corner_vectors(len(names))
    packed = pack_vectors(names, corners)
    c = len(corners)
    for nm in names:
        packed[nm] |= rng.getrandbits(n_random) << c
    return packed, c + n_random, "random+corner"
