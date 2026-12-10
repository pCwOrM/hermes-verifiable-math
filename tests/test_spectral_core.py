"""Unit tests for spectral_core (Papers 23-24 exact renewal, norm & Farkas verifier)."""

from fractions import Fraction
import spectral_core


def test_renewal_upper_bound():
    res = spectral_core.closed_form_renewal_upper_bound(25)
    assert res["bound_lean4_plus_1"] > 7.0
    assert res["bound_exact_4_9"] < res["bound_lean4_plus_1"]


def test_farkas_dual_verifier():
    ok = spectral_core.verify_farkas_dual_certificate(
        [[2, 4], [1, -1]], [-1, 0], [Fraction(1, 2), Fraction(0)], strict_rational=True
    )
    assert ok["certified_infeasible"] is True
    assert ok["y_dot_b_exact"] == "-1/2"

    bad = spectral_core.verify_farkas_dual_certificate([[1, 1]], [3], [1], strict_rational=True)
    assert bad["certified_infeasible"] is False


def test_eisenstein_gaussian_norms_real_vs_ghost():
    # OGR-7 = [0, 1, 4, 10, 18, 23, 25]
    marks = [0, 1, 4, 10, 18, 23, 25]
    r = [0] * 26
    r[0] = len(marks)
    for i in range(len(marks)):
        for j in range(i + 1, len(marks)):
            r[marks[j] - marks[i]] += 1
    assert spectral_core.audit_eisenstein_gaussian_norms(r)["passed"] is True

    # Ghost passing A(1)=25=5^2 and A(-1)=1=1^2, but L3 = 5 + 2*5 - 5 = 10 (not Eisenstein norm!)
    r_bad = [0] * 16
    r_bad[0] = 5
    for d in (3, 6, 9, 12, 15, 1, 2, 4, 5, 7):
        r_bad[d] = 1
    res_bad = spectral_core.audit_eisenstein_gaussian_norms(r_bad)
    assert res_bad["eval_pos1_square"] is True
    assert res_bad["eval_neg1_square"] is True
    assert res_bad["eisenstein_L3_norm"] is False
    assert res_bad["passed"] is False
