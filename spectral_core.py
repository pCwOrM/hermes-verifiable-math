"""
Exact zero-dependency spectral, parity, and Farkas dual verification core
for Hermes Verifiable Math (Papers 23-24: Zenodo 10.5281/zenodo.25064340 & 25069726).
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any, Dict, List, Sequence, Tuple, Union

RENEWAL_EXACT_CONSTANT: float = (2.0 * math.sqrt(2.0)) / 3.0


def closed_form_renewal_upper_bound(n: int) -> Dict[str, Any]:
    """Paper 23 exact closed-form discrete renewal upper bound (Lean 4, 0 sorry)."""
    if n < 0:
        raise ValueError("n must be non-negative")
    sqrt_n = math.sqrt(n)
    n_quarter = n ** 0.25 if n > 0 else 0.0
    exact_4_9 = sqrt_n + RENEWAL_EXACT_CONSTANT * n_quarter + (4.0 / 9.0)
    lean_plus_1 = sqrt_n + RENEWAL_EXACT_CONSTANT * n_quarter + 1.0
    return {
        "n": int(n),
        "renewal_constant": RENEWAL_EXACT_CONSTANT,
        "bound_exact_4_9": exact_4_9,
        "bound_lean4_plus_1": lean_plus_1,
        "int_ceiling_bound": int(math.floor(lean_plus_1)),
        "source_doi": "10.5281/zenodo.25064340",
    }


def verify_farkas_dual_certificate(
    A: Sequence[Sequence[Union[int, float, str, Fraction]]],
    b: Sequence[Union[int, float, str, Fraction]],
    y: Sequence[Union[int, float, str, Fraction]],
    strict_rational: bool = True,
) -> Dict[str, Any]:
    """
    Paper 24 exact rational O(m*n) Farkas dual hyperplane infeasibility verifier:
    certifies { x >= 0 : A x <= b } is empty iff y >= 0, y^T A >= 0, y^T b < 0.
    """
    m = len(A)
    if m == 0 or len(b) != m or len(y) != m:
        return {"certified_infeasible": False, "reason": "dimension_mismatch"}
    n = len(A[0])
    if any(len(row) != n for row in A):
        return {"certified_infeasible": False, "reason": "ragged_matrix"}

    def _conv(v: Union[int, float, str, Fraction]) -> Union[Fraction, float]:
        if strict_rational:
            return v if isinstance(v, Fraction) else Fraction(str(v))
        return float(v)

    y_vec = [_conv(v) for v in y]
    b_vec = [_conv(v) for v in b]
    zero = Fraction(0) if strict_rational else 0.0

    min_y = min(y_vec)
    if min_y < zero:
        return {"certified_infeasible": False, "reason": "negative_dual_weight", "min_y": float(min_y)}

    yA = []
    for j in range(n):
        acc = zero
        for i in range(m):
            acc += y_vec[i] * _conv(A[i][j])
        yA.append(acc)

    min_yA = min(yA) if yA else zero
    yb = zero
    for i in range(m):
        yb += y_vec[i] * b_vec[i]

    certified = (min_y >= zero) and (min_yA >= zero) and (yb < zero)
    return {
        "certified_infeasible": bool(certified),
        "strict_rational": bool(strict_rational),
        "min_y": float(min_y),
        "min_yA": float(min_yA),
        "y_dot_b": float(yb),
        "y_dot_b_exact": str(yb) if strict_rational else f"{yb:.12g}",
        "reason": "certified_farkas_hyperplane" if certified else "not_separating",
        "source_doi": "10.5281/zenodo.25069726",
    }


def _is_norm_mod(n: int, mod_base: int, bad_rem: int) -> bool:
    if n < 0:
        return False
    if n == 0:
        return True
    x = n
    d = 2
    while d * d <= x:
        if x % d == 0:
            exp = 0
            while x % d == 0:
                x //= d
                exp += 1
            if d % mod_base == bad_rem and (exp & 1) == 1:
                return False
        d += 1 if d == 2 else 2
    if x > 1 and x % mod_base == bad_rem:
        return False
    return True


def audit_eisenstein_gaussian_norms(autocorr_lags: Sequence[int]) -> Dict[str, Any]:
    """Paper 24 closed-form Eisenstein (L3, mod 3) and Gaussian (L4, mod 4) norm obstructions."""
    r = [int(x) for x in autocorr_lags]
    if not r or r[0] < 0:
        return {"passed": False, "reason": "invalid_input"}
    k = r[0]
    a_pos1 = k + 2 * sum(r[1:])
    a_neg1 = k + 2 * sum((-r[d] if (d & 1) else r[d]) for d in range(1, len(r)))
    s3 = [0, 0, 0]
    s4 = [0, 0, 0, 0]
    for d in range(1, len(r)):
        s3[d % 3] += r[d]
        s4[d % 4] += r[d]
    l3 = k + 2 * s3[0] - s3[1] - s3[2]
    l4 = k + 2 * (s4[0] - s4[2])
    pos1_ok = a_pos1 >= 0 and math.isqrt(a_pos1) ** 2 == a_pos1
    neg1_ok = a_neg1 >= 0 and math.isqrt(a_neg1) ** 2 == a_neg1
    l3_ok = _is_norm_mod(l3, 3, 2)
    l4_ok = _is_norm_mod(l4, 4, 3)
    return {
        "passed": bool(pos1_ok and neg1_ok and l3_ok and l4_ok),
        "eval_pos1_square": pos1_ok,
        "eval_neg1_square": neg1_ok,
        "eisenstein_L3_norm": l3_ok,
        "gaussian_L4_norm": l4_ok,
        "L3_value": l3,
        "L4_value": l4,
        "source_doi": "10.5281/zenodo.25069726",
    }
