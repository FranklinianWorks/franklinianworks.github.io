from math import isfinite, fsum


def discharge_flux(regions):
    """
    Outward advective transport only.

    Input rows:
        area_m2,
        specific_discharge_m_per_day,
        concentration_mg_per_L
    """

    rows = list(regions)

    for area, q, concentration in rows:
        if not all(
            isfinite(x)
            for x in (area, q, concentration)
        ):
            raise ValueError("Nonfinite input")

        if area <= 0 or q < 0 or concentration < 0:
            raise ValueError("Invalid physical input")

    try:
        volumes = [
            area * q
            for area, q, concentration in rows
        ]

        discharge = fsum(volumes)

        mass_flux = fsum(
            volume * concentration
            for volume, (_, _, concentration)
            in zip(volumes, rows)
        )

        total_area = fsum(
            area for area, _, _ in rows
        )

        concentration_area = fsum(
            area * concentration
            for area, _, concentration in rows
        )

        if discharge <= 0 or not all(
            map(
                isfinite,
                (
                    discharge,
                    mass_flux,
                    total_area,
                    concentration_area
                )
            )
        ):
            raise ValueError(
                "Unsupported numerical range "
                "or no positive discharge"
            )

        flux_weighted = mass_flux / discharge

        area_mean_estimate = discharge * (
            concentration_area / total_area
        )

        outputs = {
            "discharge_m3_per_day": discharge,
            "advective_flux_g_per_day": mass_flux,
            "flux_weighted_concentration_mg_per_L":
                flux_weighted,
            "area_mean_estimate_g_per_day":
                area_mean_estimate
        }

        if not all(map(isfinite, outputs.values())):
            raise ValueError(
                "Unsupported numerical range"
            )

    except OverflowError as exc:
        raise ValueError(
            "Unsupported numerical range"
        ) from exc

    return outputs
