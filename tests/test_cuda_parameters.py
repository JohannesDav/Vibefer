"""Compare C++ admission/constants with the independent exact Python generator.

Usage: python3 tests/test_cuda_parameters.py /path/to/cuda_parameters_probe
The probe needs only a C++ compiler and the existing GMP dependency, not a GPU.
"""

from pathlib import Path
from fractions import Fraction
import importlib.util
import json
import random
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "reference", root / "tools/packed_parameters.py"
)
reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)
rng = random.Random(0x47464E)
bases = [
    1026,
    2046,
    4194302,
    4194304,
    8000000,
    28000000,
    30000000,
    100000000,
    520000000,
    620000000,
    943718398,
    1000000000,
    1999999998,
]
cases = []
for n in range(16, 23):
    for ln in range(max(14, n - 4), n + 1):
        for base in bases:
            fields = rng.choice([2, 3, 5, 8, 14, 22, 32])
            ratio = rng.choice([2, 3, 4])
            cases.append((base, 1 << ln, 1 << (n - ln), ratio, fields))
# GFN-23 reuses the existing packed transform lengths and prime pools.
for ln in (19, 20, 21):
    for base in (1026, 200000, 660000, 3000000):
        for fields in (6, 8, 10, 11, 12, 13, 14):
            for ratio in (2, 3):
                cases.append((base, 1 << ln, 1 << (23 - ln), ratio, fields))
# Several exact accepted and rejected neighbors around useful field counts.
for base in [28000000, 30000000]:
    for fields in range(10, 18):
        for ratio in [2, 3, 4]:
            cases.append((base, 65536, 8, ratio, fields))
# Valid full-width converter whose shorter CRT exceeds the row bound.
cases.append((106425642, 65536, 16, 4, 32))


def check_digits(a, coeff):
    """Compare the shorter CRT to the original two carries, including both wraps."""
    enc, _, tail, unit, hc, radix, shift, rows, ext = a["projection"]
    B, R, D = a["B"], 1 << 32, 1 << 30
    primes = [a["P"] // h for h in a["H"]]
    h = len(enc)
    Q = [reference.near(v * R, B) for v in a["H"] + [a["P"]]]

    def dot(x, y):
        assert len(x) == len(y)
        return sum(i * j for i, j in zip(x, y))

    def reduce(x, p):
        c = reference.ctr(x * pow(p, -1, R), R)
        assert (x - c * p) % R == 0
        return (x - c * p) // R

    def prev(x, j):
        return x[j - 1] if j else -x[-1]

    t, V, T, low = [], [], [], []
    for c in coeff:
        u = [reference.ctr(c * iv, p) for iv, p in zip(a["iv"], primes)]
        u.append(-reference.near(sum(u), D))
        t.append(u)
        V.append(reference.near(dot(u, Q), R))
        T.append(reference.ctr(reference.near(dot(u, tail), R), R))
        low.append(reference.ctr(dot(u, Q), R))
    mid = [v - B * w for v, w in zip(V, T)]
    digits = [[] for _ in coeff]
    for i, p in enumerate(primes[:h]):
        w = [reduce(dot(u, rows[i]) - low[j] + prev(T, j) * unit[i], p)
             for j, u in enumerate(t)]
        for j, u in enumerate(t):
            y = u[i] * hc[i] - w[j] * radix[i] + prev(w, j) * shift[i]
            assert 4 * abs(w[j]) < 7 * p and 2 * abs(y) < p * R
            digits[j].append(reduce(y, p) % p)
    for j, z in enumerate(digits):
        d = coeff[j] - B * V[j] + prev(mid, j) + (T[j - 2] if j >= 2 else -T[j - 2])
        assert z == [d * x % p for x, p in zip(enc, primes)]
        terms = z + [-reference.near(sum(z), D)]
        for p, row in zip(primes[h:], ext):
            assert reduce(dot(terms, row), p) % p == d % p


lines, expected = [], []
for base, length, pack, ratio, fields in cases:
    primes = reference.field_pool(fields, length)[0]
    lines.append(" ".join(map(str, [base, length, pack, ratio, fields, *primes])))
    try:
        reference.require(
            1026 <= base <= 2000000000 and base % 2 == 0 and base & (base - 1) != 0,
            "packed input range",
        )
        reference.require(base + 2 < min(primes), "encoder range")
        a = reference.parameters(
            base,
            fields,
            pack=pack,
            length=length,
            primes=primes,
            digit_ratio=ratio,
            accurate_error=True,
        )
        reference.require(
            2 * a["e"] * a["B"] + a["e"] + a["Tmax"] < 3 * a["B"], "bridge"
        )
        expected.append(a)
    except reference.UnsupportedPackedParameters:
        expected.append(None)
process = subprocess.run(
    [sys.argv[1]],
    input="\n".join(lines) + "\n",
    capture_output=True,
    text=True,
    check=True,
)
actual = [json.loads(line) for line in process.stdout.splitlines()]
assert len(actual) == len(expected)
accepted = projected = 0
for case, a, b in zip(cases, actual, expected):
    assert a["accepted"] == (b is not None), (case, a, b is not None)
    if b is None:
        continue
    accepted += 1
    # Only the two squaring scales undo the inverse NTT factor N/(2R).
    R = 1 << 32
    scale, scaleq = b["params"][2:4]
    decode, decodeq = b["params"][13:15]
    for j, p in enumerate(b["params"][0]):
        assert decode[j] == a["iv"][j] and decodeq[j] == decode[j] * R // p
        for d in (0, 1):
            assert scale[d][j] * case[1] % p == (d + 1) * 2 * R * decode[j] % p
            assert scaleq[d][j] == scale[d][j] * R // p
    for name in ["B", "P", "EP", "Tmax", "groups", "H", "iv", "E"]:
        assert a[name] == b[name], (case, name)
    assert Fraction(a["e"]) == b["e"], case
    assert a["quotient"] == [
        list(reference.split_fraction(x, b["B"], 32)) for x in b["E"]
    ]
    assert a["tail"] == [
        list(reference.split_fraction(x, b["B"] ** 2, 32)) for x in b["H"]
    ]
    assert a["extra_quotient"] == list(reference.split_fraction(b["EP"], b["B"], 32))
    assert a["extra_tail"] == list(reference.split_fraction(b["P"], b["B"] ** 2, 32))
    assert a["bm"] == b["params"][10] and a["epm"] == b["params"][11]
    assert a["matrix"] == b["params"][12], case
    assert a["projection"] == reference.projection(b), case
    if a["projection"]:
        projected += 1
        maximum = 2 * case[1] * b["limit"] ** 2
        check_digits(a, [maximum, -maximum, 0, -1, 1, rng.randint(-maximum, maximum)])
assert 0 < projected < accepted
print(
    json.dumps(
        dict(
            status="PASS",
            cases=len(cases),
            accepted=accepted,
            rejected=len(cases) - accepted,
            seed=0x47464E,
        )
    )
)
