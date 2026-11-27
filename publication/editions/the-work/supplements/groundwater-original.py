def discharge_flux(regions):
    """
    regions: iterable of
        (area_m2, discharge_m_per_day,
         concentration_mg_per_L)

    Assumes outward advective transport only.
    """

    discharge = 0.0
    mass_flux = 0.0
    concentration_area = 0.0
    total_area = 0.0

    for area, q, concentration in regions:
        if area <= 0 or q < 0 or concentration < 0:
            raise ValueError("Invalid physical input")

        volume = area * q

        discharge += volume
        mass_flux += volume * concentration

        total_area += area
        concentration_area += area * concentration

    if discharge <= 0:
        raise ValueError("No positive outward discharge")

    area_mean = concentration_area / total_area

    return {
        "discharge_m3_per_day": discharge,
        "advective_flux_g_per_day": mass_flux,
        "flux_weighted_concentration_mg_per_L":
            mass_flux / discharge,
        "area_mean_estimate_g_per_day":
            discharge * area_mean
    }
