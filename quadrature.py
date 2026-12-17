"""Enclose the two-chart affine integral on the 2**-48 lattice."""

from fractions import Fraction
from math import isqrt


BITS = 48
SCALE = 1 << BITS
Interval = tuple[int, int]  # Endpoints in units of 1/SCALE.
ONE = (SCALE, SCALE)
THREE = (3 * SCALE, 3 * SCALE)


def ceil_div(num: int, den: int) -> int:
    return -((-num) // den)


def add(a: Interval, b: Interval) -> Interval:
    return a[0] + b[0], a[1] + b[1]


def sub(a: Interval, b: Interval) -> Interval:
    return a[0] - b[1], a[1] - b[0]


def mul(a: Interval, b: Interval) -> Interval:
    products = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return min(products) // SCALE, ceil_div(max(products), SCALE)


def inv(a: Interval) -> Interval:
    # Every reciprocal in the charts has a positive argument.
    if a[0] <= 0:
        raise ValueError("positive lower bound required for reciprocal")
    return SCALE**2 // a[1], ceil_div(SCALE**2, a[0])


def sqrt_interval(a: Interval) -> Interval:
    if a[0] < 0:
        raise ValueError("negative lower bound for square root")
    upper = isqrt(a[1] * SCALE)
    return isqrt(a[0] * SCALE), upper + (upper * upper != a[1] * SCALE)


def density(x: Interval, q: Interval, s: Interval, p: Interval, h: Interval) -> Interval:
    k = mul(sub(ONE, mul(mul(s, s), s)), h)
    z = mul(x, q)
    numerator = sub(mul(add(p, k), z), add(p, p))
    return mul(numerator, inv(sqrt_interval(sub(ONE, z))))


def replay(b: Fraction, n: int) -> tuple[Fraction, Fraction]:
    """Sum whole-cell ranges for both charts and apply the exact factor 2/n."""
    if not 0 <= b <= Fraction(99, 100) or type(n) is not int or n <= 0:
        raise ValueError("replay requires b in [0,99/100] and a positive integer n")
    squared = b * b
    scaled = squared.numerator * SCALE
    x = scaled // squared.denominator, ceil_div(scaled, squared.denominator)
    total = (0, 0)
    for j in range(n):
        t = j * SCALE // n, ceil_div((j + 1) * SCALE, n)
        u = mul(t, t)
        v = mul(u, u)
        a = add(ONE, v)
        h = inv(sqrt_interval(a))
        t_squared_over_root = mul(u, h)
        g = mul(THREE, inv(mul(a, a)))

        inner = density(x, h, t_squared_over_root, mul(g, u), h)
        outer = density(x, t_squared_over_root, h, mul(g, v), h)
        total = add(add(total, inner), outer)

    return Fraction(2 * total[0], n * SCALE), Fraction(2 * total[1], n * SCALE)


if __name__ == "__main__":
    import sys

    try:
        b, n = sys.argv[1:]
        if n not in {"4096", "8192"}:
            raise ValueError("expected 4096 or 8192 cells per chart")
        print(*replay(Fraction(b), int(n)))
    except (ValueError, ArithmeticError) as exc:
        print(f"REJECT {exc}", file=sys.stderr)
        sys.exit(1)
