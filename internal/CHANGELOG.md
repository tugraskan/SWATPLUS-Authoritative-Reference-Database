# Changelog

This file summarizes significant repository-wide changes. Individual record
changes are traced through the Git history and the pull request that reviewed
them; there is no separate row-level change-log file to maintain.

This repository does not publish independent versioned releases or release
ZIPs. Accepted changes accumulate on `main` and are periodically copied into a
patched SWAT+ Editor `swatplus_datasets.sqlite` for an upstream Editor pull
request.

## 2026-12-15 — dev checked against swatplus dev 5d5a7a53

* swatplus #387 (`6cdf52a`, 2026-12-14) is merged: SWAT+ dev reads
  `plants.plt` in one 58-column layout with carbon on or off, and stops with
  `ERROR: plants.plt plant <name> could not be read` in `diagnostics.out` on a
  line it cannot read, instead of skipping it silently. The README, the
  `plants.plt` schema comment and the integer-column validation comment no
  longer say that dev stops on this file with carbon off or ignores a failed
  line. The data is unchanged.
* A gfortran build of swatplus `5d5a7a53` ran the refdata Clayton project
  (2008–2010) with every file here swapped in and named in `file.cio`, once with
  `carbon = 2` and once with `carbon = 0`. Both runs completed with the same
  warnings as the `9ad57fee` run, SWAT+ opened every file but `salt.slt` and
  `metals.mtl`, and corn and soybean yields were nonzero in every harvest year
  (2008 corn 13.51 and 12.43 t/ha, 2009 soybean 3.23 and 3.28, 2010 corn 15.81
  and 17.60, carbon 2 and 0).
* `plant_parm_read.f90` is the only reader of these files that changed between
  `9ad57fee` and `5d5a7a53`.
* `metadata/schema_drift_waivers.json`: the `herb_perennial` review note is
  rechecked at `5d5a7a53`.

## 2026-12-13 — dev checked against swatplus dev 9ad57fee

* `manure_db.frt`: the 80 regional records with `np_`, `nw_`, `se_`, `sp_` and
  `sw_` names no longer end in an underscore (`np_bf_lq_` is now `np_bf_lq`),
  so each name equals its `org_min` record. swatplus `bce5372` (2026-12-01) made
  the same change in `refdata/Ames_sub1/manure_db.frt`, and the 80 lines now
  match that file byte for byte. swatplus `refdata/Clayton` still has the old
  names. No other file here names these records. `metadata/external_sources.json`
  records the new content hash.
* A gfortran build of swatplus `9ad57fee` ran the refdata Clayton project
  (2008–2010, `carbon = 2`) with every file here swapped in and named in
  `file.cio`. SWAT+ opened all but `salt.slt` and `metals.mtl` and completed
  the run. Apart from the two messages the stock project also prints, its
  warnings name only Clayton's own `mi_n` and `mi_p` fertilizers,
  which are not in `fertilizer.frt`, and the `sprinkler_ilm` irrigation
  records of `lum.dtl` (review note of 2026-11-28). Corn and soybean
  yields were nonzero in every harvest year.
* No reader of these files changed between `aa4179fe` and `9ad57fee`. Changes
  in that span alter how some values are used, not the file layouts:
  `pesticide.pes` `koc`, `mol_wt` and `ben_act_dep`, and the HRU pathogen
  routines, which now select `pathogens.pth` records by the names in
  `constituents.cs`.
* `plants.plt` is unchanged and was not reviewed against the plant growth and
  water uptake changes in swatplus dev since `aa4179fe`; the open swatplus
  pull request #387 covers that file.

## 2026-12-03 — manure records for sheep, goat and horse grazing (provisional)

* `manure_om.frt` and `manure_db.frt`: `us_sh_sd`, `us_gt_sd`, `us_hr_sd`
  appended (same order in both files), provisional proxies from ManureDB
  (University of Minnesota, 2026-11-30 snapshot): lab-submitted solid-class
  samples, all US regions pooled, medians on a dry-matter basis. Several values
  of the existing regional records are consistent with this method, but not
  all. Mineral N is ammonium only, a proxy for ammonium plus nitrate. The
  mineral share of phosphorus (sheep and goat 0.375, horse 0.25) is a
  provisional assumption taken from the `fertilizer.frt` fresh-manure records,
  because ManureDB reports total P only and the source of the existing shares
  is not recorded. Sheep and goat carbon rest on 9 and 8 samples. A Clayton
  grazing run on the SWAT+ release candidate deposits the expected N and P for
  all three. Basis: `docs/sources/2026-12-03_manure_sheep_goat_horse/`.
