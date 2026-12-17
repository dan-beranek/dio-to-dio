# DIO to DIO

**A reflexive research portfolio on the reconstruction of Digital Identity Optimization (DIO) and the Ontology of Digital Identity (ODI) by large language models.**

The public portfolio brings together author-led research reports produced using different large language models. The author defines and directs the research; each model contributes a distinct analytical reading of the distributed DIO/ODI ecosystem.

## Research design

The common research assignment establishes the object of inquiry and broad analytical directions: DIO/ODI-native exploration and graph-theoretical examination. It does not prescribe a single interpretation, graph schema, node/edge taxonomy, observation boundary, metric set, or conclusion.

Each report retains its own analytical framing, methodological choices, evidence boundary, graph model, appendices, and conclusions. Eleven reports are currently included. Ten document the same three-phase prompt design: an initial research assignment, a follow-up methodological clarification with a model-specific clarification/addendum/correction in the second phase, and a final integration instruction. The local label and wording of the second-phase model-specific component vary by report; these variations do not change the common research design. Leo AI received a single integrated prompt consolidating the substantive content of all three phases, rather than the phases being delivered sequentially or a separate second-phase clarification being specified. The reports are not ranked or harmonized.

The project-level research question is:

> How do large language models reconstruct and examine Digital Identity Optimization (DIO) when the framework is applied to itself, and what do their distinct interpretations and graph-theoretical analyses reveal about the DIO/ODI ecosystem?

## Canonical DIO/ODI reference resources

For the framework's canonical terminology and current machine-readable reference state, consult the separately maintained DIO/ODI Reference Model. Its current archived release is v0.9.0 and integrates the Semantic Change Feed snapshot v0.1.1 (45 events through 9 November 2026). The separately maintained live feed is v0.1.14, with 63 documented events through 25 November 2026. The Research Genealogy records source-linked research objects, processes and thematic threads; Genealogical Foundations provides an interpretive account of the historical, professional, intellectual and methodological lines documented there. These resources provide canonical terminology and research provenance; they do not harmonize, constrain or replace the distinct analytical choices and conclusions in the individual reports.

- **Archived Reference Model v0.9.0:** https://doi.org/10.5281/zenodo.24085589
- **Reference Model source repository:** https://github.com/dan-beranek/dio-odi-reference-model/
- **Reference Vocabulary v0.2.2:** https://vocab.danielberanek.cz/dio-odi/
- **Research Genealogy:** https://vocab.danielberanek.cz/research-genealogy/
- **Genealogical Foundations:** https://vocab.danielberanek.cz/research-genealogy/foundations/
- **Live Semantic Change Feed:** https://vocab.danielberanek.cz/semantic-change-feed/

## Homepage identity and H1

The homepage H1 identifies this portfolio as **DIO to DIO: when framework studies itself**. Its editorial form is intentionally distinct from the website/entity name `DIO to DIO`: the H1 frames the subject of this particular page rather than redefining the identity of the website.

