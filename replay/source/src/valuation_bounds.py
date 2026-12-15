"""Valuation bounds proved by the two calculations in Theorem 4.1(i)."""

MU6_CAPS = (234, 145, 100, 83, 69, 59)
GENERAL_CAPS = (MU6_CAPS[0], 73, 51, 43, 35, 31)


def valuation_column(p):
    """Columns of Theorem 4.1(i), for a prime p."""
    if p >= 17:
        return 5
    if p >= 11:
        return 4
    return (2, 3, 5, 7).index(p)


def general_cap(p, *, mu6_only=False):
    caps = MU6_CAPS if mu6_only else GENERAL_CAPS
    return caps[valuation_column(p)]
