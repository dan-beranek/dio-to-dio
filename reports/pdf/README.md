# Original PDF reports and scholarly HTML publication pages

This directory contains the **eleven original PDF reports**, each preserved unchanged in the repository. The Markdown files in `../markdown/` are the authoritative text sources used to render the HTML report pages. They may include clearly documented post-generation Abstracts; these additions do not alter the original PDF files. The website build does not copy these original PDFs into its deployable output; it publishes one `*-abstract-edition.pdf` per report instead.

The directory also contains the tracked full-text HTML representation of the Leo AI report:

- `LeoAI-Implementation-Reconstruction-Resilience-DIO-ODI.pdf` — original PDF retained in the repository;
- `LeoAI-Implementation-Reconstruction-Resilience-DIO-ODI.html` — generated full-text HTML representation.

The other ten HTML report pages are generated beside their matching original PDFs under `sources/pdf/`. All eleven HTML pages use the shared publication rules in `scripts/build.py`. The previous `/analyses/<report>.html` routes are retained as noindex redirects to these PDF-adjacent canonical HTML pages.

## Document layers

Each generated page distinguishes three layers:

- **Paper content** (`data-document-layer="paper-content"`): opening Abstract and, where applicable, a separate structured Executive Summary; this is followed by the remaining report body.
- **Catalogue metadata** (`data-document-layer="catalogue-metadata"`): the separate Catalogue record, including report description, producing system, observation snapshot, prompt arrangement, graph approach, and (where applicable) Abstract provenance.
- **Publication metadata** (`data-document-layer="publication-metadata"`, `data-metadata-kind="source-rendering-note"`): a publication note about the source representation and any post-generation additions. This note is outside the paper body and is not part of the original report.

Both metadata blocks use the shared DIO Web Design System dark-surface palette. The report body itself remains a separate paper-content element and retains its reading surface.

## Abstract presentation rules

- A source Abstract remains an Abstract.
- A flat, unstructured Executive Summary is presented as **Abstract** in HTML, with its text left unchanged.
- When a separate Abstract precedes a structured Executive Summary, both blocks are shown: Abstract first, then the original Executive Summary with its sections and diagrams intact.
- Six flat Executive Summaries are promoted to Abstract without requesting new model generations.
- Gemini Deep Research receives a separate supplied Abstract; its original structured Executive Summary and diagram are retained.
- Mistral and Gemini 4 Hydrogen Extra-High supplied separate post-generation Abstracts. The Gemini 4 Hydrogen Extra-High text is an addition to the report originally produced by Gemini Pro Latest, not a change of original report attribution.

## Original PDFs and generated Abstract editions

The original PDF files must not be overwritten, regenerated, renamed, or moved by the website build. They remain in `reports/pdf/` in the repository and are excluded from the website output.

The website publishes exactly one PDF per report under a standardized filename, `*-abstract-edition.pdf`:
- Nine editions consist of a newly typeset Abstract front page and publication note followed by the unchanged original PDF pages.
- ChatGPT and Leo AI already contain an Abstract in their original PDFs. For these two reports, the public edition is a byte-identical copy under the same `*-abstract-edition.pdf` naming pattern; no duplicate Abstract page is added.

The original PDFs remain available in the repository, but are not separately linked or copied into the published website. The build emits `pdf-editions.json` with all eleven public edition paths, edition modes, page counts, and SHA-256 checksums for both the original source PDFs and the published editions. The original-source checksums are also included in `source-integrity.json`.

## Scholarly citation metadata

All eleven HTML report pages expose these Google Scholar citation meta tags in the document `<head>`:

- `citation_title`
- `citation_author`
- `citation_publication_date`
- `citation_pdf_url`

The PDF URL is absolute and always points to the single public `*-abstract-edition.pdf` for the report. Publication dates follow the dates printed in the source report title pages; where a source states only a month (Grok), the metadata does not invent a day. Citation metadata is intended to support scholarly discovery; it does not guarantee Google Scholar indexing or merging of HTML and PDF records.

The Leo AI scholarly header separates the author heading from affiliation and secondary identifiers. Affiliation, ORCID and email are rendered as paragraphs, with identifier text slightly smaller than the author heading rather than misrepresented as peer headings.

## Publication identity and scholarly discovery

The Leo AI page uses a scholarly citation header. It is placed beside the public Abstract edition and exposes the same bibliographic title, author, affiliation, contact point, publication date, and an absolute `citation_pdf_url` pointing to the sibling PDF.

The experiment tests whether explicit and consistent publication identity improves referential continuity and reconstructability across search engines and scholarly discovery systems. This is an experimental objective, not a claim that Google Scholar will necessarily index the page or merge the HTML and PDF records.

## Source and generation rules

- Markdown in `../markdown/` is the authoritative report-text source for generated HTML pages. Any post-generation additions must be clearly separated from the original report body and documented.
- The eleven original PDF files in this directory must not be overwritten, regenerated, renamed, or moved by the website build.
- The website build copies original PDFs unchanged and creates separately named Abstract editions from the Markdown opening material; it does not use a generated edition as a replacement for the original source.
- The Leo AI HTML page is generated from its Markdown source by `scripts/build.py`; do not edit the generated HTML manually.
- Generate and validate the HTML pages and PDF editions from the repository root:

```bash
python3 scripts/build.py --sync-leo-html
python3 scripts/build.py
```

The build verifies report-layer ordering and semantics, scholarly citation metadata on all report pages, Leo AI title/author structure and sibling original-PDF URL, the complete Catalogue record, the original PDF inventory and checksums, generated Abstract PDF page counts/checksums, and reproducibility of the generated HTML.

All eleven canonical HTML pages are co-located with their matching original PDFs. Only the Leo AI HTML representation is tracked in the source repository; the remaining ten are generated from Markdown at build time. The legacy `/analyses/` routes remain redirects. No duplicate original PDFs are required.
