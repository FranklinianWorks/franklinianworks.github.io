from fractions import Fraction as Q
from itertools import product
from math import ceil

L = 100
RHO = Q(27, 10000)  # g/mm³
STRESS_LIMIT = 60  # N/mm²
DEFLECTION_LIMIT = Q(1, 2)
TOLERANCE = Q(1, 5)

WIDTHS = range(4, 25)
HEIGHTS = range(4, 17)


def evaluate(b, h, load, modulus, tolerance=0):
    b_actual = Q(b) - tolerance
    h_actual = Q(h) - tolerance

    inertia = b_actual * h_actual**3 / 12

    stress = (
        load * L * h_actual
        / (2 * inertia)
    )

    displacement = (
        load * L**3
        / (3 * modulus * inertia)
    )

    return stress, displacement


def feasible(stress, displacement):
    return (
        stress <= STRESS_LIMIT
        and displacement <= DEFLECTION_LIMIT
    )


def ranking(section):
    b, h = section
    return b * h, h, b


def exhaustive(load, modulus, tolerance):
    candidates = [
        (b, h)
        for b, h in product(WIDTHS, HEIGHTS)
        if feasible(
            *evaluate(b, h, load, modulus, tolerance)
        )
    ]

    best = min(candidates, key=ranking, default=None)
    return best, len(candidates)


def reduced_search(load):
    candidates = []

    for h in HEIGHTS:
        v = Q(h) - TOLERANCE

        width_stress = (
            Q(6 * load * L, STRESS_LIMIT) / v**2
        )

        width_displacement = (
            Q(8 * load * L**3, 65000) / v**3
        )

        b = max(
            4,
            ceil(
                TOLERANCE
                + max(width_stress, width_displacement)
            )
        )

        if b <= 24:
            candidates.append((b, h))

    return min(candidates, key=ranking, default=None)


for load in (30, 60, 90, 120, 600):
    nominal, n = exhaustive(load, 70000, Q(0))

    bounded, r = exhaustive(
        load, 65000, TOLERANCE
    )

    assert bounded == reduced_search(load)

    print("Load:", load)
    print("Feasible counts:", n, r)
    print("Nominal section:", nominal)
    print("Bounded section:", bounded)

    if bounded is not None:
        b, h = bounded

        stress, displacement = evaluate(
            b, h, load, 65000, TOLERANCE
        )

        print("Reference mass:", float(RHO * L * b * h))
        print("Adverse stress:", float(stress))
        print("Adverse displacement:", float(displacement))

    print()
