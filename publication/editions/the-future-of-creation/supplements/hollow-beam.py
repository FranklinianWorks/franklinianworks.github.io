from fractions import Fraction as Q
from itertools import product

L = 100
E = 65000
RHO = Q(27, 10000)

DIM_TOL = Q(1, 5)
WALL_TOL = Q(1, 10)

STRESS_LIMIT = 60
DEFLECTION_LIMIT = Q(1, 2)

LOADS = (30, 60, 90, 120, 600)

SOLID = [
    (b, h, None)
    for b, h in product(
        range(4, 25),
        range(4, 17)
    )
]

HOLLOW = [
    (b, h, t)
    for b, h, t in product(
        range(4, 25),
        range(4, 17),
        range(1, 5)
    )
    if min(b, h) - DIM_TOL
    > 2 * (t + WALL_TOL)
]


def inertia(b, h, t):
    if t is None:
        return b * h**3 / 12

    return (
        b * h**3
        - (b - 2*t) * (h - 2*t)**3
    ) / 12


def mechanical_response(b, h, t, load):
    I = inertia(Q(b), Q(h), t)

    stress = load * L * h / (2 * I)

    deflection = (
        Q(load * L**3)
        / (3 * E * I)
    )

    return stress, deflection


def reference_mass(section):
    b, h, t = section

    if t is None:
        area = b * h
    else:
        area = b*h - (b-2*t)*(h-2*t)

    return RHO * L * area


def adverse_response(section, load):
    b, h, t = section

    B = Q(b) - DIM_TOL
    H = Q(h) - DIM_TOL

    T = (
        None if t is None
        else Q(t) - WALL_TOL
    )

    return mechanical_response(B, H, T, load)


def admissible(section, load):
    stress, deflection = adverse_response(
        section, load
    )

    return (
        stress <= STRESS_LIMIT
        and deflection <= DEFLECTION_LIMIT
    )


def rank(section):
    b, h, t = section

    return (
        reference_mass(section),
        h, b, t or 0
    )


def construct(space, load):
    feasible = [
        s for s in space
        if admissible(s, load)
    ]

    selected = min(
        feasible,
        key=rank,
        default=None
    )

    return selected, len(feasible)


def verify_corners():
    count = 0

    for b, h, t in HOLLOW:

        predicted = adverse_response(
            (b, h, t), 1
        )

        corners = []

        for db, dh, dt in product(
            (-DIM_TOL, DIM_TOL),
            (-DIM_TOL, DIM_TOL),
            (-WALL_TOL, WALL_TOL)
        ):
            corners.append(
                mechanical_response(
                    Q(b) + db,
                    Q(h) + dh,
                    Q(t) + dt,
                    1
                )
            )

            count += 1

        observed = tuple(
            max(c[i] for c in corners)
            for i in range(2)
        )

        assert predicted == observed

    return count


if __name__ == "__main__":

    assert len(SOLID) == 273
    assert len(HOLLOW) == 821

    for load in LOADS:

        print("Load:", load)

        for name, space in (
            ("Solid", SOLID),
            ("Hollow", HOLLOW)
        ):
            selected, count = construct(
                space, load
            )

            print(name, "feasible:", count)
            print("Selected:", selected)

            if selected is not None:

                stress, displacement = (
                    adverse_response(
                        selected, load
                    )
                )

                print(
                    "Mass:", float(
                        reference_mass(selected)
                    )
                )

                print("Stress:", float(stress))
                print(
                    "Deflection:",
                    float(displacement)
                )

    assert verify_corners() == 6568
