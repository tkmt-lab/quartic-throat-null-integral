"""Verify Table 1 in paper.tex, file digests, and replay both rational certificates."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
A, C = Fraction(9481, 10000), Fraction(9489, 10000)
POINTS = {"left": (3 * A + C) / 4, "right": (A + 3 * C) / 4}
SIZES = (4096, 8192)
CASES = [(side, n) for side in POINTS for n in SIZES]
CERT = {side: f"certificates/{side}/certificate.json" for side in POINTS}
FILES = {
    "README.md",
    "AGENTS.md",
    "CHANGELOG.md",
    "CITATION.cff",
    "LICENSE",
    "VERIFICATION-RECORD.md",
    "changes.md",
    "claims.json",
    "inputs.tsv",
    "paper.tex",
    "check_packet.py",
    "quadrature.py",
    *CERT.values(),
}
DEN = 2**60


def require(test, message):
    if not test:
        raise ValueError(message)


def index(rows, required, name):
    records = {}
    for key, value in rows:
        require(key in required, f"{name}: unregistered key {key!r}")
        require(key not in records, f"{name}: duplicate key {key!r}")
        records[key] = value
    require(records, f"{name}: empty table")
    missing = set(required) - records.keys()
    require(not missing, f"{name}: missing {sorted(missing)!r}")
    return records


def tsv(name, header):
    lines = (ROOT / name).read_text(encoding="utf-8").splitlines()
    require(lines and lines[0].split("\t") == header, f"{name}: missing or invalid header")
    for line in lines[1:]:
        fields = line.split("\t")
        require(len(fields) == len(header) and all(fields), f"{name}: invalid row")
        yield fields


def rational(value):
    require(
        isinstance(value, str) and re.fullmatch(r"-?[0-9]+(?:/[1-9][0-9]*)?", value),
        f"invalid rational {value!r}",
    )
    return Fraction(value)


def read_inputs():
    rows = tsv("inputs.tsv", ["side", "n", "b"])
    return index((((s, int(n)), rational(b)) for s, n, b in rows), CASES, "inputs.tsv")


def read_manifest():
    lines = (ROOT / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines()
    rows = []
    for line in lines:
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        require(match is not None, f"MANIFEST.sha256: malformed line {line!r}")
        digest, path = match.groups()
        rows.append((path, digest))
    result = index(rows, FILES, "MANIFEST.sha256")
    return result


def unique_fields(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def fields(obj, keys, name):
    require(isinstance(obj, dict) and obj.keys() == set(keys), f"{name}: invalid fields")


def read_certificate(side):
    cert = json.loads(
        (ROOT / CERT[side]).read_text(encoding="utf-8"),
        object_pairs_hook=unique_fields,
    )
    fields(cert, ["side", "a", "c", "b", "bits", "factor", "attempts"], side)
    require(cert["side"] == side, f"{side}: wrong side")
    require(rational(cert["a"]) == A and rational(cert["c"]) == C, f"{side}: wrong outer box")
    require(rational(cert["b"]) == POINTS[side], f"{side}: wrong quarter point")
    for key, expected in [("bits", 48), ("factor", 2)]:
        require(type(cert[key]) is int and cert[key] == expected, f"{side}: invalid {key}")
    attempts = cert["attempts"]
    require(isinstance(attempts, list), f"{side}: attempts must be an array")
    parsed = []
    for row in attempts:
        fields(row, ["n", "lo", "hi", "sign"], side)
        require(type(row["n"]) is int, f"{side}: expected integer cell count")
        parsed.append((row["n"], (rational(row["lo"]), rational(row["hi"]), row["sign"])))
    result = index(parsed, SIZES, f"{side} attempts")
    require(tuple(result) == SIZES, f"{side}: wrong refinement order")
    return result


def strip_tex_math(cell):
    s = cell.strip()
    if s.startswith("$") and s.endswith("$"):
        s = s[1:-1].strip()
    return s


def read_published():
    lines = (ROOT / "paper.tex").read_text(encoding="utf-8").splitlines()
    start, end = "% BEGIN_INTERVAL_TABLE", "% END_INTERVAL_TABLE"
    require(
        lines.count(start) == 1 and lines.count(end) == 1,
        "paper.tex: missing or repeated interval table markers",
    )
    block = [s.strip() for s in lines[lines.index(start) + 1 : lines.index(end)]]
    require("\\midrule" in block and "\\bottomrule" in block, "paper.tex: malformed LaTeX table")
    data_lines = block[block.index("\\midrule") + 1 : block.index("\\bottomrule")]
    sides = {v: k for k, v in POINTS.items()}
    rows = []
    for line in data_lines:
        require(line.endswith("\\\\"), f"paper.tex: table row must end with \\\\: {line!r}")
        cells = [c.strip() for c in line[:-2].split("&")]
        require(len(cells) == 5, "paper.tex: expected five columns")
        point, n_raw, lo_raw, hi_raw, label = cells
        b = rational(strip_tex_math(point))
        require(b in sides, "paper.tex: point outside registered sample")
        n_str = strip_tex_math(n_raw)
        lo_str = strip_tex_math(lo_raw)
        hi_str = strip_tex_math(hi_raw)
        require(re.fullmatch(r"[0-9]+", n_str) is not None, f"paper.tex: invalid n {n_raw!r}")
        require(re.fullmatch(r"-?[0-9]+", lo_str) is not None, f"paper.tex: invalid lo {lo_raw!r}")
        require(re.fullmatch(r"-?[0-9]+", hi_str) is not None, f"paper.tex: invalid hi {hi_raw!r}")
        require(label in {"negative", "positive", "undecided"}, f"paper.tex: invalid sign {label!r}")
        rows.append(((sides[b], int(n_str)), (Fraction(int(lo_str), DEN), Fraction(int(hi_str), DEN), label)))
    return index(rows, CASES, "paper.tex")


def check_sign(side, n, row, source):
    lo, hi, sign = row
    require(lo <= hi, f"{source} {side} {n}: reversed bounds")
    if n == 4096:
        require(lo < 0 < hi and sign == "undecided", f"{source} {side} {n}: expected bounds across zero")
    elif side == "left":
        require(hi < 0 and sign == "negative", f"{source} left {n}: upper bound must be strictly negative")
    else:
        require(lo > 0 and sign == "positive", f"{source} right {n}: lower bound must be strictly positive")


def check():
    inputs = read_inputs()
    digests = read_manifest()
    published = read_published()
    certs = {side: read_certificate(side) for side in POINTS}
    for (side, n), b in inputs.items():
        require(0 <= b <= Fraction(99, 100), f"{side} {n}: b outside D")
        require(b == POINTS[side], f"{side} {n}: wrong quarter point")
    for side, n in CASES:
        check_sign(side, n, published[side, n], "paper.tex")
        check_sign(side, n, certs[side][n], "certificate")
        require(published[side, n] == certs[side][n], f"{side} {n}: paper.tex differs from certificate")
    for path, expected in digests.items():
        require(sha256((ROOT / path).read_bytes()).hexdigest() == expected, f"{path}: SHA-256 mismatch")

    python = [sys.executable, "-B", *(["-O"] * sys.flags.optimize)]
    for side, n in CASES:
        b = inputs[side, n]
        child = subprocess.run(
            [*python, str(ROOT / "quadrature.py"), str(b), str(n)],
            text=True,
            capture_output=True,
        )
        require(child.returncode == 0, f"{side} {n}: quadrature failed: {child.stderr.strip()}")
        replay = tuple(map(rational, child.stdout.split()))
        lo, hi, sign = certs[side][n]
        require(replay == (lo, hi), f"{side} {n}: recomputed rational endpoints differ")
        print(f"{side} b={b} n={n} [{lo}, {hi}] {sign}")
    print("PASS: both certificates and all four published enclosures")


if __name__ == "__main__":
    try:
        check()
    except (OSError, ValueError, ArithmeticError, TypeError) as exc:
        print(f"REJECT {exc}", file=sys.stderr)
        sys.exit(1)
