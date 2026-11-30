# plants_carbon.plt lignin columns (2026-11-30)

`database_files/plants_carbon.plt` is `database_files/plants.plt` (dev) with three
columns inserted after `bio_cov`, the layout SWAT+ dev reads when `codes.bsn`
`carbon = 2` ([`plant_parm_read.f90`](https://github.com/swat-model/swatplus/blob/aa4179fea9c9fbb9b00efc38e3d4def3b6a3f715/src/plant_parm_read.f90#L56-L60)):

| Column | Name | Use in SWAT+ dev |
|---|---|---|
| 54 | `avg_lig_frac` | read, not used |
| 55 | `ab_lig_frac` | lignin fraction of above-ground residue; structural = lignin / 0.8 |
| 56 | `bg_lig_frac` | lignin fraction of below-ground residue; structural = lignin / 0.8 |

## Where the values come from

* **121 plants:** the values in swat-model/swatplus
  [`refdata/Ames_sub1/plants.plt`](https://github.com/swat-model/swatplus/blob/aa4179fea9c9fbb9b00efc38e3d4def3b6a3f715/refdata/Ames_sub1/plants.plt)
  at `aa4179fe` (the same numbers as `refdata/Clayton/plants.plt`).
* **144 plants without a refdata record:** `0.12` in all three columns,
  the `lig_frac_avg/abg/blg` defaults in `plant_data_module.f90` and the
  `lig_frac` default in Jeff Arnold's `plant_parm_changes.xlsx`. These are
  placeholders and need curated values:

`agrc`, `agrl`, `agrr`, `aspn`, `barl100`, `barl105`, `barn`, `blue`, `bsvg`, `cang`, `cedr`, `cher`, `cngr`, `colg`, `corn100`, `corn110`, `corn120`, `corn50`, `corn90`, `cotp135`, `cotp145`, `cotp155`, `cotp180`, `cots135`, `cots145`, `cots155`, `cots180`, `covc`, `covr`, `covw`, `crdy`, `crgr`, `crir`, `crwo`, `csil100`, `csil110`, `csil120`, `csil90`, `dryb`, `dwht110`, `dwht120`, `fodb`, `fodn`, `foeb`, `foen`, `fomi`, `frsd_suhf`, `frsd_sums`, `frsd_sust`, `frsd_tecf`, `frsd_tems`, `frsd_teof`, `frsd_test`, `frse_sudrf`, `frse_suds`, `frse_suhf`, `frse_sums`, `frse_sust`, `frse_tecf`, `frse_teds`, `frse_tems`, `frse_teof`, `frse_test`, `frst_suhf`, `frst_sums`, `frst_sust`, `frst_tecf`, `frst_tems`, `frst_teof`, `frst_test`, `gpea`, `gras`, `grsg100`, `grsg105`, `grsg110`, `grsg95`, `kale`, `ldgp`, `migs`, `mixc`, `oats110`, `oats120`, `pear`, `pmil100`, `pmil105`, `pmil110`, `pmil95`, `popy`, `pump`, `rasp`, `rice120`, `rice140`, `rice160`, `rice180`, `rngb_sudrf`, `rngb_suds`, `rngb_suhf`, `rngb_sums`, `rngb_sust`, `rngb_tecf`, `rngb_teds`, `rngb_tems`, `rngb_teof`, `rngb_test`, `rnge_sudrf`, `rnge_suds`, `rnge_suhf`, `rnge_sums`, `rnge_sust`, `rnge_tecf`, `rnge_teds`, `rnge_tems`, `rnge_teof`, `rnge_test`, `rye90`, `sava`, `sept`, `shrb`, `snpb`, `soyb100`, `soyb105`, `soyb110`, `soyb115`, `soyb120`, `squa`, `sunf100`, `sunf110`, `sunf90`, `swht110`, `swht120`, `swrn`, `tubg`, `tuhb`, `tumi`, `tuwo`, `urbn_cool`, `urbn_warm`, `wehb`, `wetl`, `wewo`, `wspr`, `wwht150`, `wwht160`, `wwht170`

## Use

SWAT+ reads whatever file the plants slot of `file.cio` names. For a
`carbon = 2` run, name `plants_carbon.plt` there (or copy it to `plants.plt`).
Do not use it with carbon off: SWAT+ dev stops when it finds numbers in
column 54.

Read test: a gfortran build of `aa4179fe` ran the refdata Clayton project
(`carbon = 2`) with this file; the run completed and soybean yield in 2009 was
3.63 t/ha (3.64 t/ha with carbon off and `plants.plt`).
