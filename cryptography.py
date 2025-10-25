from sympy import randprime
from math import lcm

from utils import gcdExtended

e = 65537  # exponent in public key
N = 1024  # number of digits (base 2) in p and q


def key_pair_generation(N_=N) -> tuple[tuple[int, int], int]:
    # TODO have a better prime number generator
    p = randprime(2**N_, 2 ** (N_ + 1))
    q = randprime(2**N_, 2 ** (N_ + 1))

    n = p * q

    lambda_n = lcm(p - 1, q - 1)

    _, d, _ = gcdExtended(e, lambda_n)

    return ((n, e), d)


def str_to_int(m):
    res = ""
    for c in m:
        res += "{:{}>{}}".format(str(ord(c)), "0", "3")
    return int(res)


def int_to_str(number):
    todecode = str(number)
    todecode_adjusted = "0" * (2 - (len(todecode) - 1) % 3) + todecode
    decoded = ""
    for i in range(0, len(todecode_adjusted), 3):
        decoded += chr(int(todecode_adjusted[i : i + 3]))
    return decoded


def encrypt_text_block(text_int, public_key_n, public_key_e):
    return pow(text_int, public_key_e, public_key_n)


def decrypt_text_block(cipher_text, private_key_d, public_key_n):
    return pow(cipher_text, private_key_d, public_key_n)
