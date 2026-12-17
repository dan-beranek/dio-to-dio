#!/usr/bin/env python3
"""Build the DIO to DIO static portfolio from unchanged Markdown/PDF sources."""
from __future__ import annotations
import argparse, hashlib, html, json, re, shutil, subprocess, sys, urllib.request
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import quote, urljoin

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site"
CATALOGUE_START = "<!-- ANALYSIS_CATALOGUE:START -->"
CATALOGUE_END = "<!-- ANALYSIS_CATALOGUE:END -->"
PANDOC_FROM = (
    "markdown+yaml_metadata_block+raw_tex+raw_html+pipe_tables+"
    "fenced_code_attributes+tex_math_dollars+footnotes+task_lists"
)

def fail(message: str) -> None:
    print(f"BUILD ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)

def safe_relative(raw: str) -> Path:
    path = Path(raw)
    if path.is_absolute() or ".." in path.parts:
        fail(f"Unsafe repository path in metadata: {raw}")
    return path

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()



def extract_abstract_source(markdown_path: Path) -> tuple[str, str]:
    """Return a verbatim Abstract or flat Executive Summary section from Markdown."""
    source = markdown_path.read_text(encoding="utf-8")
    source = re.sub(r"\A---\r?\n[\s\S]*?\r?\n---\s*", "", source, count=1)
    lines = source.splitlines()
    heading_pattern = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
    matches = []
    for index, line in enumerate(lines):
        match = heading_pattern.match(line)
        if match:
            title = re.sub(r"^\d+(?:\.\d+)*(?:[.)])?\s+", "", match.group(2)).strip().casefold()
            if title in {"abstract", "executive summary"}:
                matches.append((index, len(match.group(1)), title, match.group(2)))

    if not matches:
        fail(f"{markdown_path.name}: no Abstract or Executive Summary heading is available for the PDF edition.")
    start_index, level, title, source_heading = matches[0]
    end_index = len(lines)
    marker_index = next(
        (
            index for index in range(start_index + 1, len(lines))
            if "<!-- abstract:end -->" in lines[index]
        ),
        None
    )
    nested = False
    if marker_index is not None:
        end_index = marker_index
    else:
        for index in range(start_index + 1, len(lines)):
            match = heading_pattern.match(lines[index])
            if not match:
                continue
            heading_level = len(match.group(1))
            if heading_level <= level:
                end_index = index
                break
            nested = True

    if nested:
        fail(
            f"{markdown_path.name}: the source summary is structurally nested; "
            "a separate model-authored Abstract is required before generating a PDF edition."
        )

    body = "\n".join(lines[start_index + 1:end_index]).strip()
    if not body:
        fail(f"{markdown_path.name}: the Abstract/Executive Summary section is empty.")
    if any(
        line.lstrip().startswith(("|", "![", chr(96) * 3, "~~~"))
        for line in body.splitlines()
    ):
        fail(
            f"{markdown_path.name}: the summary contains a table, image, or code block "
            "that requires a dedicated PDF abstraction."
        )
    return body, title


def markdown_inline_to_reportlab(value: str) -> str:
    """Convert the small inline-Markdown subset used by report abstracts to ReportLab markup."""
    value = html.escape(value.strip(), quote=False)
    value = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
        r'<link href="\2" color="#355da8">\1</link>',
        value
    )
    value = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", value)
    return value


