# Original PDF reports and scholarly HTML pilot

This directory contains the **eleven original PDF reports**, each preserved unchanged. The Markdown files in `../markdown/` remain their authoritative text sources.

The directory also contains one intentionally co-located HTML file:

- `LeoAI-Implementation-Reconstruction-Resilience-DIO-ODI.pdf` — original PDF;
- `LeoAI-Implementation-Reconstruction-Resilience-DIO-ODI.html` — full-text HTML representation of the same report.

## Why this directory contains an HTML file

The Leo AI page is the first pilot in a DIO-oriented publication experiment. Its HTML representation is placed beside the original PDF to provide an explicit, machine-readable relationship between two representations of the same report: identical bibliographic title, author, affiliation, contact point, publication date, and an absolute `citation_pdf_url` pointing to the sibling PDF.

The experiment tests whether a more explicit and consistent publication identity improves the report's referential continuity and reconstructability across search engines and scholarly discovery systems. This is an experimental objective, not a claim that Google Scholar will necessarily index the page or merge the HTML and PDF records.

The page preserves the original catalogue record (description, producing system, observation snapshot, prompt arrangement, and graph approach) before the complete report text. Its bibliographic hierarchy is H1 for the paper title, H2 for the model-context subtitle (*Author-Led Research Using Leo AI*), and H3 for the author, affiliation/identifiers, and publication date. The H2 is intentionally styled as italic supporting text at normal body-text size; all H3 bibliographic lines share the same visual level. Only the paper header (title, subtitle, author details, date, report label, and source links) is center-aligned. The catalogue record and the complete report—including the Abstract heading, abstract text, and keywords—are left-aligned. Report section headings retain their normalized hierarchy, and existing references are rendered as ordered lists.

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
