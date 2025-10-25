import random
import math
from typing import Tuple, Optional, List

from utils import gcdExtended


def trial_division(n: int, limit: int = None) -> int:
    """Simple trial division.
    Assume n is composed of 2 primes.
    Stops if divisor > limit to avoid long runs on large n.
    Return only one factorization (not all)."""
    if limit is None:
        limit = int(math.isqrt(n)) + 1
    # Assume n is odd
    d = 3
    while d * d <= n and d <= limit:
        if n % d == 0:
            return d
        d += 2
    return n


def pollards_rho(n: int, n_attempts: int = 10) -> int:
    """Pollard's Rho heuristic factor finder for composite n. Returns a nontrivial factor or n itself."""
    # Even if very unlikely for RSA, handle small n quickly
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3

    for _ in range(n_attempts):
        c = random.randrange(1, n - 1)
        x = random.randrange(2, n - 1)
        y = x
        d = 1
        g = lambda x: (x * x + c) % n  # g(x) = x^2 + c mod n
        while d == 1:
            x = g(x)
            y = g(g(y))
            d = math.gcd(abs(x - y), n)
            if d == n:
                break
        if 1 < d < n:
            return d
    return n


def process_factorization_result(
    n: int, p: int, e: int
) -> Tuple[Optional[int], Optional[int], Optional[int]]:
    """
    Given n, a factor p of n, and public exponent e,
    Returns (p, q, d) on success, or (None, None, None) on failure.
    """
    q = n // p
    if q == 1:
        print("Failed to factor n, trivial factor found:", p)
        return (None, None, None)
    if p * q != n:
        print("Failed to factor n into two primes:", p, q)
        return (None, None, None)

    # compute lambda(n) with p and q
    lambda_n = math.lcm(p - 1, q - 1)

    _, d, _ = gcdExtended(e, lambda_n)
    return (p, q, d)
