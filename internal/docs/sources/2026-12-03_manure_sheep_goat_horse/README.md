# Sheep, goat and horse manure records (2026-12-03, provisional)

`manure_om.frt` and `manure_db.frt` gain `us_sh_sd`, `us_gt_sd` and `us_hr_sd`, and the
sheep, goat and horse records in `graze.ops` now name them. Before this, those six
grazing records named `sheep_fr`, `goat_fr` and `horse_fr`, which have no
`manure_db.frt` record, so SWAT+ dev applied no grazing manure for them, without a warning.

The new rows are provisional proxies built from lab-submitted solid manure. A SWAT+ run
confirms that grazing now deposits their N and P (see Model check).

| Record | Samples (moisture / carbon / ammonium-N / total N / P2O5) | frac_water | fcbn | fminn | fminp | forgn | forgp |
|---|---|---|---|---|---|---|---|
| `us_sh_sd` (sheep) | 299 / 9 / 220 / 299 / 299 | 0.617 | 0.385167 | 0.001107 | 0.002669 | 0.022960 | 0.004448 |
| `us_gt_sd` (goat) | 119 / 8 / 74 / 119 / 119 | 0.630 | 0.382800 | 0.001002 | 0.002284 | 0.022253 | 0.003806 |
| `us_hr_sd` (horse) | 2157 / 169 / 1191 / 2013 / 2118 | 0.615 | 0.384774 | 0.000812 | 0.000983 | 0.013104 | 0.002950 |

Each count is the number of solid-class samples with that analyte; every median uses only
its own samples. [`derive_manure_om.py`](derive_manure_om.py) reproduces the table from
the ManureDB archive.

`manure_om.frt` and `manure_db.frt` are read by index, in step: the new rows are appended
at the end of both files, in the same order, and must stay paired.

## Source

ManureDB, University of Minnesota: archive
`ManureDB-Archive-DevelopmentSnapshot-2026-11-30.csv` (587,420 samples), downloaded
2026-12-03 from
https://manuredb.umn.edu/archives/ManureDB-Archive-DevelopmentSnapshot-2026-11-30.csv.zip.
CSV SHA-256 `1f0f557fce92eee5b84b060f5076389b49befba2b87ac2e69e8bab58ed6e63e1`.
Also archived at the USDA Ag Data Commons,
https://agdatacommons.nal.usda.gov/collections/ManureDB_-_A_national_livestock_manure_database/8209307.
Bohl Bormann NL, Cortus EL, Wilson ML, Silverstein KAT, Janni KA, Gunderson LM (2025).
ManureDB: Aggregation of U.S. Manure Nutrient Data. Journal of the ASABE 68(5):829-835.
https://doi.org/10.13031/ja.16396. The archive is not copied here.

## Data used

All available US lab-submitted samples in ManureDB's solid class (more than 20% total
solids), pooled across regions. Whether a sample was stored, bedded or fresh is usually
not reported, so the rows describe solid manure as sent to labs, not fresh deposition.
SWAT+ `pl_manure` treats the supplied manure mass as solids.

| Animal | Solid samples by region |
|---|---|
| Sheep | 299: Midwest 176, Northeast 104, Southern Plains 6, undisclosed 13 |
| Goat | 119: Midwest 70, Northeast 33, undisclosed 16 |
| Horse | 2,218 (2,157 with moisture): Northeast 948, Midwest 643, Southeast 579, Southwest 27, Southern Plains 5, undisclosed 16 |

## Why ManureDB

The existing records are not cited. Their names combine ManureDB's seven regions (`mw`
Midwest, `ne` Northeast, `np` Northern Plains, `nw` Pacific Northwest, `se` Southeast,
`sp` Southern Plains, `sw` Southwest), animal groups and four moisture classes (liquid,
slurry, semi-solid, solid), and several of their values are consistent with ManureDB
medians on a dry-matter basis. This does not prove they came from ManureDB. Midwest dairy
solid, existing `mw_da_sd` vs the 2026-11-30 snapshot: carbon 0.334 vs 0.338, organic N
0.0127 vs 0.0124, total P 0.00278 vs 0.00271, but water 0.669 vs 0.657 and mineral N
0.001785 vs 0.002581. Midwest beef solid agrees about as closely for water, N and P, but
not for carbon (`mw_bf_sd` 0.203 vs 0.300). The new rows use the same method on the same
data, so they sit alongside the `mw_*_sd` records already used for dairy, beef and swine
grazing.

