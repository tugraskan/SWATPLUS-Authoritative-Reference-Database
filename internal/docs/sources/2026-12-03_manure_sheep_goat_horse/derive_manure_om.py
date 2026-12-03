"""Derive manure_om.frt rows for sheep, goat and horse solid manure from ManureDB.

Usage: python derive_manure_om.py ManureDB-Archive-DevelopmentSnapshot-2026-11-30.csv

Method (several values of the existing mw_da_sd and mw_bf_sd rows are
consistent with it, but not all; see README): ManureDB samples with Moisture Designation "Solid",
all regions pooled. Per sample, nutrients are divided by total solids
(Total Solids %, else 100 - Moisture %) to get a dry-matter fraction; the
row value is the median over samples that have the test.

  frac_water = median Moisture / 100
  fcbn       = median Total Carbon (dry)
  fminn      = median Ammonium-N (dry), a proxy for NH4 + NO3 (see README)
  forgn      = median Total Nitrogen (dry) - fminn
  total P    = median Phosphorus as P2O5 (dry) * 0.4364 (P2O5 -> P)
  fminp      = total P * mineral share   (provisional assumption, see README)
  forgp      = total P - fminp
  fnh3n      = 0.99 (table convention carried over from every existing row)
"""
import csv
import statistics as st
import sys
from collections import defaultdict

P_FROM_P2O5 = 2 * 30.973762 / (2 * 30.973762 + 5 * 15.999)
ANIMALS = {  # ManureDB animal: (record name, description, mineral P share)
    'Sheep': ('us_sh_sd', 'US_Sheep_Solid', 0.375),
    'Goat': ('us_gt_sd', 'US_Goat_Solid', 0.375),
    'Horse': ('us_hr_sd', 'US_Horse_Solid', 0.25),
}
TESTS = ('Total Carbon', 'Ammonium-N', 'Total Nitrogen', 'Phosphorus (as P2O5)')


def number(text):
    try:
        return float(text)
    except ValueError:
        return None


def main(path):
    with open(path, newline='', encoding='utf-8-sig') as source:
        rows = csv.reader(source)
        header = next(rows)
        index = {name.split('|')[0]: i for i, name in enumerate(header)}
        values = {animal: defaultdict(list) for animal in ANIMALS}
        for row in rows:
            animal = row[index['Animal or Other Amendment Type']]
            if animal not in ANIMALS or row[index['Moisture Designation']] != 'Solid':
                continue
            moisture = number(row[index['Moisture']])
            solids = number(row[index['Total Solids']])
            if solids is None and moisture is not None:
                solids = 100 - moisture
            if moisture is not None:
                values[animal]['water'].append(moisture / 100)
            if solids:
                for test in TESTS:
                    value = number(row[index[test]])
                    if value is not None:
                        values[animal][test].append(value / solids)
    print('name       frac_water  fcbn      fminn     fminp     forgn     forgp     fnh3n  description')
    counts = []
    for animal, (name, description, share) in ANIMALS.items():
        median = {key: st.median(found) for key, found in values[animal].items()}
        fminn = median['Ammonium-N']
        forgn = median['Total Nitrogen'] - fminn
        total_p = median['Phosphorus (as P2O5)'] * P_FROM_P2O5
        fminp = total_p * share
        print(f"{name:10s} {median['water']:10.3f}  {median['Total Carbon']:.6f}  {fminn:.6f}  "
              f"{fminp:.6f}  {forgn:.6f}  {total_p - fminp:.6f}  0.99   {description}")
        counts.append((name, len(values[animal]['water']),
                       *(len(values[animal][test]) for test in TESTS)))
    print('\nsamples: name, moisture, carbon, ammonium-N, total N, P2O5')
    for count in counts:
        print(*count)


if __name__ == '__main__':
    main(sys.argv[1])
