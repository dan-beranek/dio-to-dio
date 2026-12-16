# Original PDF reports and scholarly HTML publication pages

This directory contains the **eleven original PDF reports**, each preserved unchanged. The Markdown files in `../markdown/` remain their authoritative text sources.

The directory also contains the tracked full-text HTML representation of the Leo AI report:

- `LeoAI-Implementation-Reconstruction-Resilience-DIO-ODI.pdf` — original PDF;
- `LeoAI-Implementation-Reconstruction-Resilience-DIO-ODI.html` — generated full-text HTML representation.

The other ten HTML report pages are generated under `analyses/`. All eleven HTML pages use the shared publication rules in `scripts/build.py`.

## Document layers

Each generated page distinguishes two layers:

- **Paper content** (`data-document-layer="paper-content"`): opening material from the paper itself, including an Abstract where the source contains one. It appears immediately after the paper header.
- **Catalogue metadata** (`data-document-layer="catalogue-metadata"`): the separate Catalogue record, including report description, producing system, observation snapshot, prompt arrangement, and graph approach. It is rendered as a visually distinct metadata panel.

The opening section is promoted from the existing Markdown source; no new abstract text is generated. A simple, unstructured `Executive Summary` is presented as `Abstract` in HTML only. The source Markdown and original PDF retain their original wording and headings.

### Source-specific exceptions

- The Gemini Deep Research report contains a structured Executive Summary with its own subsections and diagram. It remains labelled **Executive Summary** and is promoted as a distinct paper-content block rather than being renamed to Abstract.
- The Gemini Pro Latest and Mistral reports do not contain a separate Abstract or Executive Summary section. No synthetic abstract is added; their report text begins after the Catalogue record. Any later editorial abstract for these reports must be explicitly supplied as a page-level override rather than inferred by the generator.

These distinctions are enforced through the shared generator and its page-layer validation.

## Publication identity and scholarly discovery

The Leo AI page uses a scholarly citation header. It is placed beside the original PDF and exposes the same bibliographic title, author, affiliation, contact point, publication date, and an absolute `citation_pdf_url` pointing to the sibling PDF.

The experiment tests whether explicit and consistent publication identity improves referential continuity and reconstructability across search engines and scholarly discovery systems. This is an experimental objective, not a claim that Google Scholar will necessarily index the page or merge the HTML and PDF records.

## Source and generation rules

- Markdown in `../markdown/` is the authoritative report text.
- The eleven original PDF files in this directory must not be overwritten, regenerated, renamed, or moved.
- The Leo AI HTML page is generated from its Markdown source by `scripts/build.py`; do not edit the generated HTML manually.
- Generate and validate the HTML pages from the repository root:

```bash
python3 scripts/build.py --sync-leo-html
python3 scripts/build.py
```

The build verifies report-layer ordering and semantics, the Leo AI citation metadata and title/author heading structure, the complete Catalogue record, the sibling PDF URL, PDF size and text extraction, and reproducibility of the generated HTML.

The presence of the co-located Leo AI HTML file is deliberate. No duplicate PDFs are required.
