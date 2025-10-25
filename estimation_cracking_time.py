def human_time(seconds: float) -> str:
    if seconds < 1e-4:
        return f"{seconds*1e6:.1f} µs"
    if seconds < 1e-1:
        return f"{seconds*1e3:.1f} ms"
    if seconds < 100:
        return f"{seconds:.1f} s"
    intervals = (("d", 86400), ("h", 3600), ("m", 60), ("s", 1))
    out = []
    rem = int(seconds)
    for suf, val in intervals:
        if rem >= val:
            qty = rem // val
            rem = rem % val
            out.append(f"{qty}{suf}")
    if not out:
        out = [f"{seconds:.1f}s"]
    return " ".join(out)


def estimate_brute_force_time(
    n_bits: int = None, p_bits: int = None, time_per_mod: float = 1e-7
):
    """
    Parameters:
      - n_bits: bit length of n=p*q (optional if p_bits given)
      - p_bits: bit length of each prime p (if omitted, p_bits = n_bits//2)
      - time_per_mod: seconds per modular multiplication/modulus operation (tunable)
    """
    if p_bits is None:
        if n_bits is None:
            raise ValueError("Either n_bits or p_bits must be provided.")
        p_bits = n_bits // 2
    # approximate prime magnitude ~ 2^(p_bits-1)
    # trial division: ~ p checks ≈ 2^(p_bits-1)
    trial_ops = 2 ** (p_bits - 1)
    trial_time_sec = trial_ops * time_per_mod
    return human_time(trial_time_sec)


def estimate_pollard_rho_time(
    n_bits: int = None,
    p_bits: int = None,
    time_per_mod: float = 1e-7,
    mults_per_rho_iter: int = 10,
):
    """
    Parameters:
      - n_bits: bit length of n=p*q (optional if p_bits given)
      - p_bits: bit length of each prime p (if omitted, p_bits = n_bits//2)
      - time_per_mod: seconds per modular multiplication/modulus operation (tunable)
      - mults_per_rho_iter: average number of modular multiplications/GCD cost per Rho iteration
    """

    if p_bits is None:
        if n_bits is None:
            raise ValueError("Either n_bits or p_bits must be provided.")
        p_bits = n_bits // 2
    # Pollard's Rho expected iterations ~ sqrt(p) ≈ 2^((p_bits-1)/2)
    rho_iters = 2 ** ((p_bits - 1) / 2)
    rho_time_sec = rho_iters * mults_per_rho_iter * time_per_mod
    return human_time(rho_time_sec)
