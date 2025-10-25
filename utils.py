from typing import Optional


def gcdExtended(a: int, b: int) -> tuple[int, int, int]:
    if a == 0:
        return b, 0, 1

    gcd, x1, y1 = gcdExtended(b % a, a)

    x = y1 - (b // a) * x1
    y = x1

    return gcd, x, y


def modInverse(a: int, m: int) -> Optional[int]:
    g, x, _ = gcdExtended(a, m)
    if g != 1:
        return None
    return x % m
