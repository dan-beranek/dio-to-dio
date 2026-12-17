# Original PDF reports and scholarly HTML publication pages

This directory contains the **eleven original PDF reports**, each preserved unchanged. The Markdown files in `../markdown/` are the authoritative text sources used to render the HTML report pages. They may include clearly documented post-generation Abstracts; these additions do not alter the original PDF files.

For the development chronology, report-level Abstract provenance and the distinction between original PDFs and derivative editions, see the [Abstract publication layer development case study](../../docs/abstract-publication-case-study.md).

The directory also contains the tracked full-text HTML representation of the Leo AI report:

- `LeoAI-Implementation-Reconstruction-Resilience-DIO-ODI.pdf` — original PDF;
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
- Lumo supplied a separate model-authored Abstract. Its original structured Executive Summary is retained unchanged immediately after it; the available record does not establish the Abstract's exact generation date, original prompt, or model/deployment version.

## Original PDFs and generated Abstract editions

The original PDF files must not be overwritten, regenerated, renamed, or moved by the website build. The site copies all eleven original PDFs unchanged.

Nine reports receive a separately generated PDF edition named `*-abstract-edition.pdf`. Each edition consists of a newly typeset front page containing the Abstract and a short provenance/publication note, followed by the original PDF pages. It is therefore a transparent derivative edition: no original report pages are rewritten or removed. On report pages, the Abstract edition is the single visible PDF download action; the original PDF remains deployed at its established URL for existing links and provenance, and remains represented in machine-readable distribution metadata.

ChatGPT and Leo AI already contain an Abstract in their original PDFs, so no duplicate edition is generated for them.

The build emits `pdf-editions.json` with the generated edition paths, source heading, page counts, and SHA-256 checksums for both original and derived files. The original-file checksums are also included in `source-integrity.json`; derivative files are not misrepresented as original sources.

## Scholarly citation metadata

All eleven HTML report pages expose these Google Scholar citation meta tags in the document `<head>`:

- `citation_title`
- `citation_author`
- `citation_publication_date`
- `citation_pdf_url`

The PDF URL is absolute and points to the generated Abstract edition where present, otherwise to the original PDF. Publication dates follow the dates printed in the source report title pages; where a source states only a month (Grok), the metadata does not invent a day. Citation metadata is intended to support scholarly discovery; it does not guarantee Google Scholar indexing or merging of HTML and PDF records.

The Leo AI scholarly header separates the author heading from affiliation and secondary identifiers. Affiliation, ORCID and email are rendered as paragraphs, with identifier text slightly smaller than the author heading rather than misrepresented as peer headings.

## Publication identity and scholarly discovery

The Leo AI page uses a scholarly citation header. It is placed beside its original PDF, which already contains an Abstract and therefore remains the report's single preferred PDF. It exposes the same bibliographic title, author, affiliation, contact point, publication date, and an absolute `citation_pdf_url` pointing to that sibling PDF.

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

The build verifies report-layer ordering and semantics, scholarly citation metadata on all report pages, Leo AI title/author structure and sibling original-PDF URL, the complete Catalogue record, all eleven original PDF URLs and checksums, the nine generated Abstract PDF page counts/checksums, one visible preferred PDF link per report page, and reproducibility of the generated HTML.

All eleven canonical HTML pages are co-located with their matching original PDFs. Only the Leo AI HTML representation is tracked in the source repository; the remaining ten are generated from Markdown at build time. The legacy `/analyses/` routes remain redirects. No duplicate original PDFs are required.
