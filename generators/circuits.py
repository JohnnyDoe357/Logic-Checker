class _B:
    def __init__(self):
        self.lines, self.k = [], 0

    def g(self, t, *ins):
        self.k += 1
        n = f"n{self.k}"
        self.lines.append(f"{t} {n} {' '.join(ins)}")
        return n

    def ha(self, a, b):
        return self.g("XOR", a, b), self.g("AND", a, b)

    def fa(self, a, b, c):
        x = self.g("XOR", a, b)
        return self.g("XOR", x, c), self.g("OR", self.g("AND", a, b), self.g("AND", x, c))


def make_adder(n):
    ins = [f"a{i}" for i in range(n)] + [f"b{i}" for i in range(n)] + ["cin"]
    outs = [f"s{i}" for i in range(n)] + ["cout"]
    L = ["INPUT " + " ".join(ins), "OUTPUT " + " ".join(outs)]
    c = "cin"
    for i in range(n):
        x = f"x{i}"
        L += [f"XOR {x} a{i} b{i}", f"XOR s{i} {x} {c}",
              f"AND g{i} a{i} b{i}", f"AND p{i} {x} {c}", f"OR c{i+1} g{i} p{i}"]
        c = f"c{i+1}"
    L.append(f"BUF cout {c}")
    return "\n".join(L) + "\n"


def make_parity(n):
    ins = [f"i{k}" for k in range(n)]
    L = ["INPUT " + " ".join(ins), "OUTPUT par"]
    level, cnt = ins, 0
    while len(level) > 1:
        nxt = []
        for j in range(0, len(level) - 1, 2):
            cnt += 1
            L.append(f"XOR t{cnt} {level[j]} {level[j+1]}")
            nxt.append(f"t{cnt}")
        if len(level) % 2:
            nxt.append(level[-1])
        level = nxt
    L.append(f"BUF par {level[0]}")
    return "\n".join(L) + "\n"


def make_multiplier(n):
    assert n >= 2
    b = _B()
    pp = lambda i, j: b.g("AND", f"a{i}", f"b{j}")
    res, acc = [], [pp(i, 0) for i in range(n)]
    for j in range(1, n):
        res.append(acc[0])
        acc = acc[1:]
        row = [pp(i, j) for i in range(n)]
        new, carry = [], None
        for i in range(n):
            terms = [t for t in (row[i], acc[i] if i < len(acc) else None, carry) if t]
            if len(terms) == 1:
                s, carry = terms[0], None
            elif len(terms) == 2:
                s, carry = b.ha(*terms)
            else:
                s, carry = b.fa(*terms)
            new.append(s)
        if carry:
            new.append(carry)
        acc = new
    res += acc
    ins = [f"a{i}" for i in range(n)] + [f"b{i}" for i in range(n)]
    head = ["INPUT " + " ".join(ins), "OUTPUT " + " ".join(f"p{k}" for k in range(2 * n))]
    tail = [f"BUF p{k} {w}" for k, w in enumerate(res)]
    return "\n".join(head + b.lines + tail) + "\n"


def _val(v, prefix, n):
    return sum(v[f"{prefix}{i}"] << i for i in range(n))


def adder_reference(n):
    def fn(v):
        s = _val(v, "a", n) + _val(v, "b", n) + v["cin"]
        out = {f"s{i}": (s >> i) & 1 for i in range(n)}
        out["cout"] = (s >> n) & 1
        return out
    return fn


def multiplier_reference(n):
    def fn(v):
        p = _val(v, "a", n) * _val(v, "b", n)
        return {f"p{k}": (p >> k) & 1 for k in range(2 * n)}
    return fn


def parity_reference(n):
    return lambda v: {"par": sum(v[f"i{k}"] for k in range(n)) & 1}