## Assumptions

1. **Mineral share of phosphorus (provisional).** ManureDB reports total phosphorus
   (as P2O5) only. The existing records split it with one fixed share per animal (beef
   0.69, dairy 0.62, poultry 0.58, swine 0.72, the same in every region and form), whose
   source is not recorded. For these three animals the share is taken from their own
   `fertilizer.frt` fresh-manure records instead of borrowing another animal's: sheep and
   goat 0.375 (`sheep_fr`, `goat_fr`), horse 0.25 (`horse_fr`). This only moves phosphorus
   between `fminp` and `forgp`; total P is unchanged. Manure P fractions vary widely
   between and within species (Pagliari PH, Laboski CAM (2012), Investigation of the
   inorganic and organic phosphorus forms in animal manure, J. Environ. Qual.,
   https://pubmed.ncbi.nlm.nih.gov/22565271/). ManureDB's water-extractable P is too sparse
   to use (usable on 12 sheep, 5 goat and 46 horse solid samples) and measures a different
   pool. Replace these shares when better data or the source of the existing shares is found.
2. **Mineral N is ammonium only.** `fminn` is the median ammonium-N, used as a proxy for
   model mineral N (ammonium plus nitrate), as in the existing records. On samples with both
   tests, ammonium's median share of the two is sheep 0.998 (5 samples), goat 0.769 (21),
   horse 0.691 (43), so `fminn` may be low for goat and horse. Mineral N is a small part of
   total N in all three rows.
3. **`fnh3n` 0.99** is carried over from every existing row; it is a table convention, not
   a ManureDB value.
4. **National records.** Sheep and goat have too few samples for regional records, so
   each animal has one record pooled over all regions, named with a new region code `us`.
5. **Carbon, low confidence.** Sheep and goat carbon rest on 9 and 8 samples (dry-basis
   range 0.190–0.505 and 0.192–0.400); horse on 169 (0.000–0.797). All three medians are
   near 0.385.
6. **Lab-submitted, not fresh, manure.** Mineral N is far below the old fresh-manure book
   values (`sheep_fr` mineral N 0.014, `us_sh_sd` 0.0011).
7. **Snapshot.** Values change slightly with each ManureDB snapshot.

## Model check (2026-12-03)

SWAT+ release candidate `c32bcd3` (swatplus `plants-58col` branch; gfortran 12.2 Release,
executable SHA-256 `89f3c934a5dbb0da...`) on copies of its `refdata/Clayton`, 2008 only,
with `graze.ops`, `manure_db.frt` and `manure_om.frt` from this commit and one added
operation `graz 7 15 0 <record> null 30` (corn), daily `hru_nb` output. All runs ended
normally with empty stderr. Each run grazed 15 July to 13 August 2008 (30 days), and on
every one of those days `grzn` and `grzp` equal `man_amt` (0.95) times the row's N and P,
to the 3 decimals the output file shows:

| Operation | Record | Daily grzn / grzp, expected | Output | 30-day total N / P (kg/ha) |
|---|---|---|---|---|
| `dairy_high` (control) | `mw_da_sd` | 0.013740 / 0.002643 | 0.014 / 0.003 | 0.42 / 0.09 |
| `sheep_high` | `us_sh_sd` | 0.022864 / 0.006761 | 0.023 / 0.007 | 0.69 / 0.21 |
| `goats_high` | `us_gt_sd` | 0.022092 / 0.005785 | 0.022 / 0.006 | 0.66 / 0.18 |
| `horses_high` | `us_hr_sd` | 0.013220 / 0.003736 | 0.013 / 0.004 | 0.39 / 0.12 |
| `sheep_high`, previous files (`sheep_fr`) | none | 0 / 0 | 0 / 0 | 0 / 0 |

The last row reproduces the original gap: the grazing operation runs (it is in
`mgt_out.txt`) but deposits no manure. The run checks the data path only; it says nothing
about whether the values are realistic.