def create_abstract_pdf_edition(record: dict, markdown_path: Path, original_pdf_path: Path, output_dir: Path) -> dict:
    """Prepend a clearly identified Abstract sheet and retain the original PDF as the report body."""
    try:
        from io import BytesIO
        from pypdf import PdfReader, PdfWriter
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_LEFT
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.platypus import Paragraph, SimpleDocTemplate
    except ImportError as exc:
        fail(f"PDF abstract editions require pypdf and reportlab: {exc}")

    from reportlab.platypus import Spacer

    abstract_text, source_heading = extract_abstract_source(markdown_path)
    original_sha256 = sha256(original_pdf_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    target_path = output_dir / f"{Path(record['pdf']).stem}-abstract-edition.pdf"

    font_root = Path("/usr/share/fonts/truetype/dejavu")
    regular_font = font_root / "DejaVuSans.ttf"
    bold_font = font_root / "DejaVuSans-Bold.ttf"
    mono_font = font_root / "DejaVuSansMono.ttf"
    if not regular_font.is_file() or not bold_font.is_file() or not mono_font.is_file():
        fail("PDF abstract editions require DejaVu Sans fonts (install fonts-dejavu-core).")
    if "DIOBody" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("DIOBody", str(regular_font)))
        pdfmetrics.registerFont(TTFont("DIOBodyBold", str(bold_font)))
        pdfmetrics.registerFont(TTFont("DIOCode", str(mono_font)))
        pdfmetrics.registerFontFamily(
            "DIOBody",
            normal="DIOBody",
            bold="DIOBodyBold",
            italic="DIOBody",
            boldItalic="DIOBodyBold"
        )

    styles = {
        "eyebrow": ParagraphStyle(
            "DIOEyebrow", fontName="DIOBodyBold", fontSize=8, leading=11,
            textColor=colors.HexColor("#53617a"), spaceAfter=8
        ),
        "title": ParagraphStyle(
            "DIOTitle", fontName="DIOBodyBold", fontSize=21, leading=27,
            textColor=colors.HexColor("#080b12"), spaceAfter=10
        ),
        "author": ParagraphStyle(
            "DIOAuthor", fontName="DIOBody", fontSize=10, leading=14,
            textColor=colors.HexColor("#4e5868"), spaceAfter=20
        ),
        "heading": ParagraphStyle(
            "DIOAbstractHeading", fontName="DIOBodyBold", fontSize=15,
            leading=20, textColor=colors.HexColor("#080b12"), spaceBefore=2,
            spaceAfter=12, keepWithNext=True
        ),
        "body": ParagraphStyle(
            "DIOAbstractBody", fontName="DIOBody", fontSize=10.4,
            leading=15.4, textColor=colors.HexColor("#151a24"),
            alignment=TA_LEFT, spaceAfter=9, allowWidows=0, allowOrphans=0
        ),
        "bullet": ParagraphStyle(
            "DIOAbstractBullet", fontName="DIOBody", fontSize=10.4,
            leading=15.4, textColor=colors.HexColor("#151a24"),
            leftIndent=16, firstLineIndent=-10, spaceAfter=6
        ),
        "note_heading": ParagraphStyle(
            "DIONoteHeading", fontName="DIOBodyBold", fontSize=8,
            leading=11, textColor=colors.HexColor("#53617a"),
            spaceBefore=14, spaceAfter=4
        ),
        "note": ParagraphStyle(
            "DIONote", fontName="DIOBody", fontSize=8, leading=11.5,
            textColor=colors.HexColor("#596273"), spaceAfter=5
        )
    }

    story = [
        Paragraph(html.escape(record["model"].upper()) + " · RESEARCH REPORT", styles["eyebrow"]),
        Paragraph(html.escape(record["title"]), styles["title"]),
        Paragraph("Daniel Beránek", styles["author"]),
        Paragraph("Abstract", styles["heading"])
    ]

    paragraph_lines = []

    def flush_paragraph() -> None:
        if paragraph_lines:
            joined = " ".join(line.strip() for line in paragraph_lines)
            if joined:
                story.append(Paragraph(markdown_inline_to_reportlab(joined), styles["body"]))
            paragraph_lines.clear()

    for line in abstract_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped in {"---", "***", "___"}:
            flush_paragraph()
            continue
        if stripped.startswith(("~~~", "|", "![", "<")) or stripped.startswith(chr(96) * 3):
            fail(f"{markdown_path.name}: unsupported block in Abstract PDF edition: {stripped[:60]!r}")
        bullet = re.match(r"^[-*+]\s+(.*)$", stripped)
        numbered = re.match(r"^(\d+[.)])\s+(.*)$", stripped)
        if bullet or numbered:
            flush_paragraph()
            content = bullet.group(1) if bullet else numbered.group(2)
            bullet_text = "•" if bullet else numbered.group(1)
            story.append(Paragraph(markdown_inline_to_reportlab(content), styles["bullet"], bulletText=bullet_text))
            continue
        paragraph_lines.append(stripped)
    flush_paragraph()

    if len(story) <= 4:
        fail(f"{markdown_path.name}: no readable abstract paragraphs could be rendered.")

    if source_heading == "executive summary":
        provenance_note = (
            "Source: the report's original Executive Summary, reused verbatim and presented "
            "as Abstract for this publication edition. The original Executive Summary remains "
            "in the separately preserved original report PDF."
        )
    else:
        provenance = record.get("abstract_provenance", "").strip()
        provenance_note = (
            "Source: a separate post-generation Abstract added to the Markdown source. "
            + (provenance if provenance else "The Abstract is part of the report's original source.")
        )
    publication_note = (
        "This PDF edition adds the Abstract as front matter. The original report PDF follows "
        "after the Abstract page(s) and is also available as a separate download. The original "
        "source PDF file is not modified."
    )
    story.extend([
        Paragraph("Abstract provenance", styles["note_heading"]),
        Paragraph(markdown_inline_to_reportlab(provenance_note), styles["note"]),
        Paragraph(markdown_inline_to_reportlab(publication_note), styles["note"])
    ])

    abstract_buffer = BytesIO()
    doc = SimpleDocTemplate(
        abstract_buffer, pagesize=A4,
        rightMargin=25 * mm, leftMargin=25 * mm,
        topMargin=25 * mm, bottomMargin=27 * mm,
        title=record["title"] + " — Abstract edition",
        author="Daniel Beránek",
        subject="Abstract front matter followed by the original report PDF"
    )

    def draw_page(canvas, document) -> None:
        width, height = A4
        canvas.saveState()
        canvas.setFillColor(colors.HexColor("#080b12"))
        canvas.rect(0, height - 14 * mm, width, 14 * mm, stroke=0, fill=1)
        canvas.setFillColor(colors.white)
        canvas.setFont("DIOBodyBold", 8)
        canvas.drawString(25 * mm, height - 9 * mm, "DIO TO DIO")
        canvas.setFont("DIOBody", 7)
        canvas.drawRightString(width - 25 * mm, height - 9 * mm, "ABSTRACT EDITION")
        canvas.setStrokeColor(colors.HexColor("#8eabff"))
        canvas.setLineWidth(0.7)
        canvas.line(25 * mm, 18 * mm, width - 25 * mm, 18 * mm)
        canvas.setFillColor(colors.HexColor("#697386"))
        canvas.setFont("DIOBody", 7)
        canvas.drawString(25 * mm, 10 * mm, "16 December 2026 · Original report PDF follows")
        canvas.drawRightString(width - 25 * mm, 10 * mm, f"Page {document.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=draw_page, onLaterPages=draw_page)
    abstract_buffer.seek(0)
    abstract_reader = PdfReader(abstract_buffer, strict=False)
    original_reader = PdfReader(str(original_pdf_path), strict=False)
    if not abstract_reader.pages or not original_reader.pages:
        fail(f"{record['id']}: cannot create an Abstract edition from an empty PDF.")
    abstract_page_count = len(abstract_reader.pages)
    original_page_count = len(original_reader.pages)

    writer = PdfWriter()
    writer.append(abstract_reader)
    writer.append(str(original_pdf_path))
    writer.add_metadata({
        "/Title": record["title"] + " — Abstract edition",
        "/Author": "Daniel Beránek",
        "/Subject": "Adds a separately identified Abstract before the original report PDF.",
        "/Keywords": "DIO; ODI; Abstract edition; original report preserved"
    })
    with target_path.open("wb") as handle:
        writer.write(handle)

    edition_reader = PdfReader(str(target_path), strict=False)
    if len(edition_reader.pages) != abstract_page_count + original_page_count:
        fail(f"{record['id']}: Abstract edition page count does not match the inserted front matter plus original PDF.")
    first_page_text = edition_reader.pages[0].extract_text() or ""
    if "Abstract" not in first_page_text or "DIO TO DIO" not in first_page_text:
        fail(f"{record['id']}: generated Abstract edition has missing first-page text.")
    if sha256(original_pdf_path) != original_sha256:
        fail(f"{record['id']}: original PDF changed while generating its Abstract edition.")

    return {
        "record_id": record["id"],
        "model": record["model"],
        "abstract_edition_pdf": "sources/pdf/" + target_path.name,
        "original_pdf_sha256": original_sha256,
        "abstract_edition_pdf_sha256": sha256(target_path),
        "abstract_source_heading": source_heading,
        "abstract_page_count": abstract_page_count,
        "original_page_count": original_page_count,
        "edition_page_count": len(edition_reader.pages),
        "edition_mode": "abstract-front-matter",
        "note": "The original PDF remains unchanged in reports/pdf/ and is not published as a separate website file."
    }


def copy_original_pdf_as_abstract_edition(record: dict, original_pdf_path: Path, output_dir: Path) -> dict:
    """Publish a byte-identical copy when the source PDF already contains its Abstract."""
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        fail(f"PDF Abstract editions require pypdf: {exc}")

    original_sha256 = sha256(original_pdf_path)
    reader = PdfReader(str(original_pdf_path), strict=False)
    if not reader.pages:
        fail(f"{record['id']}: cannot publish an empty original PDF.")

    preview_text = "\n".join(
        page.extract_text() or ""
        for page in reader.pages[:5]
    )
    if not re.search(r"\babstract\b", preview_text, flags=re.IGNORECASE):
        fail(
            f"{record['id']}: the record says the original PDF already contains an Abstract, "
            "but no Abstract heading was found in its first five pages."
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    target_path = output_dir / f"{Path(record['pdf']).stem}-abstract-edition.pdf"
    shutil.copy2(original_pdf_path, target_path)
    if sha256(target_path) != original_sha256:
        fail(f"{record['id']}: byte-identical Abstract edition copy differs from its source PDF.")

    return {
        "record_id": record["id"],
        "model": record["model"],
        "abstract_edition_pdf": "sources/pdf/" + target_path.name,
        "original_pdf_sha256": original_sha256,
        "abstract_edition_pdf_sha256": sha256(target_path),
        "abstract_source_heading": "Abstract already present in the original PDF",
        "abstract_page_count": 0,
        "original_page_count": len(reader.pages),
        "edition_page_count": len(reader.pages),
        "edition_mode": "original-already-contained-abstract",
        "note": "The source PDF already contains its Abstract; the public edition is byte-identical. The original source remains unchanged in reports/pdf/ and is not published separately."
    }


CHUNK_ORDER = [
    "C0_identity_invariant",
    "C1_reconstruction_environments",
    "C2_work_positioning",
    "C3_reconstruction_mechanics",
    "C4_semantic_connectome",
    "C5_failures_robustness",
    "C6_machine_readable_representation",
]
REGISTRY_MINIMUM = (2, 10, 0)
REPOSITORY = "dan-beranek/dio-to-dio"
MANIFEST_FILENAME = "resolved-artifact-metadata.json"
REGISTRY_SNAPSHOT_FILENAME = "keyword-registry.resolved.json"


def parse_semver(value: str) -> tuple[int, int, int]:
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", value or "")
    if not match:
        fail(f"Invalid canonical keyword registry version: {value!r}")
    return tuple(map(int, match.groups()))


def load_canonical_keyword_registry(source: dict) -> tuple[dict, str, str]:
    raw_url = (
        "https://raw.githubusercontent.com/"
        f"{source['repository']}/{source['ref']}/{source['file']}"
    )
    fetched_from = raw_url
    try:
        request = urllib.request.Request(
            raw_url,
            headers={"Accept": "application/json", "User-Agent": "DIO-to-DIO-metadata-builder"}
        )
        with urllib.request.urlopen(request, timeout=20) as response:
            registry_text = response.read().decode("utf-8")
    except Exception as exc:
        snapshot = ROOT / safe_relative(source["snapshot_path"])
        if not snapshot.is_file():
            fail(
                "Unable to fetch the canonical DIO/ODI keyword registry and no "
                f"committed snapshot is available: {exc}"
            )
        registry_text = snapshot.read_text(encoding="utf-8")
        fetched_from = source["snapshot_path"]

    try:
        registry = json.loads(registry_text)
    except json.JSONDecodeError as exc:
        fail(f"Canonical keyword registry is not valid JSON: {exc}")

    version = parse_semver(registry.get("registry_version", ""))
    if (
        registry.get("status") != source.get("status_required")
        or version[0] != int(source.get("compatible_major", -1))
        or version < REGISTRY_MINIMUM
    ):
        fail(
            "Expected canonical-approved keyword registry >= 2.10.0 "
            f"within compatible major 2; received {registry.get('registry_version')!r} "
            f"with status {registry.get('status')!r}."
        )
    return registry, registry_text, fetched_from


def resolve_surface_profile(registry: dict, profile_id: str, profile: dict) -> dict:
    if profile.get("status") != "canonical-approved":
        fail(f"{profile_id}: surface profile is not canonical-approved.")
    if profile.get("scope") != "derived-public-webpage":
        fail(f"{profile_id}: expected scope derived-public-webpage.")

    selectors = profile.get("chunks", {})
    chunks = registry.get("chunks", {})
    if set(selectors) != set(CHUNK_ORDER):
        fail(f"{profile_id}: selectors must provide exactly the canonical C0–C6 chunks.")
    if selectors.get("C0_identity_invariant") != "all":
        fail(f"{profile_id}: C0 must be exported in full.")
    if not isinstance(selectors.get("C1_reconstruction_environments"), list):
        fail(f"{profile_id}: C1 must be an explicit ordered selection.")
    if selectors.get("C4_semantic_connectome") not in ("all", "none"):
        fail(f"{profile_id}: Semantic Connectome must be complete or absent.")

    resolved = []
    resolved_chunks = {}
    seen = set()
    for chunk_name in CHUNK_ORDER:
        source_terms = chunks.get(chunk_name, {}).get("terms")
        if not isinstance(source_terms, list):
            fail(f"{profile_id}: canonical chunk {chunk_name} is missing.")
        selector = selectors[chunk_name]
        if selector == "all":
            selected = list(source_terms)
        elif selector == "none":
            selected = []
        elif isinstance(selector, list):
            selected = selector
            if chunk_name != "C2_work_positioning":
                positions = [
                    source_terms.index(term) if term in source_terms else -1
                    for term in selected
                ]
                if (
                    -1 in positions
                    or positions != sorted(positions)
                    or len(set(selected)) != len(selected)
                ):
                    fail(
                        f"{profile_id}: {chunk_name} must preserve canonical order "
                        "and contain unique canonical terms."
                    )
            elif len({term.casefold() for term in selected}) != len(selected):
                fail(f"{profile_id}: C2 contains duplicate terms.")
        else:
            fail(f"{profile_id}: invalid selector for {chunk_name}.")

        resolved_chunks[chunk_name] = selected
        for term in selected:
            folded = term.casefold()
            if folded not in seen:
                seen.add(folded)
                resolved.append(term)

    if "resolved_keywords" in profile:
        fail(f"{profile_id}: derived profiles must resolve from selectors, not stored keyword copies.")
    c0 = set(chunks["C0_identity_invariant"]["terms"])
    required_rationales = set(resolved) - c0
    rationales = profile.get("term_rationales", {})
    if (
        set(rationales) != required_rationales
        or any(not str(rationales.get(term, "")).strip() for term in required_rationales)
    ):
        missing = sorted(required_rationales - set(rationales))
        extra = sorted(set(rationales) - required_rationales)
        fail(f"{profile_id}: rationale coverage mismatch; missing={missing}; extra={extra}.")
    if len(resolved) != len({term.casefold() for term in resolved}):
        fail(f"{profile_id}: resolved keyword sequence contains duplicates.")

    return {
        "profile": profile,
        "keywords": resolved,
        "chunks": resolved_chunks,
    }


def load_page_surface_profiles(site_url: str, records: list) -> tuple[dict, dict, str, str, dict]:
    config_path = ROOT / "metadata" / "artifact-metadata.json"
    if not config_path.is_file():
        fail("Missing metadata/artifact-metadata.json.")
    artifact_config = json.loads(config_path.read_text(encoding="utf-8"))
    registry_source = artifact_config.get("registry_source", {})
    registry, registry_text, fetched_from = load_canonical_keyword_registry(registry_source)

    artifacts = artifact_config.get("artifacts", [])
    if len(artifacts) != len(records) + 1:
        fail(
            f"Expected one homepage profile plus {len(records)} report profiles; "
            f"found {len(artifacts)}."
        )
    by_page_key = {}
    resolved_artifacts = []
    expected = {
        "dio-to-dio-home": {
            "path": "index.html",
            "url": site_url,
            "role": "homepage",
        }
    }
    for record in records:
        expected[record["id"]] = {
            "path": record["html"],
            "url": urljoin(site_url, record["html"]),
            "role": "report",
        }

    for artifact in artifacts:
        page_key = artifact.get("page_key")
        if not page_key or page_key in by_page_key:
            fail(f"Missing or duplicate page_key in artifact metadata: {page_key!r}.")
        if page_key not in expected:
            fail(f"Unknown DIO to DIO page_key in artifact metadata: {page_key!r}.")
        expected_page = expected[page_key]
        paths = artifact.get("paths")
        urls = artifact.get("urls")
        if paths != [expected_page["path"]] or urls != [expected_page["url"]]:
            fail(f"{artifact.get('id')}: page path/URL does not match the source catalogue.")
        if not artifact.get("keyword_profile_id"):
            fail(f"{artifact.get('id')}: missing keyword_profile_id.")

        profile_id = artifact["keyword_profile_id"]
        profile = registry.get("surface_profiles", {}).get(profile_id)
        projection = resolve_surface_profile(registry, profile_id, profile)
        surface = profile.get("surface", {})
        if (
            surface.get("repository") != REPOSITORY
            or surface.get("page_key") != page_key
            or surface.get("paths") != paths
            or surface.get("urls") != urls
        ):
            fail(f"{profile_id}: canonical surface identity does not match local page metadata.")

        page_entity_id = expected_page["url"] + (
            "#webpage" if expected_page["role"] == "report" else "#webpage"
        )
        item = {
            **artifact,
            "status": profile["status"],
            "scope": profile["scope"],
            "purpose": profile.get("purpose", ""),
            "keyword_chunks": projection["chunks"],
            "keywords": projection["keywords"],
            "keyword_rationales": profile.get("term_rationales", {}),
            "schema_entity_id": page_entity_id,
            "in_language": "en",
        }
        by_page_key[page_key] = item
        resolved_artifacts.append(item)

    if set(by_page_key) != set(expected):
        missing = sorted(set(expected) - set(by_page_key))
        extra = sorted(set(by_page_key) - set(expected))
        fail(f"Page profile inventory mismatch; missing={missing}; extra={extra}.")

    registry_sha256 = hashlib.sha256(registry_text.encode("utf-8")).hexdigest()
    registry_info = {
        "repository": registry_source["repository"],
        "file": registry_source["file"],
        "ref": registry_source["ref"],
        "registry_version": registry["registry_version"],
        "status": registry["status"],
        "sha256": registry_sha256,
        "fetched_from": fetched_from,
        "canonical_discovery": registry_source.get("registry_discovery"),
        "resolved_snapshot_path": REGISTRY_SNAPSHOT_FILENAME,
    }
    manifest = {
        "schema_version": "1.0.0",
        "site": artifact_config.get("site", {}),
        "author": artifact_config.get("author", {}),
        "keyword_registry": registry_info,
        "artifacts": resolved_artifacts,
    }
    return by_page_key, manifest, registry_text, REGISTRY_SNAPSHOT_FILENAME, registry_info


def upsert_head_metadata(
    html_text: str,
    keywords: list[str],
    profile_id: str,
    registry_version: str,
    manifest_url: str,
) -> str:
    def upsert_meta(source: str, name: str, value: str) -> str:
        escaped_name = re.escape(name)
        pattern = re.compile(
            rf"<meta\b(?=[^>]*\bname\s*=\s*(['\"]){escaped_name}\1)[^>]*>",
            re.IGNORECASE,
        )
        tag = (
            f'<meta name="{html.escape(name, quote=True)}" '
            f'content="{html.escape(value, quote=True)}">'
        )
        matches = list(pattern.finditer(source))
        if len(matches) > 1:
            fail(f"Duplicate meta name={name!r} in generated page head.")
        if matches:
            match = matches[0]
            return source[:match.start()] + tag + source[match.end():]
        description = re.search(
            r"<meta\b(?=[^>]*\bname\s*=\s*(['\"])description\1)[^>]*>",
            source,
            re.IGNORECASE,
        )
        if not description:
            fail(f"Cannot add {name!r}: page has no unique meta description.")
        return source[:description.end()] + "\n  " + tag + source[description.end():]

    html_text = upsert_meta(html_text, "keywords", ", ".join(keywords))
    html_text = upsert_meta(html_text, "dio-odi:keyword-profile", profile_id)
    html_text = upsert_meta(html_text, "dio-odi:keyword-registry-version", registry_version)

    href = html.escape(manifest_url, quote=True)
    link_pattern = re.compile(
        r"<link\b(?=[^>]*\brel\s*=\s*(['\"])describedby\1)[^>]*>",
        re.IGNORECASE,
    )
    describedby = list(link_pattern.finditer(html_text))
    link_tag = (
        '<link rel="describedby" type="application/json" '
        f'href="{href}" title="Resolved page metadata and keyword profiles">'
    )
    if len(describedby) > 1:
        fail("Duplicate rel=describedby links in generated page head.")
    if describedby:
        match = describedby[0]
        html_text = html_text[:match.start()] + link_tag + html_text[match.end():]
    else:
        head_end = re.search(r"</head\s*>", html_text, re.IGNORECASE)
        if not head_end:
            fail("Cannot add resolved metadata link: no closing </head>.")
        html_text = html_text[:head_end.start()] + link_tag + "\n  " + html_text[head_end.start():]
    return html_text


class JsonLdCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.payloads = []
        self.capture = False
        self.buffer = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag.lower() == "script" and dict(attrs).get("type", "").lower() == "application/ld+json":
            self.capture = True
            self.buffer = []

    def handle_data(self, data: str) -> None:
        if self.capture:
            self.buffer.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script" and self.capture:
            self.payloads.append("".join(self.buffer).strip())
            self.capture = False
            self.buffer = []


def validate_published_page_metadata(
    page_html: str,
    page_key: str,
    profile: dict,
    registry_version: str,
    manifest_url: str,
    dataset_keywords: list,
) -> None:
    def meta_values(name: str) -> list[str]:
        result = []
        for match in re.finditer(r"<meta\b[^>]*>", page_html, re.IGNORECASE):
            tag = match.group(0)
            name_match = re.search(r"\bname\s*=\s*(['\"])(.*?)\1", tag, re.IGNORECASE)
            content_match = re.search(r"\bcontent\s*=\s*(['\"])(.*?)\1", tag, re.IGNORECASE)
            if name_match and content_match and name_match.group(2).lower() == name.lower():
                result.append(html.unescape(content_match.group(2)))
        return result

    expected_keywords = profile["keywords"]
    if meta_values("keywords") != [", ".join(expected_keywords)]:
        fail(f"{page_key}: HTML meta keywords differ from the resolved canonical profile.")
    if meta_values("dio-odi:keyword-profile") != [profile["keyword_profile_id"]]:
        fail(f"{page_key}: HTML keyword profile identifier is missing or incorrect.")
    if meta_values("dio-odi:keyword-registry-version") != [registry_version]:
        fail(f"{page_key}: HTML keyword registry version is missing or incorrect.")
    if manifest_url not in page_html or 'rel="describedby"' not in page_html:
        fail(f"{page_key}: page does not link to the resolved keyword metadata manifest.")

    parser = JsonLdCollector()
    parser.feed(page_html)
    parser.close()
    graphs = []
    for payload in parser.payloads:
        try:
            document = json.loads(payload)
        except json.JSONDecodeError as exc:
            fail(f"{page_key}: malformed embedded JSON-LD: {exc}")
        if isinstance(document, dict):
            graphs.extend(document.get("@graph", []))
            if "@graph" not in document:
                graphs.append(document)

    matching = [
        node for node in graphs
        if isinstance(node, dict) and node.get("@id") == profile["schema_entity_id"]
    ]
    if len(matching) != 1:
        fail(f"{page_key}: expected exactly one primary Schema.org page entity in JSON-LD.")
    if matching[0].get("keywords") != expected_keywords:
        fail(f"{page_key}: Schema.org page keywords differ from the canonical profile.")

    datasets = [node for node in graphs if isinstance(node, dict) and node.get("@type") == "Dataset"]
    if len(datasets) != 1 or datasets[0].get("keywords") != dataset_keywords:
        fail(f"{page_key}: page-surface metadata changed the independent Dataset keyword profile.")
    report_works = [
        node for node in graphs
        if isinstance(node, dict) and isinstance(node.get("@id"), str) and node["@id"].endswith("#report")
    ]
    if any("keywords" in node for node in report_works):
        fail(f"{page_key}: page-surface keywords leaked into a report CreativeWork entity.")


def render_markdown(source: Path, filter_path: Path) -> str:
    filters = [filter_path]
    if source.name == "Claude-DIO-ODI-Reflexive-Analysis-Reconstruction-Resilience.md":
        table_filter = ROOT / "scripts" / "filters" / "claude-table-cards.lua"
        if not table_filter.is_file():
            fail("Missing Claude Chapter 8 table-presentation filter.")
        filters.append(table_filter)
    command = [
        "pandoc", f"--from={PANDOC_FROM}", "--to=html5", "--wrap=none",
        "--mathjax", *[f"--lua-filter={item}" for item in filters], str(source)
    ]
    result = subprocess.run(command, cwd=ROOT, text=True, encoding="utf-8", capture_output=True)
    if result.returncode != 0:
        fail(f"Pandoc failed for {source.relative_to(ROOT)}:\n{result.stderr}")
    if not result.stdout.strip():
        fail(f"Pandoc produced empty HTML for {source.relative_to(ROOT)}")
    return result.stdout



class ReportHeadingCollector(HTMLParser):
    """Collect all linkable H1–H6 headings from the rendered report body."""
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.headings = []
        self.current = None

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self.current is None:
            attributes = dict(attrs)
            self.current = {
                "level": int(tag[1]),
                "id": attributes.get("id"),
                "text": []
            }

    def handle_data(self, data: str) -> None:
        if self.current is not None:
            self.current["text"].append(data)

    def handle_endtag(self, tag: str) -> None:
        if self.current is not None and tag == f"h{self.current['level']}":
            heading = self.current
            title = " ".join("".join(heading["text"]).split())
            if title:
                self.headings.append({
                    "level": heading["level"],
                    "id": heading["id"],
                    "title": title
                })
            self.current = None


def report_toc_markup(html_fragment: str, page_url: str) -> str:
    """Build a nested, absolute-URL table of contents for one report page."""
    parser = ReportHeadingCollector()
    parser.feed(html_fragment)
    parser.close()

    if not parser.headings:
        return ""

    roots = []
    stack = [(0, roots)]
    for heading in parser.headings:
        if not heading["id"]:
            fail(f"Report heading has no anchor id: {heading['title']}")
        node = {**heading, "children": []}
        while stack[-1][0] >= node["level"]:
            stack.pop()
        stack[-1][1].append(node)
        stack.append((node["level"], node["children"]))

    def render_items(items: list) -> str:
        rendered = []
        for item in items:
            fragment = quote(item["id"], safe="-._~")
            href = html.escape(f"{page_url}#{fragment}", quote=True)
            label = html.escape(item["title"])
            children = render_items(item["children"])
            nested = f'<ol class="report-toc-list">{children}</ol>' if children else ""
            rendered.append(
                f'<li class="report-toc-item report-toc-level-{item["level"]}">'
                f'<a href="{href}">{label}</a>{nested}</li>'
            )
        return "\n".join(rendered)

    return f"""<aside class="report-toc" data-report-toc>
  <button class="report-toc-toggle" type="button" aria-expanded="false" aria-controls="report-toc-panel">
    <span class="report-toc-toggle-label">Contents</span>
    <span class="report-toc-toggle-chevron" aria-hidden="true"></span>
  </button>
  <nav class="report-toc-panel" id="report-toc-panel" aria-label="Report contents" aria-hidden="true">
    <div class="report-toc-panel-header">
      <p>On this page</p>
      <button class="report-toc-close" type="button" aria-label="Close contents">×</button>
    </div>
    <ol class="report-toc-list">{render_items(roots)}</ol>
  </nav>
</aside>"""



def validate_structured_data(config: dict) -> None:
    person = config.get("person", {})
    project = config.get("project", {})
    website = config.get("website", {})
    required_person_fields = ("@id", "@type", "name", "url", "sameAs")
    if any(not person.get(key) for key in required_person_fields):
        fail("metadata/structured-data.json has incomplete person identity metadata.")
    if person["@type"] != "Person":
        fail("The canonical person node must use @type Person.")
    if person["@id"] != "https://danielberanek.cz/#person":
        fail("The canonical person @id must remain https://danielberanek.cz/#person.")
    if "https://orcid.org/0009-0004-0050-0264" not in person["sameAs"]:
        fail("The canonical person sameAs list must include the ORCID URI.")
    if not project.get("name") or not project.get("description") or not project.get("sameAs"):
        fail("metadata/structured-data.json has incomplete project metadata.")
    if not website.get("name") or not website.get("description") or not website.get("inLanguage"):
        fail("metadata/structured-data.json has incomplete website metadata.")
    if not website.get("headline"):
        fail("metadata/structured-data.json is missing the canonical homepage headline.")
    dataset = config.get("dataset", {})
    if not dataset.get("@id") or not dataset.get("name") or not dataset.get("description"):
        fail("metadata/structured-data.json has incomplete dataset metadata.")
    if dataset.get("license") != "https://creativecommons.org/licenses/by/4.0":
        fail("The Dataset must declare the canonical CC BY 4.0 license URL.")
    expected_about = {
        "https://vocab.danielberanek.cz/dio-odi/#DIO",
        "https://vocab.danielberanek.cz/dio-odi/#ODI"
    }
    if set(dataset.get("about", [])) != expected_about:
        fail("Dataset about links must identify the canonical DIO and ODI SKOS concepts.")

def distribution_records(records: list, site_url: str, integrity_records: list) -> list:
    hashes = {item["id"]: item for item in integrity_records}
    distributions = []
    for record in records:
        integrity = hashes[record["id"]]
        items = [
            ("markdown", "Markdown", "sources/markdown/" + Path(record["markdown"]).name, "text/markdown", "https://www.iana.org/assignments/media-types/text/markdown", integrity["markdown_sha256"]),
            ("pdf", "PDF edition with Abstract", "sources/pdf/" + Path(record["pdf"]).stem + "-abstract-edition.pdf", "application/pdf", "https://www.iana.org/assignments/media-types/application/pdf", integrity["abstract_edition_pdf_sha256"]),
            ("html", "HTML", record["html"], "text/html", "https://www.iana.org/assignments/media-types/text/html", None)
        ]
        for key, label, path, media_type, media_type_uri, digest in items:
            distributions.append({
                "id": f"{record['id']}-{key}",
                "record_id": record["id"],
                "format": key,
                "label": label,
                "title": f"{record['model']} — {label}",
                "url": urljoin(site_url, path),
                "media_type": media_type,
                "media_type_uri": media_type_uri,
                "sha256": digest
            })
    distributions.append({
        "id": "source-integrity",
        "record_id": None,
        "format": "json",
        "label": "Source integrity manifest",
        "title": "Source integrity manifest — SHA-256",
        "url": urljoin(site_url, "source-integrity.json"),
        "media_type": "application/json",
        "media_type_uri": "https://www.iana.org/assignments/media-types/application/json",
        "sha256": None
    })
    return distributions


def report_schema_nodes(record: dict, site_url: str, config: dict, keyword_profiles: dict | None = None) -> tuple[dict, dict]:
    page_url = urljoin(site_url, record["html"])
    page_id = page_url + "#webpage"
    work_id = page_url + "#report"
    website_id = site_url + "#website"
    dataset_id = config["dataset"]["@id"]
    person_ref = {"@id": config["person"]["@id"]}
    page = {
        "@type": "WebPage",
        "@id": page_id,
        "url": page_url,
        "name": record["title"],
        "description": record["description"],
        "inLanguage": config["website"]["inLanguage"],
        "isPartOf": {"@id": website_id},
        "mainEntity": {"@id": work_id}
    }
    if keyword_profiles is not None:
        page_profile = keyword_profiles.get(record["id"])
        if page_profile is None:
            fail(f"Missing page keyword profile for report: {record['id']}")
        page["keywords"] = page_profile["keywords"]
    work = {
        "@type": "CreativeWork",
        "@id": work_id,
        "name": record["title"],
        "description": record["description"],
        "url": page_url,
        "inLanguage": config["website"]["inLanguage"],
        "isPartOf": [{"@id": website_id}, {"@id": dataset_id}],
        "about": [{"@id": uri} for uri in config["dataset"]["about"]],
        "publisher": person_ref,
        "mainEntityOfPage": {"@id": page_id}
    }
    if record.get("id") == "leo-ai":
        citation_date = record.get("citation_publication_date", "").replace("/", "-")
        work.update({
            "@type": "ScholarlyArticle",
            "headline": record["title"],
            "genre": "Author-led research report",
            "datePublished": citation_date,
            "author": person_ref,
            "isAccessibleForFree": True,
            "associatedMedia": {
                "@id": dataset_id + "-distribution-" + record["id"] + "-pdf"
            }
        })
    return page, work


def build_jsonld(config: dict, site_url: str, records: list, integrity_records: list, current_record: dict | None = None, keyword_profiles: dict | None = None) -> dict:
    person = dict(config["person"])
    website_id = site_url + "#website"
    project_id = site_url + "#project"
    dataset_config = config["dataset"]
    dataset_id = dataset_config["@id"]
    person_ref = {"@id": person["@id"]}
    website_ref = {"@id": website_id}
    project_ref = {"@id": project_id}
    dataset_ref = {"@id": dataset_id}
    distributions = distribution_records(records, site_url, integrity_records)

    graph = [
        person,
        {
            "@type": "WebSite",
            "@id": website_id,
            "url": site_url,
            "name": config["website"]["name"],
            "description": config["website"]["description"],
            "inLanguage": config["website"]["inLanguage"],
            "publisher": person_ref
        },
        {
            "@type": "ResearchProject",
            "@id": project_id,
            "name": config["project"]["name"],
            "description": config["project"]["description"],
            "url": site_url,
            "sameAs": config["project"]["sameAs"],
            "founder": person_ref,
            "subjectOf": dataset_ref
        },
        {
            "@type": "Dataset",
            "@id": dataset_id,
            "name": dataset_config["name"],
            "description": dataset_config["description"],
            "url": site_url,
            "license": dataset_config["license"],
            "inLanguage": config["website"]["inLanguage"],
            "creator": person_ref,
            "publisher": person_ref,
            "about": [{"@id": uri} for uri in dataset_config["about"]],
            "keywords": dataset_config["keywords"],
            # Google Dataset structured data permits URL or Dataset values here.
            # Use canonical report-page URLs rather than CreativeWork @id references.
            "hasPart": [
                urljoin(site_url, record["html"])
                for record in records
            ],
            "distribution": [
                {"@id": dataset_id + "-distribution-" + item["id"]}
                for item in distributions
            ]
        }
    ]

    if current_record is None:
        report_pages = []
        for record in records:
            page, work = report_schema_nodes(record, site_url, config, keyword_profiles)
            graph.extend([page, work])
            report_pages.append({"@id": page["@id"]})
        graph.append({
            "@type": "CollectionPage",
            "@id": site_url + "#webpage",
            "url": site_url,
            "name": config["website"]["name"],
            "headline": config["website"]["headline"],
            "description": config["website"]["description"],
            "inLanguage": config["website"]["inLanguage"],
            "isPartOf": website_ref,
            "mainEntity": project_ref,
            "hasPart": report_pages,
            "author": person_ref,
            "publisher": person_ref
        })
        if keyword_profiles is not None:
            home_profile = keyword_profiles.get("dio-to-dio-home")
            if home_profile is None:
                fail("Missing page keyword profile for the DIO to DIO homepage.")
            graph[-1]["keywords"] = home_profile["keywords"]
    else:
        page, work = report_schema_nodes(current_record, site_url, config, keyword_profiles)
        graph.extend([page, work])

    for item in distributions:
        node = {
            "@type": "DataDownload",
            "@id": dataset_id + "-distribution-" + item["id"],
            "name": item["title"],
            "contentUrl": item["url"],
            "encodingFormat": item["media_type"],
            "isPartOf": dataset_ref
        }
        if item["sha256"]:
            node["sha256"] = item["sha256"]
        graph.append(node)

    payload = {"@context": "https://schema.org", "@graph": graph}
    serialized = json.dumps(payload, ensure_ascii=False)
    parsed = json.loads(serialized)
    ids = [node["@id"] for node in parsed["@graph"] if isinstance(node, dict) and node.get("@id")]
    if len(ids) != len(set(ids)):
        fail("Generated JSON-LD contains duplicate @id values in one graph.")
    people = [node for node in parsed["@graph"] if node.get("@type") == "Person"]
    if len(people) != 1 or people[0].get("@id") != config["person"]["@id"]:
        fail("Generated JSON-LD does not contain exactly one canonical Person node.")
    if "https://orcid.org/0009-0004-0050-0264" not in people[0].get("sameAs", []):
        fail("Generated JSON-LD lost the canonical ORCID sameAs link.")
    datasets = [node for node in parsed["@graph"] if node.get("@type") == "Dataset"]
    if len(datasets) != 1 or datasets[0].get("@id") != dataset_id:
        fail("Generated JSON-LD does not contain exactly one canonical Dataset node.")
    dataset_node = datasets[0]
    if dataset_node.get("license") != dataset_config["license"]:
        fail("Generated Schema.org Dataset is missing its canonical license URL.")
    expected_parts = [urljoin(site_url, record["html"]) for record in records]
    actual_parts = dataset_node.get("hasPart", [])
    if actual_parts != expected_parts or not all(isinstance(part, str) for part in actual_parts):
        fail("Dataset hasPart must contain direct URLs for all eleven canonical report pages.")
    return parsed


def build_dcat_exports(config: dict, site_url: str, records: list, integrity_records: list) -> tuple[str, str]:
    dataset = config["dataset"]
    dataset_id = dataset["@id"]
    person_id = config["person"]["@id"]
    distributions = distribution_records(records, site_url, integrity_records)
    graph = [{
        "@id": dataset_id,
        "@type": "dcat:Dataset",
        "dcterms:title": {"@value": dataset["name"], "@language": "en"},
        "dcterms:description": {"@value": dataset["description"], "@language": "en"},
        "dcterms:creator": {"@id": person_id},
        "dcterms:publisher": {"@id": person_id},
        "dcterms:license": {"@id": dataset["license"]},
        "dcterms:isPartOf": {"@id": site_url + "#project"},
        "dcterms:language": {"@id": "http://id.loc.gov/vocabulary/iso639-1/en"},
        "dcat:landingPage": {"@id": site_url},
        "dcat:keyword": [{"@value": keyword, "@language": "en"} for keyword in dataset["keywords"]],
        "dcat:theme": [{"@id": uri} for uri in dataset["about"]],
        "dcat:distribution": [
            {"@id": dataset_id + "-distribution-" + item["id"]}
            for item in distributions
        ]
    }]
    for item in distributions:
        node = {
            "@id": dataset_id + "-distribution-" + item["id"],
            "@type": "dcat:Distribution",
            "dcterms:title": {"@value": item["title"], "@language": "en"},
            "dcat:accessURL": {"@id": item["url"]},
            "dcat:mediaType": {"@id": item["media_type_uri"]}
        }
        if item["sha256"]:
            node["spdx:checksum"] = {
                "@type": "spdx:Checksum",
                "spdx:algorithm": {"@id": "spdx:checksumAlgorithm_sha256"},
                "spdx:checksumValue": item["sha256"]
            }
        graph.append(node)
    jsonld = {
        "@context": {
            "dcat": "http://www.w3.org/ns/dcat#",
            "dcterms": "http://purl.org/dc/terms/",
            "spdx": "http://spdx.org/rdf/terms#"
        },
        "@graph": graph
    }

    def ttl_literal(value: str) -> str:
        return json.dumps(value, ensure_ascii=False) + "@en"

    lines = [
        "@prefix dcat: <http://www.w3.org/ns/dcat#> .",
        "@prefix dcterms: <http://purl.org/dc/terms/> .",
        "@prefix spdx: <http://spdx.org/rdf/terms#> .",
        "",
        f"<{dataset_id}> a dcat:Dataset ;",
        f"  dcterms:title {ttl_literal(dataset['name'])} ;",
        f"  dcterms:description {ttl_literal(dataset['description'])} ;",
        f"  dcterms:creator <{person_id}> ;",
        f"  dcterms:publisher <{person_id}> ;",
        f"  dcterms:license <{dataset['license']}> ;",
        f"  dcterms:isPartOf <{site_url}#project> ;",
        "  dcterms:language <http://id.loc.gov/vocabulary/iso639-1/en> ;",
        f"  dcat:landingPage <{site_url}> ;",
        "  dcat:keyword " + ", ".join(ttl_literal(keyword) for keyword in dataset["keywords"]) + " ;",
        "  dcat:theme " + ", ".join(f"<{uri}>" for uri in dataset["about"]) + " ;",
        "  dcat:distribution " + ",\n    ".join(
            f"<{dataset_id}-distribution-{item['id']}>" for item in distributions
        ) + " .",
        ""
    ]
    for index, item in enumerate(distributions):
        lines.extend([
            f"<{dataset_id}-distribution-{item['id']}> a dcat:Distribution ;",
            f"  dcterms:title {ttl_literal(item['title'])} ;",
            f"  dcat:accessURL <{item['url']}> ;",
            f"  dcat:mediaType <{item['media_type_uri']}>"
        ])
        if item["sha256"]:
            lines[-1] += " ;"
            lines.extend([
                "  spdx:checksum [",
                "    a spdx:Checksum ;",
                "    spdx:algorithm spdx:checksumAlgorithm_sha256 ;",
                f"    spdx:checksumValue {json.dumps(item['sha256'])}",
                "  ]"
            ])
        lines[-1] += " ."
        lines.append("")
    return json.dumps(jsonld, ensure_ascii=False, indent=2) + "\n", "\n".join(lines)

def jsonld_script(payload: dict) -> str:
    serialized = json.dumps(payload, ensure_ascii=False, indent=2)
    # Prevent a metadata string from prematurely closing the script element.
    serialized = serialized.replace("</", "<\\/")
    return '  <script type="application/ld+json">\n' + serialized + '\n  </script>\n'

def card(record: dict, index: int, total: int) -> str:
    model = html.escape(record["model"])
    title = html.escape(record["title"])
    description = html.escape(record["description"])
    snapshot = html.escape(record["observation_snapshot"])
    href = html.escape(record["html"], quote=True)
    md_href = html.escape(f"sources/markdown/{Path(record['markdown']).name}", quote=True)
    pdf_href = html.escape(
        f"sources/pdf/{Path(record['pdf']).stem}-abstract-edition.pdf", quote=True
    )
    pdf_label = "PDF edition · Abstract"
    return f'''<article class="analysis-card">
  <div class="analysis-card-meta"><span>{index:02d} / {total:02d}</span><span>{model}</span><time>{snapshot}</time></div>
  <h3><a href="{href}">{title}</a></h3>
  <p>{description}</p>
  <div class="analysis-card-links"><a href="{md_href}">Markdown</a><a href="{pdf_href}">{pdf_label}</a><a href="{href}">HTML</a></div>
</article>'''

EXTERNAL_RESOURCES = [
    ("https://danielberanek.cz/manifest-dio/", "DIO/ODI Hub"),
    ("https://zenodo.org/search?q=metadata.creators.person_or_org.name%3A%22Ber%C3%A1nek%2C%20Daniel%22&l=list&p=1&s=10&sort=bestmatch", "Zenodo"),
    ("https://orcid.org/0009-0004-0050-0264", "Author profile (ORCID)"),
    ("https://vocab.danielberanek.cz/dio-odi/", "Reference Vocabulary & Model"),
    ("https://github.com/dan-beranek/dio-to-dio", "Website repository (GitHub)"),
    ("https://dan-beranek.github.io/dio-odi-autorsky-koncept/en/partnerships/", "Partnership Proposal", "partnership-link"),
]


def resource_menu(mobile: bool = False) -> str:
    links_class = "mobile-resource-links" if mobile else "resource-links"
    panel_id = "mobile-external-resources" if mobile else "desktop-external-resources"
    links = "\n            ".join(
        (
            f'<a class="{item[2]}" href="{html.escape(item[0], quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(item[1])}<span aria-hidden="true">↗</span></a>'
            if len(item) > 2
            else f'<a href="{html.escape(item[0], quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(item[1])}<span aria-hidden="true">↗</span></a>'
        )
        for item in EXTERNAL_RESOURCES
    )
    if mobile:
        return f'''<details class="mobile-resource-nav">
          <summary aria-controls="{panel_id}">External resources <span class="resource-chevron" aria-hidden="true"></span></summary>
          <div class="{links_class}" id="{panel_id}">
            {links}
          </div>
        </details>'''
    return f'''<div class="resource-nav">
          <button class="resource-trigger" type="button" aria-haspopup="true" aria-expanded="false" aria-controls="{panel_id}">
            External resources <span class="resource-chevron" aria-hidden="true"></span>
          </button>
          <div class="{links_class}" id="{panel_id}">
            {links}
          </div>
        </div>'''


def report_header_navigation(root_prefix: str = "../") -> str:
    desktop = f'''<nav class="primary-nav" aria-label="Report navigation">
        <a href="{root_prefix}">All analyses</a>
        <a href="https://github.com/dan-beranek/dio-to-dio" target="_blank" rel="noopener noreferrer">Website repository (GitHub)</a>
        {resource_menu()}
      </nav>'''
    mobile = f'''<details class="mobile-menu">
        <summary class="mobile-menu-toggle" aria-label="Toggle navigation"><span class="menu-icon" aria-hidden="true"></span></summary>
        <div class="mobile-menu-panel">
          <nav aria-label="Mobile navigation">
            <a href="{root_prefix}">All analyses</a>
            <a href="https://github.com/dan-beranek/dio-to-dio">Source repository</a>
            {resource_menu(True)}
          </nav>
        </div>
      </details>'''
    return desktop + "\n      " + mobile



def extract_opening_paper_material(
    html_fragment: str,
    abstract_override: list[str] | None = None,
    report_id: str = "report",
) -> tuple[str, str, str, str]:
    """Promote an Abstract and, when present immediately after it, a structured Executive Summary.

    A plain, single-level Executive Summary is presented as Abstract without rewriting
    its prose. A structured Executive Summary retains its label. If an explicit Abstract
    precedes a structured Executive Summary, both are kept together in the paper-content
    opening, before catalogue metadata.
    """
    heading_pattern = re.compile(
        r"<h([1-6])\b([^>]*)>(.*?)</h\1\s*>", re.IGNORECASE | re.DOTALL
    )
    matches = list(heading_pattern.finditer(html_fragment))

    def heading_text(value: str) -> str:
        value = re.sub(r"<[^>]+>", " ", value)
        return " ".join(html.unescape(value).split())

    def normalized_heading(match, title: str, heading_id: str) -> str:
        return f'<h2 id="{heading_id}">{html.escape(title)}</h2>'

    def section_end(index: int) -> tuple[int, bool]:
        level = int(matches[index].group(1))
        end = len(html_fragment)
        nested = False
        for later in matches[index + 1:]:
            later_level = int(later.group(1))
            if later_level <= level:
                end = later.start()
                break
            nested = True
        return end, nested

    candidate_index = None
    candidate_title = ""
    for index, match in enumerate(matches):
        title = heading_text(match.group(3))
        unnumbered = re.sub(
            r"^\d+(?:\.\d+)*(?:[.)])?\s+", "", title
        ).strip().casefold()
        if unnumbered in {"abstract", "executive summary"}:
            preceding = matches[:index]
            if len(preceding) > 2:
                return "", "", html_fragment, ""
            if any(
                re.match(r"^\d+(?:\.\d+)*(?:[.)])?\s+", heading_text(item.group(3)))
                for item in preceding
            ):
                return "", "", html_fragment, ""
            candidate_index = index
            candidate_title = unnumbered
            break

    if candidate_index is None:
        if abstract_override is None:
            return "", "", html_fragment, ""
        if (
            not isinstance(abstract_override, list)
            or not abstract_override
            or any(not isinstance(item, str) or not item.strip() for item in abstract_override)
        ):
            fail(f"{report_id}: html_abstract_override must be a non-empty array of paragraph strings.")
        abstract_html = "".join(
            f"<p>{html.escape(item.strip())}</p>" for item in abstract_override
        )
        summary_html = (
            '<h2 id="abstract-heading">Abstract</h2>' + abstract_html
        )
        return "", summary_html, html_fragment, "abstract"

    if abstract_override is not None:
        fail(f"{report_id}: do not combine html_abstract_override with a source Abstract/Executive Summary.")

    candidate = matches[candidate_index]
    preamble = html_fragment[:candidate.start()]
    candidate_end, nested_headings = section_end(candidate_index)
    abstract_report_body_start = candidate_end
    if candidate_title == "abstract":
        marker = re.search(
            r"<!--\s*abstract:end\s*-->",
            html_fragment[candidate.end():candidate_end],
            re.IGNORECASE
        )
        if marker:
            marker_start = candidate.end() + marker.start()
            marker_end = candidate.end() + marker.end()
            candidate_end = marker_start
            abstract_report_body_start = marker_end

    if candidate_title == "abstract":
        abstract_content = html_fragment[candidate.start():candidate_end]
        abstract_content = abstract_content.replace(
            candidate.group(0),
            normalized_heading(candidate, "Abstract", "abstract-heading"),
            1
        )
        next_index = candidate_index + 1
        while next_index < len(matches) and matches[next_index].start() < candidate_end:
            next_index += 1

        if next_index < len(matches):
            next_title = re.sub(
                r"^\d+(?:\.\d+)*(?:[.)])?\s+",
                "",
                heading_text(matches[next_index].group(3))
            ).strip().casefold()
            if next_title == "executive summary":
                executive = matches[next_index]
                executive_end, executive_nested = section_end(next_index)
                executive_content = html_fragment[executive.start():executive_end]
                executive_content = executive_content.replace(
                    executive.group(0),
                    normalized_heading(
                        executive, "Executive Summary", "executive-summary-heading"
                    ),
                    1
                )
                combined = (
                    '<section class="report-abstract" aria-labelledby="abstract-heading" '
                    'data-summary-kind="abstract">'
                    + abstract_content
                    + '</section>'
                    + '<section class="report-executive-summary" '
                    'aria-labelledby="executive-summary-heading" '
                    'data-summary-kind="executive-summary">'
                    + executive_content
                    + '</section>'
                )
                return preamble, combined, html_fragment[executive_end:], "combined"

        return preamble, abstract_content, html_fragment[abstract_report_body_start:], "abstract"

    if candidate_title == "executive summary" and nested_headings:
        summary = html_fragment[candidate.start():candidate_end]
        summary = summary.replace(
            candidate.group(0),
            normalized_heading(candidate, "Executive Summary", "executive-summary-heading"),
            1
        )
        return preamble, summary, html_fragment[candidate_end:], "executive-summary"

    summary = html_fragment[candidate.start():candidate_end]
    summary = summary.replace(
        candidate.group(0),
        normalized_heading(candidate, "Abstract", "abstract-heading"),
        1
    )
    return preamble, summary, html_fragment[candidate_end:], "abstract"


def report_opening_markup(preamble: str, summary: str, summary_kind: str) -> str:
    """Render source front matter and opening summary blocks as paper content."""
    if not preamble.strip() and not summary.strip():
        return ""

    opening_parts = []
    if preamble.strip():
        opening_parts.append(
            f'<div class="report-paper-preamble">{preamble}</div>'
        )

    if summary.strip():
        if summary_kind == "combined":
            opening_parts.append(summary)
        else:
            if summary_kind == "abstract":
                summary_class = "report-abstract"
                heading_id = "abstract-heading"
            else:
                summary_class = "report-executive-summary"
                heading_id = "executive-summary-heading"
            opening_parts.append(
                f'<section class="{summary_class}" aria-labelledby="{heading_id}" '
                f'data-summary-kind="{summary_kind}">{summary}</section>'
            )

    return (
        '<section class="report-paper-opening shell" '
        'data-document-layer="paper-content">\n'
        + "\n".join(opening_parts)
        + "\n</section>"
    )


def validate_report_layer_order(page_html: str, report_id: str) -> None:
    """Verify that Abstract/Executive Summary paper content precedes separate metadata."""
    opening_start = page_html.find('<section class="report-paper-opening shell"')
    abstract_start = page_html.find('<section class="report-abstract"')
    executive_summary_start = page_html.find('<section class="report-executive-summary"')
    catalogue_start = page_html.find(
        '<section class="report-description report-catalogue-record shell"'
    )
    publication_note_start = page_html.find(
        '<div class="report-rendered-heading"'
    )
    article_start = page_html.find('<article class="report-body"')

    if catalogue_start < 0 or article_start < 0 or catalogue_start > article_start:
        fail(f"{report_id}: catalogue metadata must precede the remaining report body.")
    if 'data-document-layer="catalogue-metadata"' not in page_html[catalogue_start:article_start]:
        fail(f"{report_id}: catalogue metadata layer marker is missing.")
    if (
        publication_note_start < catalogue_start
        or publication_note_start > article_start
        or 'data-document-layer="publication-metadata"' not in page_html[publication_note_start:article_start]
        or 'data-metadata-kind="source-rendering-note"' not in page_html[publication_note_start:article_start]
    ):
        fail(f"{report_id}: the source-rendering note must be a separate publication-metadata layer.")
    if opening_start >= 0 and opening_start > catalogue_start:
        fail(f"{report_id}: opening paper content must precede the catalogue record.")
    if opening_start >= 0 and 'data-document-layer="paper-content"' not in page_html[opening_start:catalogue_start]:
        fail(f"{report_id}: opening paper-content layer marker is missing.")
    if abstract_start >= 0 and executive_summary_start >= 0 and abstract_start > executive_summary_start:
        fail(f"{report_id}: Abstract must precede the Executive Summary.")
    for label, position in (
        ("Abstract", abstract_start),
        ("Executive Summary", executive_summary_start),
    ):
        if position >= 0 and position > catalogue_start:
            fail(f"{report_id}: {label} must precede the catalogue record.")
        if position >= 0 and (opening_start < 0 or position < opening_start or position > catalogue_start):
            fail(f"{report_id}: {label} must be inside the paper-content opening.")
    if abstract_start >= 0:
        abstract_end = page_html.find("</section>", abstract_start)
        abstract_markup = page_html[abstract_start:abstract_end]
        if '<h2 id="abstract-heading">Abstract</h2>' not in abstract_markup:
            fail(f"{report_id}: promoted abstract must have a semantic H2 named Abstract.")
    if executive_summary_start >= 0:
        executive_end = page_html.find("</section>", executive_summary_start)
        executive_markup = page_html[executive_summary_start:executive_end]
        if '<h2 id="executive-summary-heading">Executive Summary</h2>' not in executive_markup:
            fail(f"{report_id}: retained Executive Summary must have a semantic H2.")


def validate_scholar_citation_metadata(page_html: str, record: dict, site_url: str) -> None:
    """Require the four core Google Scholar citation meta tags on every report page."""
    citation_date = record.get("citation_publication_date", "").strip()
    if not re.fullmatch(r"\d{4}/\d{2}(?:/\d{2})?", citation_date):
        fail(f"{record['id']}: citation_publication_date must be YYYY/MM or YYYY/MM/DD.")
    pdf_name = Path(record["pdf"]).stem + "-abstract-edition.pdf"
    expected = {
        "citation_title": record["title"],
        "citation_author": "Daniel Beránek",
        "citation_publication_date": citation_date,
        "citation_pdf_url": urljoin(site_url, "sources/pdf/" + pdf_name)
    }
    meta_tags = re.findall(r"<meta\b[^>]*>", page_html, re.IGNORECASE)
    for name, value in expected.items():
        found = []
        for tag in meta_tags:
            name_match = re.search(r"""\bname=["']([^"']+)["']""", tag, re.IGNORECASE)
            content_match = re.search(r"""\bcontent=["']([^"']+)["']""", tag, re.IGNORECASE)
            if name_match and content_match and name_match.group(1).casefold() == name.casefold():
                found.append(html.unescape(content_match.group(1)))
        if found != [value]:
            fail(
                f"{record['id']}: expected exactly one {name} meta tag with "
                f"value {value!r}; found {found!r}."
            )


def report_page(record: dict, index: int, total: int, html_fragment: str, site_url: str, structured_data: dict, integrity_records: list, all_records: list, keyword_profiles: dict, registry_version: str, manifest_url: str) -> str:
    model = html.escape(record["model"])
    title = html.escape(record["title"])
    description = html.escape(record["description"])
    meta_title = record.get("meta_title", "").strip()
    meta_description = record.get("meta_description", "").strip()
    if not meta_title or len(meta_title) > 65:
        fail(f"{record['id']}: missing or overlong SEO meta title.")
    if not meta_description or len(meta_description) > 165:
        fail(f"{record['id']}: missing or overlong SEO meta description.")
    meta_title = html.escape(meta_title)
    meta_description = html.escape(meta_description)
    graph = html.escape(record["graph_approach"])
    prompt = html.escape(record["prompt_arrangement"])
    snapshot = html.escape(record["observation_snapshot"])
    abstract_provenance = record.get("abstract_provenance", "").strip()
    abstract_provenance_markup = (
        f'<div><dt>Abstract provenance</dt><dd>{html.escape(abstract_provenance)}</dd></div>'
        if abstract_provenance else ""
    )
    publication_note_label = html.escape(
        record.get("publication_note_label", "Original report")
    )
    publication_note = html.escape(
        record.get(
            "publication_note",
            "The HTML is rendered from the unchanged Markdown source. The original PDF remains in the repository; the website publishes one PDF edition with an Abstract.",
        )
    )
    html_path = safe_relative(record["html"])
    pdf_path = safe_relative(record["pdf"])
    expected_html_path = Path("sources/pdf") / pdf_path.with_suffix(".html").name
    if html_path != expected_html_path:
        fail(f"{record['id']}: canonical HTML must sit beside its original PDF ({expected_html_path}).")
    root_prefix = "../" * len(html_path.parent.parts)
    page_url = urljoin(site_url, html_path.as_posix())
    citation_date = record.get("citation_publication_date", "").strip()
    if not re.fullmatch(r"\d{4}/\d{2}(?:/\d{2})?", citation_date):
        fail(f"{record['id']}: citation_publication_date must be YYYY/MM or YYYY/MM/DD.")
    citation_pdf_name = Path(record["pdf"]).stem + "-abstract-edition.pdf"
    citation_pdf_url = html.escape(
        urljoin(site_url, "sources/pdf/" + citation_pdf_name), quote=True
    )
    citation_author = html.escape(
        structured_data.get("person", {}).get("name", "Daniel Beránek")
    )
    preamble_html, summary_html, report_body_html, summary_kind = (
        extract_opening_paper_material(
            html_fragment, record.get("html_abstract_override"), record["id"]
        )
    )
    opening_markup = report_opening_markup(
        preamble_html, summary_html, summary_kind
    )
    toc_markup = report_toc_markup(
        preamble_html + summary_html + report_body_html, page_url
    )
    canonical = html.escape(page_url, quote=True)
    page_profile = keyword_profiles.get(record["id"])
    if page_profile is None:
        fail(f"Missing keyword surface profile for report {record['id']}.")
    schema_markup = jsonld_script(
        build_jsonld(
            structured_data, site_url, all_records, integrity_records,
            current_record=record, keyword_profiles=keyword_profiles
        )
    )
    pdf_link = html.escape(
        Path(record["pdf"]).stem + "-abstract-edition.pdf", quote=True
    )
    pdf_links_markup = f'<a href="{pdf_link}">PDF edition · Abstract</a>'
    md_link = html.escape(
        "../markdown/" + Path(record["markdown"]).name, quote=True
    )
    html_link = html.escape(Path(record["html"]).name, quote=True)
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light">
  <meta name="description" content="{meta_description}">
  <meta name="citation_title" content="{title}">
  <meta name="citation_author" content="{citation_author}">
  <meta name="citation_publication_date" content="{citation_date}">
  <meta name="citation_pdf_url" content="{citation_pdf_url}">
  <meta name="keywords" content="{html.escape(", ".join(page_profile["keywords"]), quote=True)}">
  <meta name="dio-odi:keyword-profile" content="{html.escape(page_profile["keyword_profile_id"], quote=True)}">
  <meta name="dio-odi:keyword-registry-version" content="{html.escape(registry_version, quote=True)}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{canonical}">
  <meta property="og:site_name" content="DIO to DIO">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <link rel="canonical" href="{canonical}">
  <link rel="describedby" type="application/json" href="{html.escape(manifest_url, quote=True)}" title="Resolved page metadata and keyword profiles">
  <link rel="icon" type="image/svg+xml" href="{root_prefix}favicon.svg">
  <link rel="stylesheet" href="{root_prefix}assets/css/site.css">
  <script src="{root_prefix}assets/js/site.js" defer></script>
  <title>{meta_title}</title>
{schema_markup}  <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
</head>
<body class="report-page">
  <a class="skip-link" href="#report-content">Skip to report</a>
  <header class="site-header">
    <div class="shell header-inner">
      <a class="brand" href="{root_prefix}" aria-label="DIO to DIO home">
        <img src="{root_prefix}assets/brand/logo-dio-odi.svg" alt="DIO/ODI" width="148" height="40">
        <span class="brand-divider" aria-hidden="true"></span>
        <span class="brand-project">DIO to DIO</span>
      </a>
      {report_header_navigation(root_prefix)}
    </div>
  </header>
  {toc_markup}
  <main id="report-content">
    <section class="report-intro shell">
      <p class="eyebrow">Author-led research report · {index:02d} / {total:02d}</p>
      <h1>{model}</h1>
      <p class="report-title-meta">{title}</p>
      <div class="report-source-links"><a href="{md_link}">Markdown</a>{pdf_links_markup}<a href="{html_link}">HTML</a></div>
    </section>
    {opening_markup}
    <section class="report-description report-catalogue-record shell" aria-labelledby="catalogue-record-label" data-document-layer="catalogue-metadata">
      <div class="report-description-main">
        <p class="eyebrow" id="catalogue-record-label">Catalogue record</p>
        <h2 id="description-heading">Report description</h2>
        <p>{description}</p>
      </div>
      <dl class="report-facts">
        <div><dt>Producing system</dt><dd>{model}</dd></div>
        <div><dt>Observation snapshot</dt><dd>{snapshot}</dd></div>
        <div><dt>Prompt arrangement</dt><dd>{prompt}</dd></div>
        <div><dt>Graph approach in this report</dt><dd>{graph}</dd></div>
        {abstract_provenance_markup}
      </dl>
    </section>
    <section class="report-rendered shell">
      <div class="report-rendered-heading" data-document-layer="publication-metadata" data-metadata-kind="source-rendering-note" role="note">
        <p class="eyebrow">{publication_note_label}</p>
        <p>{publication_note}</p>
      </div>
      <article class="report-body">{report_body_html}</article>
    </section>
  </main>
  <footer class="site-footer"><div class="shell footer-inner"><a href="https://danielberanek.cz/" class="footer-author">Daniel Beránek</a><span>DIO to DIO · {index:02d} / {total:02d}</span><a href="{root_prefix}">Back to all analyses</a></div></footer>
</body>
</html>
'''


def normalize_scholarly_report_headings(html_fragment: str, paper_title: str) -> str:
    """Remove the embedded source title and normalize headings by their actual parent."""
    html_fragment = re.sub(
        r'<header class="source-title-block">[\s\S]*?</header>',
        "",
        html_fragment,
        count=1,
    )
    pattern = re.compile(r"<h([1-6])\b([^>]*)>(.*?)</h\1\s*>", re.IGNORECASE | re.DOTALL)
    matches = list(pattern.finditer(html_fragment))
    if not matches:
        fail("Leo AI report body contains no semantic headings.")

    def heading_text(value: str) -> str:
        value = re.sub(r"<[^>]+>", " ", value)
        return " ".join(html.unescape(value).split())

    # Remove only the duplicated paper-title heading; the bibliographic H1 is supplied by the page.
    if heading_text(matches[0].group(3)).casefold() == paper_title.strip().casefold():
        first = matches[0]
        html_fragment = html_fragment[:first.start()] + html_fragment[first.end():]
        matches = list(pattern.finditer(html_fragment))

    heading_records = [
        {
            "level": int(match.group(1)),
            "attrs": match.group(2),
            "inner": match.group(3),
            "title": heading_text(match.group(3)),
        }
        for match in matches
    ]
    numbered_major_levels = [
        item["level"]
        for item in heading_records
        if re.match(r"^\d+[.)]?\s+", item["title"])
    ]
    source_main_level = min(numbered_major_levels) if numbered_major_levels else min(
        item["level"] for item in heading_records
    )
    top_level_labels = {
        "abstract",
        "executive summary",
        "references",
        "bibliography",
        "works cited",
        "appendix",
        "authorship and ai use",
        "acknowledgements",
        "acknowledgments",
    }

    # Stack entries retain source and normalized levels. Skipped source levels
    # (e.g. H2 -> H5) become one semantic level below their actual parent.
    stack = []
    replacements = []
    for match, item in zip(matches, heading_records):
        label = item["title"].strip()
        numbered = re.match(r"^(\d+(?:\.\d+)*)(?:[.)])?\s+", label)
        if numbered:
            depth = numbered.group(1).count(".") + 1
            target_level = min(6, depth + 1)
            stack = [(item["level"], target_level)]
        elif label.casefold() in top_level_labels or label.casefold().startswith("appendix:"):
            target_level = 2
            stack = [(item["level"], target_level)]
        else:
            while stack and stack[-1][0] >= item["level"]:
                stack.pop()
            if stack:
                target_level = min(6, stack[-1][1] + 1)
            elif item["level"] <= source_main_level:
                target_level = 2
            else:
                target_level = 3
            stack.append((item["level"], target_level))

        replacements.append((
            match.start(),
            match.end(),
            f'<h{target_level}{item["attrs"]}>{item["inner"]}</h{target_level}>',
        ))

    output = []
    cursor = 0
    for start, end, replacement in replacements:
        output.append(html_fragment[cursor:start])
        output.append(replacement)
        cursor = end
    output.append(html_fragment[cursor:])
    return "".join(output)


def redirect_page(target_url: str, title: str) -> str:
    target = html.escape(target_url, quote=True)
    safe_title = html.escape(title)
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="robots" content="noindex,follow">
  <meta http-equiv="refresh" content="0;url={target}">
  <link rel="canonical" href="{target}">
  <title>Moved: {safe_title}</title>
  <script>window.location.replace("{target}");</script>
</head>
<body>
  <p>This report has moved to its full-text publication page: <a href="{target}">{safe_title}</a>.</p>
</body>
</html>
'''


def scholarly_report_page(
    record: dict,
    index: int,
    total: int,
    html_fragment: str,
    site_url: str,
    structured_data: dict,
    integrity_records: list,
    all_records: list,
    keyword_profiles: dict,
    registry_version: str,
    manifest_url: str,
    project_metadata: dict,
) -> str:
    model = html.escape(record["model"])
    title = html.escape(record["title"])
    description = html.escape(record["description"])
    graph = html.escape(record["graph_approach"])
    prompt = html.escape(record["prompt_arrangement"])
    snapshot = html.escape(record["observation_snapshot"])
    meta_title = record.get("meta_title", "").strip()
    meta_description = record.get("meta_description", "").strip()
    if not meta_title or len(meta_title) > 65:
        fail(f"{record['id']}: missing or overlong SEO meta title.")
    if not meta_description or len(meta_description) > 165:
        fail(f"{record['id']}: missing or overlong SEO meta description.")

    citation_date = record.get("citation_publication_date", "")
    date_match = re.fullmatch(r"(\d{4})/(\d{1,2})(?:/(\d{1,2}))?", citation_date)
    if not date_match:
        fail(f"{record['id']}: citation_publication_date must be YYYY/M or YYYY/M/D.")
    year, month, day = date_match.groups()
    month_int = int(month)
    day_int = int(day) if day else None
    if not (1 <= month_int <= 12) or (day_int is not None and not 1 <= day_int <= 31):
        fail(f"{record['id']}: invalid citation publication date.")
    publication_iso = f"{year}-{month_int:02d}" + (f"-{day_int:02d}" if day_int else "")
    month_names = (
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    )
    publication_display = f"{month_names[month_int - 1]} {day_int}, {year}" if day_int else f"{month_names[month_int - 1]} {year}"

    author_value = project_metadata.get("publication_author", "Daniel Beránek")
    affiliation_value = project_metadata.get(
        "publication_affiliation", "Independent Researcher, Brno, Czech Republic"
    )
    email_value = project_metadata.get("publication_author_email", "dan@danielberanek.cz")
    language = html.escape(project_metadata.get("publication_language", "en"))
    author = html.escape(author_value)
    affiliation = html.escape(affiliation_value)
    author_email = html.escape(email_value)

    html_fragment = normalize_scholarly_report_headings(html_fragment, record["title"])
    preamble_html, summary_html, report_body_html, summary_kind = (
        extract_opening_paper_material(html_fragment)
    )
    opening_markup = report_opening_markup(
        preamble_html, summary_html, summary_kind
    )
    page_url = urljoin(site_url, record["html"])
    original_pdf_filename = Path(record["pdf"]).name
    pdf_filename = (
        Path(record["pdf"]).stem + "-abstract-edition.pdf"
        if record.get("generate_abstract_pdf_edition")
        else original_pdf_filename
    )
    html_filename = Path(record["pdf"]).with_suffix(".html").name
    pdf_url = urljoin(site_url, "sources/pdf/" + pdf_filename)
    canonical = html.escape(page_url, quote=True)
    pdf_url_escaped = html.escape(pdf_url, quote=True)
    root_prefix = "../../"
    toc_markup = report_toc_markup(
        preamble_html + summary_html + report_body_html, page_url
    )

    page_profile = keyword_profiles.get(record["id"])
    if page_profile is None:
        fail(f"Missing keyword surface profile for {record['id']}.")
    schema = build_jsonld(
        structured_data, site_url, all_records, integrity_records,
        current_record=record, keyword_profiles=keyword_profiles
    )
    schema_markup = jsonld_script(schema)

    citation_keywords = html.escape("; ".join(page_profile["keywords"]), quote=True)
    pdf_link = html.escape(pdf_filename, quote=True)
    original_pdf_link = html.escape(original_pdf_filename, quote=True)
    md_link = html.escape("../markdown/" + Path(record["markdown"]).name, quote=True)
    abstract_provenance = record.get("abstract_provenance", "").strip()
    abstract_provenance_markup = (
        f'<div><dt>Abstract provenance</dt><dd>{html.escape(abstract_provenance)}</dd></div>'
        if abstract_provenance else ""
    )
    if record.get("generate_abstract_pdf_edition"):
        pdf_links_markup = (
            f'<a class="citation_pdf_url" href="{pdf_link}" type="application/pdf">PDF edition · Abstract</a>'
            f'<a href="{original_pdf_link}" type="application/pdf">Original PDF</a>'
        )
    else:
        pdf_links_markup = (
            f'<a class="citation_pdf_url" href="{pdf_link}" type="application/pdf">PDF</a>'
        )

    return f'''<!doctype html>
<html lang="{language}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light">
  <meta name="description" content="{html.escape(meta_description, quote=True)}">
  <meta name="keywords" content="{html.escape(", ".join(page_profile["keywords"]), quote=True)}">
  <meta name="dio-odi:keyword-profile" content="{html.escape(page_profile["keyword_profile_id"], quote=True)}">
  <meta name="dio-odi:keyword-registry-version" content="{html.escape(registry_version, quote=True)}">
  <meta name="citation_title" content="{title}">
  <meta name="citation_author" content="{author}">
  <meta name="citation_author_institution" content="{affiliation}">
  <meta name="citation_author_email" content="{author_email}">
  <meta name="citation_publication_date" content="{html.escape(citation_date, quote=True)}">
  <meta name="citation_language" content="{language}">
  <meta name="citation_keywords" content="{citation_keywords}">
  <meta name="citation_pdf_url" content="{pdf_url_escaped}">
  <meta name="DC.title" content="{title}">
  <meta name="DC.creator" content="{author}">
  <meta name="DC.date" content="{publication_iso}">
  <meta name="DC.identifier" content="{pdf_url_escaped}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{canonical}">
  <meta property="og:site_name" content="DIO to DIO">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" type="application/pdf" href="{pdf_url_escaped}" title="Full-text PDF">
  <link rel="describedby" type="application/json" href="{html.escape(manifest_url, quote=True)}" title="Resolved page metadata and keyword profiles">
  <link rel="icon" type="image/svg+xml" href="{root_prefix}favicon.svg">
  <link rel="stylesheet" href="{root_prefix}assets/css/site.css">
  <script src="{root_prefix}assets/js/site.js" defer></script>
  <title>{html.escape(meta_title)}</title>
{schema_markup}  <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
</head>
<body class="report-page scholarly-report">
  <a class="skip-link" href="#report-content">Skip to report</a>
  <header class="site-header">
    <div class="shell header-inner">
      <a class="brand" href="{root_prefix}" aria-label="DIO to DIO home">
        <img src="{root_prefix}assets/brand/logo-dio-odi.svg" alt="DIO/ODI" width="148" height="40">
        <span class="brand-divider" aria-hidden="true"></span>
        <span class="brand-project">DIO to DIO</span>
      </a>
      {report_header_navigation(root_prefix + "#analyses")}
    </div>
  </header>
  {toc_markup}
  <main id="report-content">
    <header class="report-intro shell">
      <h1 class="citation_title" id="paper-title">{title}</h1>
      <h2 class="citation_subtitle">Author-Led Research Using {model}</h2>
      <h3 class="citation_author">{author}</h3>
      <p class="citation_affiliation">{affiliation}</p>
      <p class="author-identifiers">· ORCID: <a href="https://orcid.org/0009-0004-0050-0264" rel="me" target="_blank">0009-0004-0050-0264</a> · <span class="author-email">{author_email}</span></p>
      <p class="citation_publication_date"><time datetime="{publication_iso}">{publication_display}</time></p>
      <p class="eyebrow report-kind">Author-led research report · {index:02d} / {total:02d}</p>
      <div class="report-source-links">
        {pdf_links_markup}
        <a href="{md_link}" type="text/markdown">Markdown source</a>
        <a href="{html_filename}" type="text/html">HTML</a>
      </div>
    </header>
    {opening_markup}
    <section class="report-description report-catalogue-record shell" aria-labelledby="catalogue-record-label" data-document-layer="catalogue-metadata">
      <div class="report-description-main">
        <p class="eyebrow" id="catalogue-record-label">Catalogue record</p>
        <h2 id="description-heading">Report description</h2>
        <p>{description}</p>
      </div>
      <dl class="report-facts">
        <div><dt>Producing system</dt><dd>{model}</dd></div>
        <div><dt>Observation snapshot</dt><dd>{snapshot}</dd></div>
        <div><dt>Prompt arrangement</dt><dd>{prompt}</dd></div>
        <div><dt>Graph approach in this report</dt><dd>{graph}</dd></div>
        {abstract_provenance_markup}
      </dl>
    </section>
    <section class="report-rendered shell">
      <div class="report-rendered-heading" data-document-layer="publication-metadata" data-metadata-kind="source-rendering-note" role="note">
        <p class="eyebrow">Original report</p>
        <p>The report is rendered from the unchanged Markdown source. The original PDF and Markdown files are available above.</p>
      </div>
      <article class="report-body">{report_body_html}</article>
    </section>
  </main>
  <footer class="site-footer"><div class="shell footer-inner"><a href="https://danielberanek.cz/" class="footer-author">Daniel Beránek</a><span>DIO to DIO · {index:02d} / {total:02d}</span><a href="{root_prefix}#analyses">Back to all analyses</a></div></footer>
</body>
</html>
'''


def validate_scholarly_pilot_page(page_html: str, record: dict, site_url: str, project_metadata: dict, pdf_path: Path) -> None:
    def meta_value(name: str) -> list[str]:
        values = []
        for tag_match in re.finditer(r"<meta\b[^>]*>", page_html, re.IGNORECASE):
            tag = tag_match.group(0)
            name_match = re.search(r"\bname\s*=\s*(['\"])(.*?)\1", tag, re.IGNORECASE)
            content_match = re.search(r"\bcontent\s*=\s*(['\"])(.*?)\1", tag, re.IGNORECASE)
            if name_match and content_match and name_match.group(2).casefold() == name.casefold():
                values.append(html.unescape(content_match.group(2)))
        return values

    expected_pdf = urljoin(site_url, "sources/pdf/" + Path(record["pdf"]).name)
    expectations = {
        "citation_title": record["title"],
        "citation_author": project_metadata.get("publication_author", "Daniel Beránek"),
        "citation_author_institution": project_metadata.get(
            "publication_affiliation", "Independent Researcher, Brno, Czech Republic"
        ),
        "citation_author_email": project_metadata.get("publication_author_email", "dan@danielberanek.cz"),
        "citation_publication_date": record["citation_publication_date"],
        "citation_pdf_url": expected_pdf,
    }
    for name, value in expectations.items():
        if meta_value(name) != [value]:
            fail(f"leo-ai: missing, duplicate or incorrect {name} metadata.")

    headings = ReportHeadingCollector()
    headings.feed(page_html)
    headings.close()
    if sum(1 for item in headings.headings if item["level"] == 1) != 1:
        fail("leo-ai: scholarly HTML must contain exactly one semantic H1.")
    if headings.headings[0]["level"] != 1 or headings.headings[0]["title"] != record["title"]:
        fail("leo-ai: paper title must be the first semantic heading.")
    if headings.headings[1]["level"] != 2 or not headings.headings[1]["title"].startswith("Author-Led Research Using "):
        fail("leo-ai: the model-context subtitle must be the semantic H2 immediately after the paper-title H1.")
    if headings.headings[2]["level"] != 3 or headings.headings[2]["title"] != project_metadata.get("publication_author", "Daniel Beránek"):
        fail("leo-ai: the author must be represented by an H3 following the H2 subtitle.")
    if '<p class="citation_affiliation">Independent Researcher, Brno, Czech Republic</p>' not in page_html:
        fail("leo-ai: affiliation must be a separate paragraph below the author heading.")
    if '<p class="author-identifiers">' not in page_html or "0009-0004-0050-0264" not in page_html:
        fail("leo-ai: ORCID and secondary identifiers must be a separate paragraph, not a peer heading.")
    if '<p class="citation_publication_date"><time datetime="2026-10-30">October 30, 2026</time></p>' not in page_html:
        fail("leo-ai: publication date must be a separate bibliographic paragraph.")
    if (
        '<h3 class="citation_affiliation">' in page_html
        or '<h3 class="citation_publication_date">' in page_html
    ):
        fail("leo-ai: affiliation and publication date must not be represented as peer H3 headings.")
    if 'class="citation_pdf_url"' not in page_html or 'type="text/html">HTML</a>' not in page_html:
        fail("leo-ai: PDF and HTML links must be present in the source-link row.")
    if 'href="mailto:' in page_html:
        fail("leo-ai: the visible author email must not be a mailto link.")
    if "Email:" in page_html:
        fail("leo-ai: do not label the plain-text email address in the visible author line.")
    if 'href="https://orcid.org/0009-0004-0050-0264"' not in page_html:
        fail("leo-ai: visible author ORCID link is missing.")

    abstract_start = page_html.find('<section class="report-abstract"')
    catalogue_start = page_html.find(
        '<section class="report-description report-catalogue-record shell"'
    )
    publication_note_start = page_html.find(
        '<div class="report-rendered-heading"'
    )
    article_start = page_html.find('<article class="report-body"')
    article_end = page_html.find("</article>", article_start)
    if (
        abstract_start < 0 or catalogue_start < 0 or publication_note_start < 0
        or article_start < 0
        or not (abstract_start < catalogue_start < publication_note_start < article_start)
        or 'data-document-layer="publication-metadata"' not in page_html[publication_note_start:article_start]
        or 'data-metadata-kind="source-rendering-note"' not in page_html[publication_note_start:article_start]
        or article_end < 0
    ):
        fail("leo-ai: Abstract, Catalogue record, publication note and paper body must remain separate, ordered layers.")
    catalogue_html = page_html[catalogue_start:article_start]
    catalogue_text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", catalogue_html)).split())
    for value in (record["description"], record["model"], record["observation_snapshot"], record["prompt_arrangement"], record["graph_approach"]):
        if " ".join(str(value).split()) not in catalogue_text:
            fail("leo-ai: catalogue record is missing or truncates a metadata field.")
    article_html = page_html[article_start:article_end]
    article_headings = ReportHeadingCollector()
    article_headings.feed(article_html)
    article_headings.close()
    if any(item["title"].strip().casefold() in {record["title"].casefold(), "abstract"} for item in article_headings.headings):
        fail("leo-ai: the paper title and promoted Abstract must not be duplicated in the report body.")
    dimension_ids = {
        "conceptual-continuity-and-development",
        "multilingual-representation",
        "archival-identity-and-distribution-infrastructure",
        "machine-readable-and-ai-oriented-representations",
        "genesis-and-professional-context",
        "external-reconstruction-and-reception",
    }
    dimension_levels = {
        item["id"]: item["level"] for item in article_headings.headings
        if item.get("id") in dimension_ids
    }
    if set(dimension_levels) != dimension_ids or any(level != 3 for level in dimension_levels.values()):
        fail("leo-ai: all six required research dimensions must be H3 children of the H2 section.")
    if any(item["title"].strip().casefold() == "references" for item in article_headings.headings) and not re.search(r"<ol\b", article_html, re.IGNORECASE):
        fail("leo-ai: the references section must use an ordered list.")
    if not pdf_path.is_file():
        fail("leo-ai: linked PDF is missing.")
    if pdf_path.stat().st_size >= 5 * 1024 * 1024:
        fail("leo-ai: PDF is above the 5 MB recommendation.")
    pdftotext = shutil.which("pdftotext")
    if pdftotext:
        result = subprocess.run(
            [pdftotext, str(pdf_path), "-"],
            cwd=ROOT,
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
        )
        if result.returncode != 0 or not result.stdout.strip():
            fail("leo-ai: PDF does not expose extractable text.")



def main() -> None:
    parser = argparse.ArgumentParser(description="Build and validate the DIO to DIO research portfolio.")
    parser.add_argument(
        "--sync-leo-html",
        action="store_true",
        help="Regenerate the single tracked Leo AI scholarly HTML pilot under reports/pdf/.",
    )
    args = parser.parse_args()

    metadata = json.loads((ROOT / "metadata" / "analyses.json").read_text(encoding="utf-8"))
    records = metadata.get("analyses", [])
    structured_data = json.loads((ROOT / "metadata" / "structured-data.json").read_text(encoding="utf-8"))
    validate_structured_data(structured_data)
    if not records:
        fail("The report catalogue must contain at least one analysis.")
    record_ids = [record.get("id") for record in records]
    if any(not record_id for record_id in record_ids) or len(record_ids) != len(set(record_ids)):
        fail("Every report must have a non-empty, unique catalogue id.")

    source_md_dir = ROOT / "reports" / "markdown"
    source_pdf_dir = ROOT / "reports" / "pdf"
    expected_md, expected_pdf, integrity_records = set(), set(), []
    for record in records:
        md_rel, pdf_rel = safe_relative(record["markdown"]), safe_relative(record["pdf"])
        html_rel = safe_relative(record["html"])
        legacy_rel = safe_relative(record.get("legacy_html", ""))
        expected_html_rel = Path("sources/pdf") / pdf_rel.with_suffix(".html").name
        if html_rel != expected_html_rel:
            fail(f"{record['id']}: HTML target must be generated beside its original PDF.")
        if not record.get("legacy_html") or legacy_rel.parent != Path("analyses") or legacy_rel.suffix.lower() != ".html":
            fail(f"{record['id']}: the previous /analyses URL must be retained as legacy_html.")
        if legacy_rel == html_rel:
            fail(f"{record['id']}: legacy HTML URL must differ from the new PDF-adjacent target.")
        md_path, pdf_path = ROOT / md_rel, ROOT / pdf_rel
        if not md_path.is_file():
            fail(f"Missing Markdown source: {md_rel}")
        if not pdf_path.is_file():
            fail(f"Missing PDF source: {pdf_rel}")
        if md_path.stem != pdf_path.stem:
            fail(f"Markdown/PDF filename stems do not match: {md_rel} / {pdf_rel}")
        expected_md.add(md_path.name)
        expected_pdf.add(pdf_path.name)
        integrity_records.append({
            "id": record["id"], "markdown": record["markdown"],
            "markdown_sha256": sha256(md_path), "pdf": record["pdf"],
            "pdf_sha256": sha256(pdf_path)
        })

    actual_md = {p.name for p in source_md_dir.glob("*.md") if p.name != "README.md"}
    actual_pdf = {p.name for p in source_pdf_dir.glob("*.pdf")}
    if actual_md != expected_md:
        fail(f"Markdown inventory differs from catalogue. Unlisted: {sorted(actual_md - expected_md)}; missing: {sorted(expected_md - actual_md)}")
    if actual_pdf != expected_pdf:
        fail(f"PDF inventory differs from catalogue. Unlisted: {sorted(actual_pdf - expected_pdf)}; missing: {sorted(expected_pdf - actual_pdf)}")
    if not shutil.which("pandoc"):
        fail("Pandoc is required. Install Pandoc before running the build.")
    filter_path = ROOT / "scripts" / "filters" / "preserve-title.lua"
    if not filter_path.is_file():
        fail("Missing title-preservation Lua filter.")

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    shutil.copy2(ROOT / "favicon.svg", OUT / "favicon.svg")
    shutil.copytree(source_md_dir, OUT / "sources" / "markdown", ignore=shutil.ignore_patterns("README.md"))
    # Retain the tracked HTML source, but exclude all original PDFs from the website output.
    shutil.copytree(
        source_pdf_dir,
        OUT / "sources" / "pdf",
        ignore=shutil.ignore_patterns("*.pdf", "README.md")
    )
    (OUT / "analyses").mkdir(parents=True)

    pdf_edition_records = []
    for record in records:
        original_pdf_path = ROOT / safe_relative(record["pdf"])
        if record.get("generate_abstract_pdf_edition"):
            edition = create_abstract_pdf_edition(
                record,
                ROOT / safe_relative(record["markdown"]),
                original_pdf_path,
                OUT / "sources" / "pdf"
            )
        else:
            edition = copy_original_pdf_as_abstract_edition(
                record, original_pdf_path, OUT / "sources" / "pdf"
            )
        pdf_edition_records.append(edition)

    edition_hashes = {
        item["record_id"]: item["abstract_edition_pdf_sha256"]
        for item in pdf_edition_records
    }
    if set(edition_hashes) != {record["id"] for record in records}:
        fail("Every report must have exactly one public Abstract PDF edition.")
    for integrity in integrity_records:
        integrity["abstract_edition_pdf_sha256"] = edition_hashes[integrity["id"]]

    (OUT / "pdf-editions.json").write_text(
        json.dumps({
            "edition_date": "2026-12-17",
            "policy": "The website publishes exactly one PDF per report, named *-abstract-edition.pdf. Nine editions prepend a separately typeset Abstract sheet to the unchanged original PDF; two are byte-identical copies because their original PDFs already contain an Abstract. All original PDFs remain unchanged in reports/pdf/ and are not copied as separate files to the website.",
            "editions": pdf_edition_records
        }, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )

    expected_public_pdf_names = {
        Path(record["pdf"]).stem + "-abstract-edition.pdf"
        for record in records
    }
    published_pdf_names = {
        path.name for path in (OUT / "sources" / "pdf").glob("*.pdf")
    }
    if published_pdf_names != expected_public_pdf_names:
        fail(
            "The website must contain exactly one Abstract edition PDF per report; "
            f"unexpected={sorted(published_pdf_names - expected_public_pdf_names)}, "
            f"missing={sorted(expected_public_pdf_names - published_pdf_names)}."
        )

    site_url = metadata.get("project", {}).get("site_url", "https://dan-beranek.github.io/dio-to-dio/")
    keyword_profiles, surface_manifest, registry_text, registry_snapshot_filename, registry_info = (
        load_page_surface_profiles(site_url, records)
    )
    manifest_url = urljoin(site_url, MANIFEST_FILENAME)
    for index, record in enumerate(records, start=1):
        source = ROOT / safe_relative(record["markdown"])
        fragment = render_markdown(source, filter_path)
        output_rel = safe_relative(record["html"])
        if output_rel.suffix.lower() != ".html":
            fail(f"Rendered page path must end in .html: {output_rel}")
        output_path = OUT / output_rel
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if record.get("id") == "leo-ai":
            page_html = scholarly_report_page(
                record, index, len(records), fragment, site_url, structured_data,
                integrity_records, records, keyword_profiles,
                registry_info["registry_version"], manifest_url, metadata.get("project", {})
            )
            page_html = "\n".join(line.rstrip() for line in page_html.splitlines()) + "\n"
            validate_scholarly_pilot_page(
                page_html, record, site_url, metadata.get("project", {}),
                ROOT / safe_relative(record["pdf"])
            )
            source_html_rel = safe_relative(record["html_source"])
            source_html_path = ROOT / source_html_rel
            if args.sync_leo_html:
                source_html_path.parent.mkdir(parents=True, exist_ok=True)
                source_html_path.write_text(page_html, encoding="utf-8", newline="\n")
            else:
                if not source_html_path.is_file():
                    fail("Missing tracked Leo AI scholarly HTML source; run scripts/build.py --sync-leo-html.")
                tracked_html = source_html_path.read_text(encoding="utf-8")
                if tracked_html != page_html:
                    fail("Tracked Leo AI scholarly HTML is stale; run scripts/build.py --sync-leo-html.")
        else:
            page_html = scholarly_report_page(
                record, index, len(records), fragment, site_url, structured_data,
                integrity_records, records, keyword_profiles,
                registry_info["registry_version"], manifest_url, metadata.get("project", {})
            )

        # Keep generated HTML deterministic and compatible with git diff --check.
        page_html = "\n".join(line.rstrip() for line in page_html.splitlines()) + "\n"
        validate_report_layer_order(page_html, record["id"])
        validate_scholar_citation_metadata(page_html, record, site_url)
        output_path.write_text(page_html, encoding="utf-8")

        legacy_html = record.get("legacy_html")
        if legacy_html:
            legacy_path = OUT / safe_relative(legacy_html)
            legacy_path.parent.mkdir(parents=True, exist_ok=True)
            legacy_path.write_text(redirect_page(urljoin(site_url, record["html"]), record["title"]), encoding="utf-8")

    index_html = (ROOT / "index.html").read_text(encoding="utf-8")
    expected_headline = structured_data["website"]["headline"]
    source_h1 = re.findall(r"<h1\b[^>]*>(.*?)</h1>", index_html, flags=re.I | re.S)
    if len(source_h1) != 1:
        fail("The homepage must contain exactly one H1.")
    actual_headline = html.unescape(re.sub(r"<[^>]+>", "", source_h1[0])).strip()
    if actual_headline != expected_headline:
        fail("The homepage H1 does not match the canonical structured-data headline.")
    artifact_config = json.loads((ROOT / "metadata" / "artifact-metadata.json").read_text(encoding="utf-8"))
    homepage_artifact = next((item for item in artifact_config.get("artifacts", []) if item.get("id") == "dio-to-dio-home"), None)
    if not homepage_artifact or homepage_artifact.get("headline") != expected_headline:
        fail("The homepage headline diverges from resolved artifact metadata.")
    if CATALOGUE_START not in index_html or CATALOGUE_END not in index_html:
        fail("index.html must contain analysis catalogue markers.")
    cards = "\n".join(card(record, index, len(records)) for index, record in enumerate(records, start=1))
    replacement = f"{CATALOGUE_START}\n<div class=\"analysis-grid\">\n{cards}\n</div>\n{CATALOGUE_END}"
    index_html = re.sub(re.escape(CATALOGUE_START) + r".*?" + re.escape(CATALOGUE_END), lambda _: replacement, index_html, flags=re.S)
    home_profile = keyword_profiles.get("dio-to-dio-home")
    if home_profile is None:
        fail("Missing DIO to DIO homepage surface profile.")
    index_html = upsert_head_metadata(
        index_html, home_profile["keywords"], home_profile["keyword_profile_id"],
        registry_info["registry_version"], manifest_url
    )
    home_schema = jsonld_script(
        build_jsonld(
            structured_data, site_url, records, integrity_records,
            keyword_profiles=keyword_profiles
        )
    )
    if "</head>" not in index_html:
        fail("index.html is missing its closing head element.")
    index_html = index_html.replace("</head>", home_schema + "</head>", 1)
    (OUT / "index.html").write_text(index_html, encoding="utf-8")

    # Keep the shared navigation present and complete on the landing page and every report.
    published_pages = [
        OUT / "index.html",
        *[OUT / safe_relative(record["html"]) for record in records],
    ]
    css_text = (OUT / "assets" / "css" / "site.css").read_text(encoding="utf-8")
    if "position: sticky;" not in css_text or "top: 0;" not in css_text:
        fail("The shared site header must be sticky at the top of the viewport.")
    for page_path in published_pages:
        page_html = page_path.read_text(encoding="utf-8")
        if 'class="primary-nav"' not in page_html or 'class="mobile-menu"' not in page_html:
            fail(f"Missing desktop or mobile navigation in {page_path.relative_to(OUT)}")
        if 'class="resource-trigger"' not in page_html or 'aria-haspopup="true"' not in page_html:
            fail(f"Missing accessible desktop external-resources trigger in {page_path.relative_to(OUT)}")
        if "assets/js/site.js" not in page_html:
            fail(f"Missing navigation behaviour script in {page_path.relative_to(OUT)}")
        for resource_url, *_ in EXTERNAL_RESOURCES:
            escaped_url = html.escape(resource_url, quote=True)
            if escaped_url not in page_html:
                fail(f"Missing external resource in {page_path.relative_to(OUT)}: {resource_url}")
        project_repository = "https://github.com/dan-beranek/dio-to-dio"
        if page_path == OUT / "index.html":
            if project_repository not in page_html or "Website repository (GitHub)" not in page_html:
                fail("The landing page must link to the repository that publishes this website.")
        else:
            repository_link = f'<a href="{project_repository}" target="_blank" rel="noopener noreferrer">Website repository (GitHub)</a>'
            if repository_link not in page_html:
                fail(f"Missing website repository link in {page_path.relative_to(OUT)}")


    (OUT / "source-integrity.json").write_text(json.dumps({
        "algorithm": "SHA-256",
        "note": "Source hashes are calculated from unchanged repository files; Abstract-edition hashes identify the corresponding PDFs published by the website.",
        "sources": integrity_records
    }, indent=2) + "\n", encoding="utf-8")

    # Preserve the exact registry bytes used for this build; the manifest points to
    # that immutable build input and records its SHA-256 digest.
    (OUT / MANIFEST_FILENAME).write_text(
        json.dumps(surface_manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )
    (OUT / REGISTRY_SNAPSHOT_FILENAME).write_text(registry_text, encoding="utf-8")

    dataset_keywords = structured_data["dataset"]["keywords"]
    for artifact in surface_manifest["artifacts"]:
        page_path = OUT / safe_relative(artifact["paths"][0])
        if not page_path.is_file():
            fail(f"Expected generated page is missing: {artifact['paths'][0]}")
        validate_published_page_metadata(
            page_path.read_text(encoding="utf-8"),
            artifact["page_key"],
            artifact,
            registry_info["registry_version"],
            manifest_url,
            dataset_keywords,
        )

    dcat_jsonld, dcat_turtle = build_dcat_exports(structured_data, site_url, records, integrity_records)
    (OUT / "dataset.jsonld").write_text(dcat_jsonld, encoding="utf-8")
    (OUT / "dataset.ttl").write_text(dcat_turtle, encoding="utf-8")

    html_sitemap_urls = [urljoin(site_url, record["html"]) for record in records]
    preferred_pdf_sitemap_urls = []
    for record in records:
        pdf_filename = Path(record["pdf"]).stem + "-abstract-edition.pdf"
        pdf_output_path = OUT / "sources" / "pdf" / pdf_filename
        if not pdf_output_path.is_file():
            fail(f"{record['id']}: preferred PDF is missing from the published site: {pdf_filename}")
        preferred_pdf_sitemap_urls.append(
            urljoin(site_url, "sources/pdf/" + pdf_filename)
        )

    sitemap_urls = [site_url, *html_sitemap_urls, *preferred_pdf_sitemap_urls]
    if len(sitemap_urls) != len(set(sitemap_urls)):
        fail("The sitemap contains duplicate URLs.")
    if len(html_sitemap_urls) != len(records) or len(preferred_pdf_sitemap_urls) != len(records):
        fail("The sitemap must include one canonical HTML page and one preferred PDF per report.")

    sitemap = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">\n"
    sitemap += "\n".join(f"  <url><loc>{html.escape(url)}</loc></url>" for url in sitemap_urls)
    sitemap += "\n</urlset>\n"
    (OUT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {urljoin(site_url, 'sitemap.xml')}\n"
        "Agentmap: https://vocab.danielberanek.cz/.well-known/ard.json\n",
        encoding="utf-8"
    )

    llms_lines = [
        "# DIO to DIO", "",
        "A reflexive research portfolio examining how large language models reconstruct Digital Identity Optimization (DIO) and the Ontology of Digital Identity (ODI) when the framework is applied to its own distributed ecosystem.", "",
        "The portfolio presents eleven author-led research reports using large language models. All eleven share one author-designed research and prompt framework. Ten models received the prompt in three sequential phases, with a model-specific clarification in phase two; the local label for this component varies by report. Leo AI received one integrated prompt consolidating the substantive content of all three phases. These differences concern prompt delivery, not the research design. The reports retain distinct analytical approaches and are not ranked, harmonized, or synthesized. Each is available as unchanged Markdown sources, one PDF edition with an Abstract, and a faithful HTML representation.", "",
        "## Project", f"- Home: {site_url}", f"- Homepage H1: {structured_data['website']['headline']}", "- Repository: https://github.com/dan-beranek/dio-to-dio", "",
        "## Machine-readable dataset metadata",
        f"- DCAT JSON-LD: {urljoin(site_url, 'dataset.jsonld')}",
        f"- DCAT Turtle: {urljoin(site_url, 'dataset.ttl')}",
        f"- Source integrity manifest: {urljoin(site_url, 'source-integrity.json')}",
        f"- Resolved page metadata manifest: {manifest_url}",
        f"- Canonical keyword registry snapshot used by this build: {urljoin(site_url, REGISTRY_SNAPSHOT_FILENAME)}", "",
        "## Reports"
    ]
    for record in records:
        llms_lines.extend([
            f"### {record['model']}: {record['title']}",
            f"- Markdown: {urljoin(site_url, 'sources/markdown/' + Path(record['markdown']).name)}",
            f"- PDF edition with Abstract: {urljoin(site_url, 'sources/pdf/' + Path(record['pdf']).stem + '-abstract-edition.pdf')}",
            f"- HTML: {urljoin(site_url, record['html'])}",
            f"- Description: {record['description']}", ""
        ])
    (OUT / "llms.txt").write_text("\n".join(llms_lines), encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built {len(records)} report pages, copied {len(expected_md)} Markdown sources, and published {len(pdf_edition_records)} Abstract PDF editions. Original PDF sources remain in the repository only.")

if __name__ == "__main__":
    main()
