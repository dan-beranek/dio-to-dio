# Original PDF reports and scholarly HTML pilot

This directory contains the **eleven original PDF reports**, each preserved unchanged. The Markdown files in `../markdown/` remain their authoritative text sources.

The directory also contains one intentionally co-located HTML file:

- `LeoAI-Implementation-Reconstruction-Resilience-DIO-ODI.pdf` — original PDF;
- `LeoAI-Implementation-Reconstruction-Resilience-DIO-ODI.html` — full-text HTML representation of the same report.

## Why this directory contains an HTML file

The Leo AI page is the first pilot in a DIO-oriented publication experiment. Its HTML representation is placed beside the original PDF to provide an explicit, machine-readable relationship between two representations of the same report: identical bibliographic title, author, affiliation, contact point, publication date, and an absolute `citation_pdf_url` pointing to the sibling PDF.

The experiment tests whether a more explicit and consistent publication identity improves the report's referential continuity and reconstructability across search engines and scholarly discovery systems. This is an experimental objective, not a claim that Google Scholar will necessarily index the page or merge the HTML and PDF records.

The page preserves the original catalogue record (description, producing system, observation snapshot, prompt arrangement, and graph approach) before the complete report text. The paper title is the sole H1. The author is the immediately following H3; affiliation, ORCID and plain-text email share the next H3 line, followed by the publication date. The model-context subtitle is styled as supporting text rather than inserted between title and author. Catalogue and report section headings remain smaller than the author line and follow a normalized hierarchy. Existing references are rendered as ordered lists.

The remaining ten reports keep their current HTML pages under `/analyses/` while the pilot's presentation and discoverability are evaluated. If the pilot is accepted, the same publishing pattern can be extended through the shared generator.

## Source and generation rules

- Markdown in `../markdown/` is the authoritative report text.
- The eleven original PDF files in this directory must not be overwritten, regenerated, renamed, or moved.
- The Leo AI HTML page is generated from its Markdown source by `scripts/build.py`; do not edit the generated HTML manually.
- Generate and validate the pilot page from the repository root:

```bash
python3 scripts/build.py --sync-leo-html
python3 scripts/build.py
```

The build verifies the citation metadata, title/author heading structure, location of the complete catalogue record, sibling PDF URL, PDF size and text extraction, and reproducibility of the generated HTML.

The presence of the Leo AI HTML file is deliberate. It is the only HTML file in this directory during the pilot stage; no other auxiliary files or duplicate PDFs are required.
