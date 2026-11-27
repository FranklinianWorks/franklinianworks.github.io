import csv
import json
import sys
from fractions import Fraction as F

with open(sys.argv[1], newline="") as source:
    rows = [
        tuple(map(F, row))
        for row in list(csv.reader(source))[1:]
    ]

if any(
    area <= 0 or q < 0 or c < 0
    for area, q, c in rows
):
    raise ValueError("Invalid physical domain")

area_total = sum(a for a, q, c in rows)
discharge = sum(a*q for a, q, c in rows)

if discharge <= 0:
    raise ValueError("No positive outward discharge")

mass_flux = sum(a*q*c for a, q, c in rows)

flux_weighted = mass_flux / discharge

area_mean_estimate = (
    discharge
    * sum(a*c for a, q, c in rows)
    / area_total
)

print(json.dumps([
    str(value)
    for value in (
        discharge,
        mass_flux,
        flux_weighted,
        area_mean_estimate
    )
]))