* `graze.ops`: the sheep, goat and horse records now name those records instead
  of `sheep_fr`, `goat_fr`, `horse_fr`, so they should deposit grazing manure on
  SWAT+ dev. Their descriptions now read `...-Solid_Manure_Proxy`
  (`Low_Prod_Horsed` corrected to `Low_Prod_Horses`).
* `metadata/external_sources.json`: content hashes of `manure_db.frt` and
  `manure_om.frt` updated; the previous hashes are kept as
  `upstream_baseline_sha256`, and the ManureDB archive is recorded.

## 2026-11-30 — plants.plt: integer columns and lignin columns

* `days_mat` and `yrs_mat` are now written as integers (`110`, not
  `110.00000`). SWAT+ reads both into Fortran integers, and a list-directed
  read rejects a decimal point, so every line failed from `days_mat` on. With
  carbon off, SWAT+ dev ignores that failure, so every plant ran on SWAT+
  default parameters without a warning (refdata Clayton, 2009 soybean:
  0.15 t/ha before, 3.64 t/ha after). `main` has the same formatting; it is
  not changed here.
* `avg_lig_frac`, `ab_lig_frac`, `bg_lig_frac` added as columns 54–56, the
  58-column layout SWAT+ dev needs with `codes.bsn` `carbon = 2`. SWAT+ dev
  stops on this file with carbon off. 121 plants take the lignin values in
  swatplus `aa4179fe` `refdata/Ames_sub1/plants.plt` (the same as Clayton).
  Of the other 144, 93 inherit their parent plant's values, 12 take the
  above-ground value from Peng et al. (2022, Frontiers in Plant Science
  13:926941) leaf-litter medians, and 39 use an analog plant; 11 are low
  confidence. Basis per plant: `docs/sources/2026-11-30_plants_lignin/`. Read test with carbon = 2: 2009 soybean 3.63 t/ha.
* Validation now checks that integer columns hold whole numbers without a
  decimal point (`integer` in the file schemas; `days_mat`, `yrs_mat`).
* The `plants.plt` schema-drift waiver is removed: the 58-column file matches
  the SWAT+ 62 artifact's column count.

## 2026-11-28 — dev checked against swatplus dev aa4179fe

* `transplant.plt` is now `transplant.ops`, the name SWAT+ has opened since
  swatplus `bab83f5` (2026-03-17); SWAT+ 62.0.0 still opened `transplant.plt`.
  Content is unchanged.
* A gfortran build of swatplus `aa4179fe` ran the refdata Clayton project with
  every file SWAT+ reads swapped in (all but `salt.slt` and `metals.mtl`). The
  run completed, but see 2026-11-30: `plants.plt` was not read correctly.
* `cal_parms.cal`: `usle_c` and `bank_exp` are renamed to `lmf_mat` and `w_yr`,
  the names SWAT+ dev's `cal_parm_select.f90` accepts. Their limits (0–1 and
  0–0.1) are provisional physical bounds, not calibrated values.
* `graze.ops`: SWAT+ dev reads the `fert` column as a `manure_db.frt` name. The
  dairy, beef and swine records now name `mw_da_sd`, `mw_bf_sd` and `mw_sw_sd`;
  sheep, goat and horse have no manure record and still apply no grazing manure
  on dev (review note).
* Review notes added for `lum.dtl` (records `sprinkler_ilm` and `biomass` are
  not in `irr.ops` / `harv.ops`; SWAT+ dev now warns about the irrigation
  ones) and for the `herb_perennial` plants in `plants.plt`.

## 2026-11-13 — plants.plt moves to the SWAT+ dev 55-column layout