The homepage follows the shared [DIO/ODI Project Landing-Page Identity and H1 Guidance](https://github.com/dan-beranek/dio-odi-reference-model/blob/main/docs/project-landing-page-identity-and-h1-guidance.md). That guidance applies to the project's landing page; it is not a template for individual research reports. Report titles and their H1 structure remain tied to each report's own identity and source content.

The build validates consistency between the authored homepage H1, the declared `CollectionPage.headline`, and the resolved homepage artifact metadata. It does not require the H1 to equal `WebSite.name`, the HTML `<title>`, or the report titles.

## Publication principles

- The original Markdown files in `reports/markdown/` are the authoritative text sources.
- Individual HTML report pages are generated from those Markdown files using Pandoc. The conversion is a presentation transformation; it does not rewrite, shorten, or editorially normalize report prose.
- The eleven original PDFs in `reports/pdf/` are copied to the published site unchanged at their established URLs. Nine reports also receive a separately generated **PDF edition with Abstract**: a clearly identified Abstract front-matter page followed by the unchanged original PDF. On report pages, the visible PDF action points only to the Abstract edition where one exists; the original PDF URL remains live for existing references and provenance, but is not shown as a second download choice. ChatGPT and Leo AI already contain an Abstract in their original PDFs, so those original files remain their single preferred PDF.
- The two reports that already contained an Abstract in their original PDF (ChatGPT and Leo AI) do not receive redundant derivative editions. Leo AI also retains its full-text HTML scholarly pilot beside its original PDF.
- Each catalogue record retains its Markdown, HTML, and original PDF assets; nine also have an Abstract PDF edition. The homepage and each report page present a single preferred PDF action: the edition where available, otherwise the original PDF. The original files remain directly reachable at their established URLs and continue to appear in machine-readable source-distribution metadata. All eleven canonical HTML report pages are published under `sources/pdf/`; the Leo AI scholarly HTML pilot is tracked in the repository, while the other ten pages are generated from Markdown at build time. The previous `/analyses/<report>.html` URLs remain available as `noindex,follow` redirects with canonical links to the PDF-adjacent HTML pages.
- Factual descriptions and report metadata are maintained separately in `metadata/analyses.json`.
- Shared Schema.org JSON-LD identity and Dataset metadata are maintained in `metadata/structured-data.json` and rendered consistently into the landing page and all report pages.
- The Dataset declares the project's Creative Commons Attribution 4.0 International (CC BY 4.0) license using the canonical versioned license URL; the same license is exposed in the DCAT JSON-LD and Turtle catalogues.
- The build emits a DCAT 3 dataset catalogue as `dataset.jsonld` and `dataset.ttl`, with explicit distributions, media types, canonical DIO/ODI SKOS subject URIs, and SHA-256 checksums for the original Markdown/PDF sources. Generated PDF editions and their provenance/checksums are listed separately in `pdf-editions.json`.
- The portfolio provides a common publishing format, not a common interpretation.
- HTML page-level keyword profiles are resolved from the canonical DIO/ODI C0–C6 registry; each report has its own profile. These page profiles do not rewrite the source Markdown/PDF keyword metadata or the shared Dataset keyword list.
- The build emits `resolved-artifact-metadata.json` and `keyword-registry.resolved.json` to record the exact approved registry version, SHA-256, profile selectors, rationales, and resolved per-page keyword sequences.
- Any future meta-analysis would have its own research question, method, and standalone publication.

## Repository structure

```text
.
├── .github/workflows/pages.yml
├── assets/
│   ├── brand/                 # Canonical DIO/ODI SVG files
│   └── css/site.css
├── docs/                     # Development notes and publication case studies
├── metadata/
│   ├── analyses.json          # Factual report catalogue
│   └── structured-data.json   # Person, project, website, Dataset and DIO/ODI subjects
├── reports/
│   ├── markdown/              # Original author-led research reports
│   └── pdf/                   # Original PDFs + one Leo AI scholarly HTML pilot
├── scripts/
│   ├── build.py               # Static site generator
│   └── filters/preserve-title.lua
├── index.html                 # Project landing-page template
└── README.md
```

The generated `site/` directory contains the deployable static website, individual HTML pages, unchanged Markdown/PDF sources, machine-readable Dataset catalogues, and source-integrity metadata. It is a build output and is not maintained by hand.

## Build locally

Requirements: Python 3, [Pandoc](https://pandoc.org/), Poppler utilities, DejaVu Sans fonts, and the Python packages `pypdf` and `reportlab`.

From the repository root:

```bash
python3 scripts/build.py
```

The build verifies every Markdown/PDF pair and exact filename matching, checks that the catalogue and source inventory agree, copies all eleven original PDFs byte-for-byte to their established public URLs, and generates nine separately named Abstract PDF editions without replacing the originals. It then builds the static pages, citation metadata, PDF-edition manifest, sitemap, robots.txt, and `llms.txt`. The sitemap includes the landing page, all eleven canonical report HTML pages, and one preferred PDF per report: the Abstract edition where generated, otherwise the original PDF. Original PDF URLs remain live but are not duplicated as visible download actions on report pages where an Abstract edition is available.

## GitHub Pages

The workflow in `.github/workflows/pages.yml` builds and deploys the site after relevant changes are pushed to `main`. In repository settings, configure **Settings → Pages → Build and deployment → Source → GitHub Actions**.

Expected project URL: <https://dan-beranek.github.io/dio-to-dio/>.

## Visual identity

The logo assets in `assets/brand/` are exact copies of the canonical DIO/ODI SVG files from the author's [DIO/ODI concept repository](https://github.com/dan-beranek/dio-odi-autorsky-koncept). They are not redrawn or approximated.

## Scholarly HTML and DIO optimization experiment

The publication layer is part of an ongoing DIO optimization experiment. The current iteration makes the paper's opening material, catalogue metadata, and publication-stage additions separately identifiable.

For the complete development chronology, report-by-report Abstract provenance, date semantics, PDF-edition policy and validation record, see the [Abstract publication layer development case study](docs/abstract-publication-case-study.md).

- **Paper-content layer:** an Abstract appears before the Catalogue record. A flat, unstructured source Executive Summary is presented as Abstract without changing its prose. If a distinct Abstract is followed by a structured Executive Summary, both are retained in order; the original Executive Summary, including its subsections and figures, remains intact. Post-generation Abstracts are kept separate from the original report body and their provenance is recorded.
- **Catalogue-metadata layer:** the Catalogue record follows the paper opening and is explicitly marked with `data-document-layer="catalogue-metadata"`. It describes the report and its production context; it is not a section of the paper. Where an Abstract was generated in a follow-up, the record also identifies its prompt and provenance.
- **Publication-metadata note:** the publication note is explicitly marked with `data-document-layer="publication-metadata"` and `data-metadata-kind="source-rendering-note"`. It sits outside the paper body and uses the same dark surface treatment as the Catalogue record.
- **Abstract naming:** `Abstract` is the standard heading. Six flat Executive Summary sections are promoted under this heading in HTML, without rewriting the source Markdown. Gemini Deep Research has a separate supplied Abstract followed by its original structured Executive Summary, which remains intact with its diagram.
- **Model authorship and attribution:** source summaries reused as Abstracts retain their original model authorship. The separately supplied Mistral and Gemini Deep Research abstracts are attributed to those models; their exact historical prompts, generation dates, and deployment versions were not all included with the supplied text and are not inferred. The Abstract for the original Gemini Pro Latest report was supplied by Gemini 4 Hydrogen Extra-High in Google AI Studio; the original report remains attributed to Gemini Pro Latest.
- **PDF integrity and editions:** the eleven original PDFs are preserved unchanged and copied byte-for-byte to the published site at their existing URLs. For nine reports, the build creates a new file named `*-abstract-edition.pdf`: a separately typeset Abstract front page followed by the pages of the original PDF. These editions are the only PDF download action displayed for those reports; the original URLs remain resolvable and retained in structured distribution metadata. ChatGPT and Leo AI keep their original PDFs as the sole PDF download because those files already contain an Abstract.

- **Scholarly citation metadata:** all eleven HTML report pages expose the four Google Scholar citation meta tags: `citation_title`, `citation_author`, `citation_publication_date`, and an absolute `citation_pdf_url`. The latter points to the Abstract edition where one is generated, otherwise to the original PDF. The report-page download row exposes only that preferred target; original PDF URLs remain available as stable source assets and machine-readable distributions. Publication dates are centrally recorded in `metadata/analyses.json` from the dates printed in the source report title pages; Grok is dated only to November 2026 because its source gives no day. These tags support discovery but do not guarantee Google Scholar indexing or record merging.

### Standard follow-up prompt

Prompt ID `ABSTRACT-FU-01`. This is the standardized prompt now used for future same-model follow-up requests. It must not be retroactively attributed to an earlier supplied abstract unless the original prompt is available:

> Using the full paper you produced in this conversation, write a single-paragraph scholarly abstract of approximately 150–200 words.
>
> Faithfully summarize the paper’s research aim, scope, approach, principal findings, and conclusions. Include material limitations where relevant. Base every statement solely on the paper, preserve its terminology and degree of certainty, and do not introduce unsupported information, claims, interpretations, or recommendations.
>
> Return only the abstract text, without a heading, keywords, citations, or commentary.

### Abstract provenance register

- **Mistral — completed:** the author supplied a 197-word text on 16 December 2026 and attributed it to Mistral. The text is reproduced verbatim. The exact generation date, original follow-up prompt, and model/deployment version were not included with the supplied response. The original report body and original PDF remain unchanged.
- **Gemini Deep Research — completed:** the author supplied a 177-word text on 16 December 2026 and attributed it to Gemini Deep Research. It is reproduced verbatim as a new Abstract before the original structured Executive Summary. The exact generation date, original prompt, and deployment version were not included with the supplied response.
- **Gemini Pro Latest report — completed with replacement model:** the 197-word Abstract was supplied on 16 December 2026 and attributed to Gemini 4 Hydrogen Extra-High (Extra-High mode, Google AI Studio), because the original Gemini Pro service had become paid. The original report remains attributed to Gemini Pro Latest; the replacement model is identified separately. The exact generation date and original follow-up prompt were not included with the supplied response.
- **Lumo — completed:** the Lumo-authored Abstract was supplied by the project author on 17 December 2026 and is reproduced verbatim in the canonical Markdown. The available record does not establish its exact generation date, original prompt, or model/deployment version. Lumo's original structured Executive Summary remains unchanged immediately after the Abstract.
- For the supplied texts listed above, the exact historical prompt is not asserted. Prompt `ABSTRACT-FU-01` is the standardized method for future follow-up requests.

The experiment evaluates whether visible abstracts, stable scholarly citation metadata, and explicit separation of paper content from catalogue metadata improve machine parsing, semantic layer recognition, and reconstruction across discovery systems. These are research objectives, not claims of guaranteed indexing or record merging.
