#!/usr/bin/env python3
"""Validate the authoritative reference database (self-contained).

Runs entirely within this repository; it never requires SWAT+ or SWAT+ Editor.
Validation errors report: filename, record name, line number, reason, e.g.

    ERROR: fire.ops, line 8, record tree_low: duplicate record name

Checks (spec section 21):
  1  every available file exists
  2  unavailable files do not fail
  3  files are not empty
  4  no unresolved git merge markers
  5  headers can be read
  6  required record names are not blank
  7  record names are unique within a name-keyed file
  8  field counts match where a schema is defined
  9  numeric fields are numeric where a schema defines them; integer fields
     (read into Fortran integers) hold whole numbers without a decimal point
  10 filename case matches the manifest
  11 fire.ops present (burn.ops rejected)
  12 canonical pesticide filename (pesticide.pes) enforced
  13 bootstrap checksums match (with --verify-bootstrap-checksums)
  14 manure_db.frt org_min references resolve to manure_om.frt
  15 available manure files are non-empty
  16 no SQLite database committed as an authoritative source
  17 manifest and provenance records agree

Usage:
    python internal/scripts/validate_database_files.py [--repo-root .] \
        [--verify-bootstrap-checksums]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from swat_common import (  # noqa: E402
    find_merge_markers, is_integer, is_number, parse_decision_file,
    parse_name_keyed_table, sha256_file,
)
from swat_config import (  # noqa: E402
    DATABASE_FILES_DIR, EXPECTED_BY_NAME, FILE_SCHEMAS, FMT_CONSTANTS,
    FMT_DECISION, MANURE_DB_FILE, MANURE_DB_ORGMIN_COLUMN, MANURE_OM_FILE,
    METADATA_DIR, NAME_KEYED_FORMATS,
)


VALID_STATUSES = {"available", "needs_review", "unavailable", "excluded", "deprecated"}


class Problems:
    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, filename, reason, record=None, line=None):
        loc = f"{filename}"
        if line is not None:
            loc += f", line {line}"
        if record is not None:
            loc += f", record {record}"
        self.errors.append(f"ERROR: {loc}: {reason}")

    def warn(self, filename, reason):
        self.warnings.append(f"WARNING: {filename}: {reason}")


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def validate(repo_root: str | Path, verify_bootstrap_checksums=False) -> Problems:
    repo_root = Path(repo_root)
    db_dir = repo_root / DATABASE_FILES_DIR
    meta = repo_root / METADATA_DIR
    P = Problems()

    manifest = _load(meta / "database_manifest.json")
    if manifest is None:
        P.err("database_manifest.json", "manifest missing")
        return P
    bootstrap = _load(meta / "bootstrap_sources.json") or {"files": []}
    external = _load(meta / "external_sources.json") or {"files": []}

    manifest_entries = manifest.get("files", [])
    named_entries = [f for f in manifest_entries
                     if isinstance(f, dict) and f.get("name")]
    if len(named_entries) != len(manifest_entries):
        P.err("database_manifest.json", "every manifest entry must have a name")

    manifest_names = [f["name"] for f in named_entries]
    for name in sorted({n for n in manifest_names if manifest_names.count(n) > 1}):
        P.err(name or "database_manifest.json", "duplicate manifest entry")

    manifest_files = {f["name"]: f for f in named_entries}
    expected_names = set(EXPECTED_BY_NAME)
    actual_names = {p.name for p in db_dir.iterdir()} if db_dir.is_dir() else set()

    for name in sorted(expected_names - set(manifest_files)):
        P.err(name, "expected file is missing from the manifest")
    for name in sorted(set(manifest_files) - expected_names):
        P.err(name, "manifest entry is not defined in EXPECTED_FILES")
    for name in sorted(actual_names - set(manifest_files)):
        P.err(name, "file is not listed in the manifest")

    for name, entry in manifest_files.items():
        status = entry.get("status")
        if status not in VALID_STATUSES:
            P.err(name, f"invalid manifest status {status!r}")

        spec = EXPECTED_BY_NAME.get(name)
        if spec is None:
            continue
        expected_required = spec["required"]
        if entry.get("required") is not expected_required:
            P.err(name, f"manifest required={entry.get('required')!r} does not "
                        f"match EXPECTED_FILES required={expected_required}")
        if expected_required and status not in ("available", "needs_review"):
            P.err(name, f"required file cannot have status {status!r}")

    # (16) no committed SQLite as authoritative source
    for p in db_dir.glob("*"):
        if p.suffix.lower() in (".sqlite", ".sqlite3", ".db"):
            P.err(p.name, "SQLite database must not be committed as an "
                          "authoritative source")

    # (11) burn.ops rejected / fire.ops required
    if (db_dir / "burn.ops").exists():
        P.err("burn.ops", "use fire.ops, not burn.ops")
    fire = manifest_files.get("fire.ops")
    if fire and fire["status"] in ("available", "needs_review") \
            and not (db_dir / "fire.ops").exists():
        P.err("fire.ops", "fire.ops marked available but missing")

    # (12) canonical pesticide filename
    if (db_dir / "pesticide.pst").exists():
        P.err("pesticide.pst", "canonical text filename is pesticide.pes")

    # per-file checks
    for name, entry in manifest_files.items():
        status = entry.get("status")
        path = db_dir / name

        # (1)(2) availability
        if status in ("available", "needs_review"):
            if not path.is_file():
                P.err(name, f"marked {status} but file is missing")
                continue
        else:
            # unavailable/excluded/deprecated -> absence is fine
            if not path.is_file():
                continue

        # (10) exact filename case
        actual = actual_names
        if name not in actual:
            # case-only mismatch?
            lowmap = {n.lower(): n for n in actual}
            if name.lower() in lowmap:
                P.err(name, f"filename case mismatch: found {lowmap[name.lower()]}")
            continue

        text = path.read_text(encoding="utf-8", errors="replace")
        # (3) non-empty
        if text.strip() == "":
            P.err(name, "file is empty")
            continue
        # (4) merge markers
        for ln in find_merge_markers(text):
            P.err(name, "unresolved git merge marker", line=ln)

        spec = EXPECTED_BY_NAME.get(name)
        fmt = spec["fmt"] if spec else "flat_named"

        if fmt == FMT_DECISION:
            _check_decision(P, name, path)
        elif fmt == FMT_CONSTANTS:
            _check_constants(P, name, text)
        elif fmt in NAME_KEYED_FORMATS:
            _check_name_keyed(P, name, path, fmt)

    # (14)(15) manure cross-reference
    _check_manure(P, db_dir, manifest_files)

    # (17) manifest and provenance agree
    _check_provenance_agreement(P, manifest_files, bootstrap, external, db_dir)

    # (13) bootstrap checksums
    if verify_bootstrap_checksums:
        for e in bootstrap.get("files", []):
            fp = db_dir / e["file_name"]
            if fp.is_file():
                cur = sha256_file(fp)
                if cur != e["content_sha256"]:
                    P.err(e["file_name"],
                          f"bootstrap checksum mismatch "
                          f"(recorded {e['content_sha256'][:12]}…, "
                          f"current {cur[:12]}…)")

    return P


def _check_name_keyed(P: Problems, name: str, path: Path, fmt: str) -> None:
    schema = FILE_SCHEMAS.get(name)
    cols = schema["columns"] if schema else None
    table = parse_name_keyed_table(path, fmt, cols)

    # Anything the parser could not make sense of structurally (e.g. no
    # recognizable column-header row) is a hard error: the read scheme is
    # broken, so every downstream row check would be meaningless.
    for problem in table.problems:
        P.err(name, problem)

    # The column header is itself validated against the schema.  This is what
    # catches a file whose format changed out from under us -- an upstream
    # SWAT+ release adding/removing/renaming a column, or a corrupted header --
    # which per-row field counts alone cannot see (a trailing free-text column
    # has no upper bound, so extra columns would otherwise pass silently).
    if schema and table.columns and table.columns != cols:
        detail = _describe_header_drift(cols, table.columns)
        P.err(name,
              f"column header does not match the expected schema: {detail}. "
              "If SWAT+ changed this file's format, update FILE_SCHEMAS for "
              "the new SWAT+ release and describe it in the pull request.",
              line=table.column_header_line_no)
        return  # per-row checks against a stale schema would be noise

    # (5) header readable -> parse_name_keyed_table already read line 0
    seen: dict[str, int] = {}
    for rec in table.records:
        # (6) blank record name (an empty or 'null' key is effectively unnamed)
        if rec.name.strip() == "" or rec.name.strip().lower() == "null":
            P.err(name, "blank or 'null' record name", line=rec.line_no)
            continue
        # (7) duplicate record name
        if rec.name in seen:
            P.err(name, "duplicate record name", record=rec.name, line=rec.line_no)
        else:
            seen[rec.name] = rec.line_no

        if schema:
            # (8) field count.  A trailing free-text column (text_tail) may
            # contain spaces *or* be left empty -- e.g. every row of fire.ops
            # omits its description, while urban.urb has descriptions that
            # contain a space.  So the tail column is optional and unbounded:
            # require at least len(cols) - 1 tokens.  Fixed-width files must
            # match their column count exactly.
            text_tail = schema.get("text_tail", False)
            n_fields = len(rec.fields)
            min_fields = len(cols) - 1 if text_tail else len(cols)
            bad_count = (n_fields < min_fields) if text_tail \
                else (n_fields != len(cols))
            if bad_count:
                rel = "at least " if text_tail else ""
                P.err(name,
                      f"expected {rel}{min_fields} fields, found {n_fields}",
                      record=rec.name, line=rec.line_no)
                continue
            # (9) numeric fields
            for idx in schema["numeric"]:
                if idx < len(rec.fields) and not is_number(rec.fields[idx]):
                    P.err(name,
                          f"non-numeric value '{rec.fields[idx]}' in column "
                          f"'{cols[idx]}'", record=rec.name, line=rec.line_no)
            # (9) integer fields: a list-directed Fortran read of '110.00000'
            # into an integer fails. SWAT+ dev's plant reader stops on that line
            # since swatplus #387 (6cdf52a); before, with carbon off, it ignored
            # the failure and kept defaults for the rest of the line
            for idx in schema.get("integer", []):
                if idx < len(rec.fields) and not is_integer(rec.fields[idx]):
                    P.err(name,
                          f"non-integer value '{rec.fields[idx]}' in integer column "
                          f"'{cols[idx]}' (write it without a decimal point)",
                          record=rec.name, line=rec.line_no)

    if not table.records:
        P.warn(name, "no data records parsed")

    # count-prefixed: declared count vs actual
    if table.count_declared is not None \
            and table.count_declared != len(table.records):
        P.err(name, f"declared record count {table.count_declared} != "
                    f"{len(table.records)} parsed records")


def _describe_header_drift(expected: list[str], found: list[str]) -> str:
    """Summarize how a file's header row differs from its schema.

    Kept short on purpose -- plants.plt has 57 columns, so dumping both lists
    would bury the actual difference.
    """
    if len(expected) != len(found):
        added = [c for c in found if c not in expected]
        removed = [c for c in expected if c not in found]
        bits = [f"expected {len(expected)} columns, found {len(found)}"]
        if added:
            bits.append(f"new: {added[:5]}")
        if removed:
            bits.append(f"missing: {removed[:5]}")
        return "; ".join(bits)
    for i, (e, f) in enumerate(zip(expected, found)):
        if e != f:
            return f"column {i} renamed {e!r} -> {f!r}"
    return "headers differ"


def _check_decision(P: Problems, name: str, path: Path) -> None:
    parsed = parse_decision_file(path)
    for problem in parsed.problems:
        P.err(name, problem.reason, line=problem.line_no)

    seen: dict[str, int] = {}
    for t in parsed.tables:
        if t.name.strip() == "":
            P.err(name, "blank decision-table name", line=t.name_line_no)
        if t.name in seen:
            P.err(name, "duplicate decision-table name",
                  record=t.name, line=t.name_line_no)
        else:
            seen[t.name] = t.name_line_no
        for label, val in (("conds", t.conds), ("alts", t.alts), ("acts", t.acts)):
            if val < 0:
                P.err(name, f"negative {label} count ({val})",
                      record=t.name, line=t.name_line_no)
    if not parsed.tables:
        P.err(name, "no decision tables parsed")
    if parsed.declared_count is None:
        P.err(name, "decision-table count is missing")
    elif parsed.declared_count != len(parsed.tables):
        P.err(name, f"declared table count {parsed.declared_count} != "
                    f"{len(parsed.tables)} parsed tables")


def _check_constants(P: Problems, name: str, text: str) -> None:
    # Light structural check: must have a title line and at least one data line.
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if len(lines) < 2:
        P.err(name, "constants file has too few lines")


def _check_manure(P: Problems, db_dir: Path, manifest_files: dict) -> None:
    db_path = db_dir / MANURE_DB_FILE
    om_path = db_dir / MANURE_OM_FILE
    db_entry = manifest_files.get(MANURE_DB_FILE)
    om_entry = manifest_files.get(MANURE_OM_FILE)

    # (15) available manure files non-empty
    for entry, p in ((db_entry, db_path), (om_entry, om_path)):
        if entry and entry["status"] in ("available", "needs_review"):
            if not p.is_file() or p.read_text(errors="replace").strip() == "":
                P.err(p.name, "manure file is required/available but empty or missing")

    if not (db_path.is_file() and om_path.is_file()):
        return

    om_table = parse_name_keyed_table(om_path, "flat_named",
                                      FILE_SCHEMAS[MANURE_OM_FILE]["columns"])
    om_names = {r.name for r in om_table.records}

    db_table = parse_name_keyed_table(db_path, "flat_named",
                                      FILE_SCHEMAS[MANURE_DB_FILE]["columns"])
    cols = FILE_SCHEMAS[MANURE_DB_FILE]["columns"]
    om_idx = cols.index(MANURE_DB_ORGMIN_COLUMN)
    # (14) each org_min reference resolves
    for rec in db_table.records:
        if om_idx < len(rec.fields):
            ref = rec.fields[om_idx]
            if ref.lower() != "null" and ref not in om_names:
                P.err(MANURE_DB_FILE,
                      f"org_min reference '{ref}' not found in {MANURE_OM_FILE}",
                      record=rec.name, line=rec.line_no)


def _check_provenance_agreement(P, manifest_files, bootstrap, external, db_dir):
    boot_names = {e["file_name"] for e in bootstrap.get("files", [])}
    ext_names = {e["file_name"] for e in external.get("files", [])}
    for name, entry in manifest_files.items():
        if entry["status"] not in ("available", "needs_review"):
            continue
        bpk = entry.get("bootstrap_provenance_key")
        epk = entry.get("external_provenance_key")
        if bpk is None and epk is None:
            P.err(name, "available file has no provenance record "
                        "(neither bootstrap nor external)")
        if bpk and name not in boot_names:
            P.err(name, "manifest cites bootstrap provenance but none recorded")
        if epk and name not in ext_names:
            P.err(name, "manifest cites external provenance but none recorded")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo-root", default=".")
    ap.add_argument("--verify-bootstrap-checksums", action="store_true")
    args = ap.parse_args(argv)

    P = validate(args.repo_root, args.verify_bootstrap_checksums)
    for w in P.warnings:
        print(w)
    for e in P.errors:
        print(e)
    if P.errors:
        print(f"\nFAILED: {len(P.errors)} error(s), {len(P.warnings)} warning(s)")
        return 1
    print(f"OK: validation passed ({len(P.warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
