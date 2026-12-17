# Repository guide — source reports and publishing

This repository contains the original Markdown reports and their matching PDFs. It is the source of truth for the public DIO to DIO research portfolio.

## Source locations

- Original Markdown: `reports/markdown/`
- Original PDF: `reports/pdf/`
- Factual report metadata: `metadata/analyses.json`
- Canonical author, website, project, and Dataset identity for JSON-LD/DCAT: `metadata/structured-data.json`
- Project landing-page template: `index.html`
- Build script: `scripts/build.py`

For every report, keep the Markdown and PDF basenames matched exactly.

## Source-file rules

- Preserve original Markdown and PDF files byte-for-byte unless a new source version is intentionally supplied.
- Do not add YAML front matter to the Markdown.
- Do not remove or split prompt appendices, references, tables, diagrams, or other report sections.
- Do not edit a report to make its structure match another report.
- Do not treat the catalogue description as a replacement for the report.
- Record a new or revised source pair and update its factual metadata deliberately; keep the original publication state recoverable through Git history.

## Build and validation

Requirements: Python 3 and Pandoc.

From the repository root, run:

```bash
python3 scripts/build.py
```

The public Markdown, PDF, and HTML links are intended to open in the browser; no `download` attribute is applied. GitHub Pages does not provide general per-file HTTP-header configuration, so the final deployment should be checked to confirm that Markdown is served as browser-readable text.

The build stops if:
- a Markdown/PDF source pair has no matching catalogue record, or the catalogue references an unavailable source;
- a listed Markdown or PDF source is missing;
- a Markdown/PDF filename pair does not match;
- the files in the source folders do not match the catalogue inventory;
- Pandoc or the source-preservation filter is unavailable.

Before rendering, the build validates the canonical Person identifier and ORCID `sameAs` link in `metadata/structured-data.json`. The Dataset license is declared as CC BY 4.0 and emitted as both Schema.org `license` and DCAT `dcterms:license`. Dataset `hasPart` uses direct URL values for the eleven canonical report pages, as required by Google's Dataset structured-data profile; it does not use general `CreativeWork` references. The build validates these structures, emits a consistent Schema.org graph on the landing page and each report page, and rejects hand-edited JSON-LD in generated HTML.

The build then:
- renders the Markdown source to HTML using Pandoc;
- keeps the report body separate from factual catalogue metadata;
- copies the original Markdown and PDF sources into the deployable output unchanged;
- records SHA-256 digests for all original Markdown and PDF source documents;
- generates the landing-page cards with the consistent `Markdown · PDF · HTML` browser links, individual report pages, sitemap, robots.txt, and llms.txt;
- emits Schema.org Dataset/DataDownload nodes and DCAT 3 JSON-LD/Turtle catalogues with explicit distributions, canonical DIO/ODI SKOS subject links, media types, and SHA-256 checksums for the original Markdown/PDF files.

LaTeX used only for the original title-page typography is represented with equivalent HTML typography. A print-only page-break command does not create an empty web page. Unrecognized raw TeX is retained visibly rather than silently discarded.

## GitHub Pages

The GitHub Actions workflow builds the static output after relevant changes are pushed to `main`. Set the Pages deployment source to **GitHub Actions** in repository settings if this has not already been done.

Expected URL:

<https://dan-beranek.github.io/dio-to-dio/>
