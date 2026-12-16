# Original PDF reports and scholarly HTML publication pages

This directory contains the **eleven original PDF reports**, each preserved unchanged. The Markdown files in `../markdown/` remain their authoritative text sources.

The directory also contains the tracked full-text HTML representation of the Leo AI report:

- `LeoAI-Implementation-Reconstruction-Resilience-DIO-ODI.pdf` — original PDF;
- `LeoAI-Implementation-Reconstruction-Resilience-DIO-ODI.html` — generated full-text HTML representation.

The other ten HTML report pages are generated under `analyses/`. All eleven HTML pages use the shared publication rules in `scripts/build.py`.

## Document layers

Each generated page distinguishes three layers:

- **Paper content** (`data-document-layer="paper-content"`): opening material from the paper itself, including an Abstract where the source contains one, followed by the remaining report body.
- **Catalogue metadata** (`data-document-layer="catalogue-metadata"`): the separate Catalogue record, including report description, producing system, observation snapshot, prompt arrangement, and graph approach.
- **Publication metadata** (`data-document-layer="publication-metadata"`, `data-metadata-kind="source-rendering-note"`): the `Original report` label and the explanatory note about HTML rendering and the availability of the original PDF and Markdown files. This is a publishing/provenance note, not part of the author's paper.

Both metadata blocks use the shared DIO Web Design System dark-surface palette. The report body itself remains a separate paper-content element and retains its reading surface.

The opening section is promoted from the existing Markdown source where available. A concise, unstructured `Executive Summary` that functions as the report's scholarly abstract is rendered under the standard heading **Abstract** in HTML only. The original Markdown heading and PDF remain unchanged. A structured Executive Summary with its own subordinate sections or figures retains its distinct label.

### Source-specific exceptions and current status

- **Gemini Deep Research:** its Executive Summary has internal structure and a diagram. It remains labelled **Executive Summary** and is promoted as a distinct paper-content block rather than being renamed to Abstract.
- **Gemini Pro Latest and Mistral:** neither source contains an Abstract or Executive Summary. Their abstracts will be requested from the same LLM that produced each report, using the original research assignment and relevant original prompt context. No other model will author or rewrite them. The exact follow-up instruction, model identity/version, generation date, and returned text will be recorded as provenance. Once reviewed, each response will be stored in the corresponding `html_abstract_override` field in `metadata/analyses.json` and rendered as an Abstract in the HTML paper-content layer.
- **Other reports:** a source Abstract is retained as Abstract; a concise, unstructured Executive Summary is promoted as Abstract in HTML only. The source Markdown and PDF are not renamed or edited.

The generation step for Gemini Pro Latest and Mistral is pending retrieval of their original task prompts and the corresponding model responses. No replacement abstract has been drafted or inserted by the publishing pipeline.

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
