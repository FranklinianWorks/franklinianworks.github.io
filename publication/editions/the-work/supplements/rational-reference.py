from fractions import Fraction


def reference_flux(regions):
    rows = [
        tuple(map(Fraction, row))
        for row in regions
    ]

    area = sum(a for a, q, c in rows)
    discharge = sum(a * q for a, q, c in rows)
    flux = sum(a * q * c for a, q, c in rows)

    if discharge <= 0:
        raise ValueError("No positive discharge")

    area_concentration = sum(
        a * c for a, q, c in rows
    )

    return (
        discharge,
        flux,
        flux / discharge,
        discharge * area_concentration / area
    )