* `plants.plt` now holds Jeff Arnold's updated plant database (email
  "plants.plt database", 2026-11-04) in the layout SWAT+ dev reads since
  `9360565` (2026-11-10): columns 28, 50, 52, 53 are `leaf_bm_fr`, `rt_depco`,
  `rsd_cov`, `bio_cov`, and `class` comes before `description`. 265 plants;
  `grbn` (green beans) is not in the new file and was removed. His email
  files are kept unchanged in
  [`docs/sources/2026-11-04_plants_plt_jeff_arnold/`](docs/sources/2026-11-04_plants_plt_jeff_arnold/README.md).
* Not yet in a SWAT+ release, and SWAT+ Editor v4.0.x still uses the 54-column
  layout, so `plants.plt` is not ready for `patch_editor_dataset.py` until the
  Editor's `plants_plt` table changes. See the plants.plt waiver.

## 2026-08-06 — Current workflow

### Repository and review workflow

* Moved the authoritative files to `database_files/` and consolidated schemas,
  metadata, scripts, tests, and detailed documentation under `internal/`.
* Retired the independent release/tag/ZIP pipeline. The maintained hand-off is
  now `internal/scripts/patch_editor_dataset.py`, which patches a copy of the
  Editor's current dataset for deliberate submission to `swatplus-editor`.
* Removed `database_changes.csv`, `compatibility_matrix.csv`, and their
  automation because Git commits, pull requests, and reviews already provide
  the record-level audit trail. `internal/CHANGELOG.md` remains a concise record
  of repository-wide events only.

### Data and Editor hand-off

* Corrected decision-table precision so deliberately offset boundary values in
  `scen_lu.dtl` and `flo_con.dtl` retain six decimal places.
* Verified the patch-and-submit workflow against the shipped Editor dataset.
  The patcher currently reads 24 official-dataset files: 20 map one-to-one to
  Editor tables and four `.dtl` files form one decision-table group. It leaves
  the seven supplemental files and the two excluded Editor tables untouched.
* Documented two Editor-side reader defects that prevent safe replacement of
  `septic_sep` and `cal_parms_cal`; both remain explicit exclusions until fixed
  upstream.

## 2026-08-05 — Bootstrap snapshot (metadata version 2026.2.0)

Authoritative reference database sourced from the official SWAT+ Editor
reference dataset.

### Data

* All core reference files are serialized verbatim from tables in the official
  SWAT+ Editor reference dataset (`swatplus_datasets.sqlite`, v4.0.0, SWAT+
  rev. 62) using SWAT+ Editor's own `fileio` writers, so each file matches, byte
  for byte, what the editor writes into a project. Per-file source table, record
  count, and checksum are recorded in `internal/metadata/bootstrap_sources.json`.
* Seven files that the official dataset does not carry are retained as
  supplemental in `internal/metadata/external_sources.json`: the direct-read databases
  `manure_db.frt`, `manure_om.frt`, `transplant.plt`, `puddle.ops`, and the
  example/unread-by-model files `metals.mtl`, `salt.slt`, `pathogens.pth`.

### Validation & tooling

* `internal/schemas/swatplus-62.0.0.json` — the SWAT+ source-derived
  description of every input database file (fields read, Fortran types, units),
  generated by `swatplus-doc-builder`.
* `internal/scripts/schema_sync.py` — compares the committed data against that
  schema and fails on drift not recorded in
  `internal/metadata/schema_drift_waivers.json`.
* `internal/scripts/schema_diff.py` — diffs two schema artifacts so adopting a
  new SWAT+ release is reviewed as a specific list of format changes.
* `internal/scripts/validate_database_files.py` — file-level validation (field
  counts, data types, header drift, manure cross-references, canonical
  filenames).
* Full unit + integration test suite under `internal/tests/`.

### Known schema-drift (waived, tracked)

* `plants.plt` — the official dataset omits the four SWAT+ 62 carbon-module tail
  columns (`meta_frac`/`str_frac`/`lig_frac`/`pl_class`), which are read
  conditionally and default otherwise. Waived until the editor dataset emits
  them. See `internal/metadata/schema_drift_waivers.json`.
* `pesticide.pes` — `pl_uptake` carries the editor's uniform `0.01` migration
  default rather than curated per-pesticide values (review note).

### Notes

* Source-file header versions are provenance only, not tested compatibility.
* No SQLite database is committed. The later maintainer workflow generates a
  patched copy outside the repository for review upstream; it does not change
  SWAT+ or SWAT+ Editor source code.
