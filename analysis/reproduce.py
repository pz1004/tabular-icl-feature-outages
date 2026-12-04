"""Reproduce and check the supplementary tables and outage-onset plot."""

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUPPLEMENT = ROOT / "supplement"


def verify_files():
    manifest = json.loads((ROOT / "SHA256.json").read_text(encoding="utf-8"))
    if not manifest:
        raise ValueError("The checksum inventory is empty")
    for name, expected in manifest.items():
        relative = Path(name)
        path = ROOT / relative
        if relative.is_absolute() or relative.as_posix() != name or path.resolve() != path:
            raise ValueError(f"Invalid path in checksum inventory: {name}")
        with path.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != expected:
            raise ValueError(f"File differs from its recorded SHA-256: {name}")
    return manifest


def check_primary_effects(tables):
    from aggregate import FAMILIES, MODELS, load

    keys = ["model", "family"]
    points = load(tables, "cohort-family").set_index(keys).donor_minus_projection
    sensitivity = load(tables, "registered-threshold-intervals").query("band == 0.02")
    effects = sensitivity.set_index(keys).effect
    expected = {(model, family) for model in MODELS for family in FAMILIES}
    if (
        not points.index.is_unique
        or not effects.index.is_unique
        or set(points.index) != expected
        or set(effects.index) != expected
        or not ((points - effects).abs() < 1e-12).all()
    ):
        raise ValueError("Primary effects disagree with the estimates from the mask summaries")
    return len(points)


def reproduce(output_dir=None):
    if output_dir is not None and (output_dir.exists() or output_dir.is_symlink()):
        raise FileExistsError(f"Choose a new output directory: {output_dir}")
    manifest = verify_files()
    os.environ["OPENBLAS_NUM_THREADS"] = "2"
    sys.dont_write_bytecode = True
    from aggregate import rebuild_tables
    from serving import render_serving_supplement

    with tempfile.TemporaryDirectory() as temporary:
        work = Path(temporary)
        os.environ["MPLCONFIGDIR"] = str(work / "matplotlib")
        from plot_onset import draw_figure

        results = work / "results"
        results.mkdir()
        tables = results / "tables"
        rebuild_tables(SUPPLEMENT / "evidence", tables)
        reference_dir = Path("supplement/tables")
        expected_tables = {
            Path(name).name for name in manifest if Path(name).parent == reference_dir
        }
        generated_tables = {entry.name for entry in tables.iterdir()}
        if len(generated_tables) != 18 or generated_tables != expected_tables:
            raise ValueError("The reconstructed and supplied table inventories differ")
        for name in sorted(generated_tables):
            if (tables / name).read_bytes() != (ROOT / reference_dir / name).read_bytes():
                raise ValueError(f"Reconstructed table differs: {name}")

        serving = render_serving_supplement(tables).encode("utf-8")
        if serving != (SUPPLEMENT / "serving-decisions.md").read_bytes():
            raise ValueError("Supplementary serving tables differ from reconstructed comparisons")
        primary_effects = check_primary_effects(tables)
        (results / "serving-decisions.md").write_bytes(serving)
        draw_figure(SUPPLEMENT / "comparisons", results / "onset-contrasts.pdf")
        if output_dir is not None:
            shutil.copytree(results, output_dir)

    return {
        "files_verified": len(manifest),
        "csv_tables_reproduced": len(generated_tables),
        "supplementary_serving_tables_reproduced": 2,
        "primary_effects_checked": primary_effects,
        "figures_generated": 1,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir", type=Path, help="Save reconstructed files to a new directory"
    )
    print(json.dumps(reproduce(parser.parse_args().output_dir), indent=2))
