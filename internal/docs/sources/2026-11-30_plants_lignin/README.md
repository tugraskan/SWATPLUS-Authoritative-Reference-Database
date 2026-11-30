# plants.plt lignin columns (2026-11-30)

`avg_lig_frac`, `ab_lig_frac` and `bg_lig_frac` (columns 54-56 of `database_files/plants.plt`)
for all 265 plants. [`lignin_basis.csv`](lignin_basis.csv) gives the values and the basis for each plant.

| Method | Plants | What it means |
|---|---|---|
| `refdata` | 121 | Values in swat-model/swatplus `aa4179fe` `refdata/Ames_sub1/plants.plt` (the same numbers as `refdata/Clayton/plants.plt`). Added by fgeter in 2026-02 without a cited source. |
| `inherit` | 93 | Maturity-group or ecoregion variant of a refdata plant (e.g. `corn100` -> `corn`, `frse_tems` -> `frse`): the parent's values. |
| `peng+analog` | 12 | `ab_lig_frac` = median leaf-litter lignin of the matching species or genus in Peng et al. (2022), used only where there are at least 5 observations; `bg_lig_frac` from the analog refdata plant; `avg_lig_frac` keeps the analog's weighting (SWAT+ reads it but does not use it). |
| `analog` | 39 | Values of the closest refdata plant, or the mean of two to four. |

Confidence: `high` (inherit), `medium-high` (species-matched Peng value), `medium` (analog of the same crop family or land-cover type), `low` (11 rough stand-ins: barren and sparse land, southwestern US, poppy, mosaic land covers, mixed grass/shrub, savanna, canada grass, evergreen broadleaf forest, bare tundra).

Peng et al. data were not used for crops or grasses: few records, mixed lignin methods (alfalfa leaf 1.2% there vs about 9% in refdata). For trees they agree with refdata within the expected spread (pine 0.29 vs 0.35, oak 0.25 vs 0.27, poplar 0.20 vs 0.17). Peng et al. measured leaf litter; SWAT+ `ab_lig_frac` applies to all above-ground residue.

Source: Peng Y, Yuan J, Hedenec P, Yue K, Ni X, Li W, Wang D, Yuan C, Tan S, Wu F (2022). Mycorrhizal association and life form dominantly control plant litter lignocellulose concentration at the global scale. Frontiers in Plant Science 13:926941. https://doi.org/10.3389/fpls.2022.926941. Raw data: https://doi.org/10.6084/m9.figshare.20210534.v1 (CC BY 4.0).
