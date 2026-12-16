# Original PDF and HTML research reports

This directory intentionally contains **two co-located representations of each research report**:

- the original PDF file, preserved unchanged;
- the corresponding full-text HTML file, with the same filename stem.

The HTML files are not accidental additions to a PDF directory and are not separate research works. They are the accessible, machine-readable full-text representations of the same eleven author-led reports. Keeping each HTML page beside its PDF gives both representations a common publication path and lets the HTML bibliographic metadata identify its sibling PDF through an absolute `citation_pdf_url`.

## Why HTML is stored beside PDF

The co-location is part of a DIO-oriented publication experiment. It tests whether a managed research identity becomes easier for search engines, scholarly discovery systems and other observers to reconstruct when its representations share a consistent publication location, title, named author, affiliation, contact point, publication date, and explicit HTML-to-PDF relationship.

The experiment is intended to strengthen the **referential continuity and reconstructability** of the report as a managed digital entity across HTML and PDF representations. It also provides a way to observe whether a semantically structured HTML full text improves machine recognition and scholarly discovery. This is an experimental design objective, not a claim that Google Scholar will necessarily index every report or that the metadata guarantees a particular discovery outcome.

Google Scholar's inclusion guidance recommends bibliographic metadata in HTML and specifies that, when an HTML page contains only an abstract and the full text is in a separate PDF, the PDF URL should be in the same subdirectory as that HTML abstract. These report pages contain the full text, but co-location also satisfies that stricter directory arrangement. The HTML pages additionally use a single paper-title H1, a structured author block, hierarchical section headings, bibliographic metadata and numbered reference lists where the source report contains references.

## Source and generation rules

- The Markdown files in `../markdown/` remain the authoritative text sources.
- The PDF files in this directory are the original publication files. **Do not overwrite, regenerate, rename, or move them as part of the HTML work.**
- The HTML files in this directory are generated from the matching Markdown files by `scripts/build.py`. Do not edit them manually.
- Generate or refresh all eleven tracked HTML files from the repository root with:

```bash
python3 scripts/build.py --sync-html-sources
```

- Validate that the tracked HTML files match the generated publication pages with:

```bash
python3 scripts/build.py
```

Each report has one PDF and one HTML file with the same basename. The build checks that the inventory matches the catalogue, verifies bibliographic metadata and heading structure, confirms that the linked PDF exists and is below 5 MB, and checks PDF text extraction when `pdftotext` is available.

## Published URLs and legacy paths

The GitHub repository source directory is `reports/pdf/`. On GitHub Pages, the paired files are published under:

`https://dan-beranek.github.io/dio-to-dio/sources/pdf/`

The former catalogue URLs under `/analyses/` remain available as immediate redirect pages pointing to the new full-text HTML URLs. They are legacy navigation endpoints, not canonical report pages.

The directory should contain only this README, the eleven original PDF files, and their eleven generated HTML counterparts.
