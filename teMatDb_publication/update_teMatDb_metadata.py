"""Build or verify a metadata-only revision of teMatDb272.

Read the revised workbook's list sheet. Keep the original membership, column
order, numeric text and public viewer fields. The optional --viewer-root points
to a local teMatDb_no_solver checkout. No network or database access is needed.
"""
import argparse
import csv
import hashlib
import io
import zipfile
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
PUB = Path("teMatDb_publication")
BASE = PUB / "teMatDb272_dataset_20250515"
OLD = "_tematdb_v1.1.6_metadata-20250514"
SAMPLES = "teMatDb_samples.csv"
REPORT = "z_teMatDb_report.txt"
FILTER = Path("data_500_filter_table/crieria_10_10_10_10_20_20_results_filtered_scZT.csv")
MEASUREMENTS = {
    "teMatDb_rawTEPs.csv": (14717, "ed907cd16ec9c7be1cc36e8e242f152b41485247fd581009db96b9b0b95d690c"),
    "teMatDb_collocatedTEPs.csv": (56641, "cc0cc7d363106a3849c266a8230721e2657534c97a56ffbe9c8a3eb1aaaf6fd9"),
}

# For a later revision, review the cumulative changes relative to the 2025
# baseline. Update these settings and the workbook checksum after review.
VERSION = "v1.1.6b"
REVISION = date(2026, 12, 29)
WORKBOOK_SHA256 = "5421e8431827714d1214f333d1eaee776eaa202b3bce9e5c84b707869e924764"
APPROVED = {
    ("15", "Composition_by_element"),
    ("15", "Composition_detailed"),
    ("55", "Composition_by_element"),
    ("115", "label_of_targetZT_in_figure"),
}
NEW = f"_tematdb_{VERSION}_metadata-{REVISION:%Y%m%d}"
TARGET = PUB / f"teMatDb272_dataset_{REVISION:%Y%m%d}"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text_bytes(path):
    # Git checkouts on Windows may use CRLF. Compare canonical repository bytes.
    return path.read_bytes().replace(b"\r\n", b"\n")


def read_list(path):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = book["list"].values
        header = next(rows)
        require(len(set(header)) == len(header), "Duplicate list headers")
        table = {}
        for row in rows:
            values = dict(zip(header, row, strict=True))
            key = str(values["sample_id"])
            require(key.isdigit() and key not in table, f"Invalid or repeated ID {key}")
            table[key] = values
        require(len(table) == 424, f"Unexpected number of samples in {path}")
        return table
    finally:
        book.close()


def read_csv(data):
    return csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)


def matches(text, value):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        try:
            return Decimal(text) == Decimal(str(value))
        except InvalidOperation:
            return False
    return text == ("" if value is None else str(value))


def project(template, ids, width, original, revised, changes):
    """Use a known public schema. Never export additional workbook columns."""
    reader = read_csv(template)
    fields = reader.fieldnames
    require(len(fields) == len(set(fields)) == width, "Unexpected CSV header")
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    seen = set()
    for row in reader:
        key = row["sample_id"]
        require(key in ids and key not in seen, f"Unexpected or duplicate sample {key}")
        seen.add(key)
        for col in fields:
            require(matches(row[col], original[key][col]), f"Baseline mismatch at {key}, {col}")
            if (key, col) in changes:
                row[col] = revised[key][col]
        writer.writerow(row)
    require(seen == ids, "Missing sample IDs")
    encoding = "utf-8-sig" if template.startswith(b"\xef\xbb\xbf") else "utf-8"
    return out.getvalue().encode(encoding)


def load_inputs():
    path = ROOT / (NEW + ".xlsx")
    require(hashlib.sha256(path.read_bytes()).hexdigest() == WORKBOOK_SHA256,
            "Workbook differs from the reviewed revision")
    original = read_list(ROOT / (OLD + ".xlsx"))
    revised = read_list(path)
    require(original.keys() == revised.keys(), "Changed sample IDs")
    changes = {}
    for key, row in original.items():
        require(row.keys() == revised[key].keys(), "Changed metadata schema")
        for col, before in row.items():
            after = revised[key][col]
            if before != after:
                changes[key, col] = (before, after)
    require(changes.keys() == APPROVED, f"Unexpected changed fields: {list(changes)}")
    for (key, col), (before, after) in changes.items():
        require(isinstance(after, str) and after.strip(), f"Invalid value for {key}, {col}")
        print(f"{key} {col}: {before!r} -> {after!r}")
    return original, revised, changes


