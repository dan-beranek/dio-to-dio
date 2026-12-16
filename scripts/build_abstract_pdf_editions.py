#!/usr/bin/env python3
"""Build clearly labelled supplementary PDF editions for post-generation Abstracts.

Original report PDFs are never changed. The new editions are rendered from the
authoritative Markdown source plus a visible publication note injected into a
temporary copy; the temporary file is discarded after generation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METADATA_PATH = ROOT / "metadata" / "analyses.json"


def fail(message: str) -> None:
    raise SystemExit(f"ERROR: {message}")


def normalized_pdf_text(path: Path) -> str:
    result = subprocess.run(
        ["pdftotext", "-layout", str(path), "-"],
        check=True,
        text=True,
        capture_output=True,
        encoding="utf-8",
    )
    text = unicodedata.normalize("NFKC", result.stdout)
    return " ".join(text.split())


def validate_existing_pdf(path: Path, edition: dict) -> bool:
    if not path.is_file() or path.stat().st_size < 1000:
        return False
    try:
        text = normalized_pdf_text(path)
    except (OSError, subprocess.CalledProcessError, UnicodeError):
        return False
    required = (
        "Supplementary PDF edition",
        "Publication note",
        "Abstract",
        edition["abstract_verification_phrase"],
    )
    return all(item in text for item in required)


def create_edition(record: dict, edition: dict, force: bool) -> None:
    source = ROOT / record["markdown"]
    output = ROOT / edition["path"]
    pdf_dir = ROOT / "reports" / "pdf"

    if not source.is_file():
        fail(f"Missing Markdown source: {source}")
    if output.parent != pdf_dir or output.suffix.lower() != ".pdf":
        fail(f"Supplementary PDF path must be directly under reports/pdf/: {output}")
    if not edition.get("notice") or not edition.get("abstract_verification_phrase"):
        fail(f"{record['id']}: edition notice and Abstract verification phrase are required.")

    source_text = source.read_text(encoding="utf-8")
    abstract_heading = re.search(r"(?m)^## Abstract\s*$", source_text)
    if abstract_heading is None:
        fail(f"{record['id']}: source Markdown has no level-two Abstract heading.")

    notice = (
        f"> **Publication note — Supplementary PDF edition "
        f"({edition['generated_on']}).**\n"
        f"> {edition['notice']}\n\n"
    )
    derived_text = (
        source_text[:abstract_heading.start()]
        + notice
        + source_text[abstract_heading.start():]
    )
    # Use portable TeX Live defaults for the supplementary edition instead
    # of relying on the Libertinus family being installed on every runner.
    derived_text = re.sub(
        r"(?m)^mainfont:[^\\n]*\\n",
        "mainfont: Latin Modern Roman\\n",
        derived_text,
    )
    derived_text = re.sub(
        r"(?m)^mathfont:[^\\n]*\\n",
        "",
        derived_text,
    )
    # The reports contain no CJK characters; remove their optional CJK
    # font declarations so the supplementary build needs only standard TeX Live.
    derived_text = re.sub(
        r"(?m)^[ \t]*\\usepackage\{xeCJK\}[ \t]*\r?\n",
        "",
        derived_text,
    )
    derived_text = re.sub(
        r"(?m)^[ \t]*\\setCJKmainfont\{Noto Sans SC\}[ \t]*\r?\n",
        "",
        derived_text,
    )

    if output.exists() and not force:
        if validate_existing_pdf(output, edition):
            print(f"VALID  {edition['path']} ({output.stat().st_size:,} bytes)")
            return
        fail(
            f"Existing PDF edition failed content verification: {edition['path']}. "
            "Use --force only when intentionally regenerating it."
        )

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="dio-abstract-pdf-") as temp_dir:
        temp_source = Path(temp_dir) / source.name
        temp_source.write_text(derived_text, encoding="utf-8", newline="\n")
        env = os.environ.copy()
        env["SOURCE_DATE_EPOCH"] = str(1_797_379_200)  # 2026-12-16 00:00:00 UTC
        command = [
            "pandoc",
            "--pdf-engine=xelatex",
            "--from=markdown+raw_tex+yaml_metadata_block+pipe_tables",
            str(temp_source),
            "--output",
            str(output),
        ]
        result = subprocess.run(
            command,
            cwd=ROOT,
            env=env,
            text=True,
            capture_output=True,
            encoding="utf-8",
        )
        if result.returncode:
            fail(
                f"Pandoc failed for {edition['path']} (exit {result.returncode}):\n"
                + result.stdout[-8000:]
                + result.stderr[-16000:]
            )

    if not validate_existing_pdf(output, edition):
        output.unlink(missing_ok=True)
        fail(f"Generated PDF failed text/content verification: {edition['path']}")

    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    print(f"BUILT  {edition['path']} ({output.stat().st_size:,} bytes; SHA-256 {digest})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--force",
        action="store_true",
        help="Regenerate supplementary PDF editions even when a valid file already exists.",
    )
    args = parser.parse_args()

    for executable in ("pandoc", "xelatex", "pdftotext"):
        if shutil.which(executable) is None:
            fail(f"Required executable is missing: {executable}")

    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    editions_built = 0
    for record in metadata.get("analyses", []):
        for edition in record.get("pdf_editions", []):
            create_edition(record, edition, args.force)
            editions_built += 1

    print(f"Verified {editions_built} supplementary PDF edition(s).")


if __name__ == "__main__":
    main()