def make_bundle(original, revised, changes):
    selected = [row["sample_id"] for row in read_csv(text_bytes(ROOT / FILTER))
                if row["cri_product"] == "True"]
    ids = set(selected)
    require(len(selected) == len(ids) == 272, "Sc-ZT membership mismatch")
    require(len({revised[k]["DOI"] for k in ids}) == 262, "Unexpected DOI count")
    table = project(text_bytes(ROOT / BASE / SAMPLES), ids, 12, original, revised, changes)
    files = {SAMPLES: table}
    for name, (count, checksum) in MEASUREMENTS.items():
        data = text_bytes(ROOT / BASE / name)
        require(hashlib.sha256(data).hexdigest() == checksum, f"Modified source {name}")
        keys = [row["sample_id"] for row in read_csv(data)]
        require(len(keys) == count and set(keys) == ids, f"Invalid rows in {name}")
        files[name] = data

    lines = [
        f"teMatDb272 | Metadata {VERSION} | {REVISION.isoformat()}",
        f"Source: {NEW}.xlsx (list sheet)",
        "The 2025 sample selection, Sc-ZT results and transport data are unchanged.",
        "",
        "Metadata corrections by sample ID",
    ]
    for (key, col), (before, after) in changes.items():
        lines.append(f"  {key}  {col}: {before} -> {after}")
    lines.extend(["", "Original calculation report (2025-05-15)", ""])
    files[REPORT] = "\n".join(lines).encode() + text_bytes(ROOT / BASE / REPORT)
    return files


def archive(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(f"{TARGET.name}/{name}", (*REVISION.timetuple()[:3], 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
    return buffer.getvalue()


def check_zip(data, files):
    # ZIP compression can differ between Python builds. Check every payload.
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        expected = {f"{TARGET.name}/{name}": b for name, b in files.items()}
        require(sorted(z.namelist()) == sorted(expected), "Unexpected ZIP members")
        for name, contents in expected.items():
            require(z.read(name) == contents, f"ZIP mismatch in {name}")


def run(build, viewer_root):
    require(TARGET != BASE and NEW != OLD, "Choose a distinct revision")
    original, revised, changes = load_inputs()
    files = make_bundle(original, revised, changes)
    zip_path = TARGET.with_suffix(".zip")
    # Preserve a validated archive across platforms and both repositories.
    zipped = (ROOT / zip_path).read_bytes() if (ROOT / zip_path).exists() else archive(files)
    check_zip(zipped, files)
    outputs = {TARGET / name: data for name, data in files.items()}
    outputs[zip_path] = zipped
    targets = {ROOT / path: data for path, data in outputs.items()}
    if viewer_root is not None:
        viewer_root = viewer_root.resolve()
        require(viewer_root != ROOT, "Use a separate teMatDb_no_solver checkout")
        template = text_bytes(viewer_root / (OLD + ".csv"))
        viewer = project(template, set(revised), 25, original, revised, changes)
        targets.update({viewer_root / path: data for path, data in outputs.items()})
        targets[viewer_root / (NEW + ".csv")] = viewer
        targets[viewer_root / (NEW + ".xlsx")] = (ROOT / (NEW + ".xlsx")).read_bytes()

    # Preflight both checkouts. Never overwrite an existing, different file.
    missing = []
    for path, data in targets.items():
        if not path.exists():
            missing.append(path)
            continue
        actual = text_bytes(path) if path.suffix in (".csv", ".txt") else path.read_bytes()
        require(actual == data, f"Unexpected contents: {path}")
    if missing and not build:
        raise ValueError(f"Missing file: {missing[0]}")
    for path in missing:
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as f:
            f.write(targets[path])
        require(path.read_bytes() == targets[path], f"Write failed: {path}")
    print(f"Verified {VERSION}: 272 samples, 262 DOIs, 14717 raw points, 56641 grid rows.")
    print(f"Verified {len(targets)} files. Created {len(missing)}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Read and verify without writing")
    mode.add_argument("--build", action="store_true", help="Create missing revision files")
    parser.add_argument("--viewer-root", type=Path, help="Also process a teMatDb_no_solver checkout")
    args = parser.parse_args()
    try:
        run(args.build, args.viewer_root)
    except (ValueError, OSError, KeyError, csv.Error, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Metadata verification failed: {exc}\n")
