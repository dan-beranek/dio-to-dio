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

## Publication principles

- The original Markdown files in `reports/markdown/` are the authoritative text sources.
- Individual HTML report pages are generated from those Markdown files using Pandoc. The conversion is a presentation transformation; it does not rewrite, shorten, or editorially normalize report prose.
- The eleven original PDFs in `reports/pdf/` remain unchanged in the repository and are not copied to the published website as separate files. The website publishes exactly one PDF per report under the standardized `*-abstract-edition.pdf` name. Nine editions prepend a separately typeset Abstract page to the unchanged original PDF; two are byte-identical copies because ChatGPT and Leo AI already have an Abstract in their original PDFs.
- ChatGPT and Leo AI already contain an Abstract in their original PDFs. Their public `*-abstract-edition.pdf` files are byte-identical copies under the standard naming pattern; the build does not insert a duplicate Abstract page. Leo AI's tracked scholarly HTML is also published beside its public edition.
- Each catalogue record exposes Markdown, HTML, and one PDF edition with Abstract. All eleven canonical HTML report pages are published under `sources/pdf/`; the corresponding `*-abstract-edition.pdf` is the only PDF file exposed by the website. Original source PDFs remain in `reports/pdf/` in the repository. The Leo AI scholarly HTML pilot is tracked in the repository, while the other ten pages are generated from Markdown at build time. The previous `/analyses/<report>.html` URLs remain available as `noindex,follow` redirects with canonical links to the published HTML pages.
- Factual descriptions and report metadata are maintained separately in `metadata/analyses.json`.
- Shared Schema.org JSON-LD identity and Dataset metadata are maintained in `metadata/structured-data.json` and rendered consistently into the landing page and all report pages.
- The Dataset declares the project's Creative Commons Attribution 4.0 International (CC BY 4.0) license using the canonical versioned license URL; the same license is exposed in the DCAT JSON-LD and Turtle catalogues.
- The build emits a DCAT 3 dataset catalogue as `dataset.jsonld` and `dataset.ttl`, with Markdown, public PDF-edition, and HTML distributions. The DCAT distribution checksums identify the public files; original-source hashes remain in `source-integrity.json`, while `pdf-editions.json` records both source and edition hashes and each edition's provenance/mode.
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

The generated `site/` directory contains the deployable static website, individual HTML pages, unchanged Markdown sources, the single public PDF edition per report, machine-readable Dataset catalogues, and source-integrity metadata. Original PDF files remain in the repository source tree and are excluded from the deployable output. It is a build output and is not maintained by hand.

## Build locally

Requirements: Python 3, [Pandoc](https://pandoc.org/), Poppler utilities, DejaVu Sans fonts, and the Python packages `pypdf` and `reportlab`.

From the repository root:

```bash
python3 scripts/build.py
```

The build verifies every Markdown/PDF pair and exact filename matching, checks that the catalogue and source inventory agree, retains original source PDFs unchanged in the repository while excluding them from the deployable website, and calculates SHA-256 hashes for the source files. It generates nine Abstract PDF editions with separately typeset front matter and byte-copies the two original PDFs that already contain an Abstract, using the same `*-abstract-edition.pdf` public filename pattern for all eleven reports. It then builds the static pages, citation metadata, PDF-edition manifest, sitemap, robots.txt, and `llms.txt`. The sitemap includes the landing page, all eleven canonical report HTML pages, and exactly one Abstract edition PDF per report, for 23 URLs.

## GitHub Pages

The workflow in `.github/workflows/pages.yml` builds and deploys the site after relevant changes are pushed to `main`. In repository settings, configure **Settings → Pages → Build and deployment → Source → GitHub Actions**.

Expected project URL: <https://dan-beranek.github.io/dio-to-dio/>.

## Visual identity

The logo assets in `assets/brand/` are exact copies of the canonical DIO/ODI SVG files from the author's [DIO/ODI concept repository](https://github.com/dan-beranek/dio-odi-autorsky-koncept). They are not redrawn or approximated.

## Scholarly HTML and DIO optimization experiment

The publication layer is part of an ongoing DIO optimization experiment. The current iteration makes the paper's opening material, catalogue metadata, and publication-stage additions separately identifiable.

- **Paper-content layer:** an Abstract appears before the Catalogue record. A flat, unstructured source Executive Summary is presented as Abstract without changing its prose. If a distinct Abstract is followed by a structured Executive Summary, both are retained in order; the original Executive Summary, including its subsections and figures, remains intact. Post-generation Abstracts are kept separate from the original report body and their provenance is recorded.
- **Catalogue-metadata layer:** the Catalogue record follows the paper opening and is explicitly marked with `data-document-layer="catalogue-metadata"`. It describes the report and its production context; it is not a section of the paper. Where an Abstract was generated in a follow-up, the record also identifies its prompt and provenance.
- **Publication-metadata note:** the publication note is explicitly marked with `data-document-layer="publication-metadata"` and `data-metadata-kind="source-rendering-note"`. It sits outside the paper body and uses the same dark surface treatment as the Catalogue record.
- **Abstract naming:** `Abstract` is the standard heading. Six flat Executive Summary sections are promoted under this heading in HTML, without rewriting the source Markdown. Gemini Deep Research has a separate supplied Abstract followed by its original structured Executive Summary, which remains intact with its diagram.
- **Model authorship and attribution:** source summaries reused as Abstracts retain their original model authorship. The separately supplied Mistral and Gemini Deep Research abstracts are attributed to those models; their exact historical prompts, generation dates, and deployment versions were not all included with the supplied text and are not inferred. The Abstract for the original Gemini Pro Latest report was supplied by Gemini 4 Hydrogen Extra-High in Google AI Studio; the original report remains attributed to Gemini Pro Latest.
- **PDF integrity and editions:** the eleven original PDFs remain unchanged in the repository and are not published as separate website downloads. The website exposes one `*-abstract-edition.pdf` per report. Nine are derivative editions with a separately typeset Abstract front page followed by the unchanged original pages; the two reports whose original PDFs already contain an Abstract are byte-identical copies under the same public naming pattern. No original PDF is overwritten or silently regenerated.

- **Scholarly citation metadata:** all eleven HTML report pages expose the four Google Scholar citation meta tags: `citation_title`, `citation_author`, `citation_publication_date`, and an absolute `citation_pdf_url`. The latter always points to the single public `*-abstract-edition.pdf` for each report. Publication dates are centrally recorded in `metadata/analyses.json` from the dates printed in the source report title pages; Grok is dated only to November 2026 because its source gives no day. These tags support discovery but do not guarantee Google Scholar indexing or record merging.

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
- **Lumo — completed:** a Lumo-authored Abstract was supplied by the project author on 17 December 2026 and is reproduced verbatim. The available record does not establish the exact generation date, original prompt, or model/deployment version. Lumo's complete structured Executive Summary remains unchanged after the Abstract.
- **Claude — completed by editorial derivation:** the project author derived the Abstract on 17 December 2026 from the original report's opening Question and Answer paragraphs, reproducing their wording verbatim and omitting only the paragraph labels. It is not a new Claude response; the complete original Executive Summary remains unchanged.
- For these three supplied texts, the exact historical prompt is not asserted. Prompt `ABSTRACT-FU-01` is the standardized method for future follow-up requests.

The experiment evaluates whether visible abstracts, stable scholarly citation metadata, and explicit separation of paper content from catalogue metadata improve machine parsing, semantic layer recognition, and reconstruction across discovery systems. These are research objectives, not claims of guaranteed indexing or record merging.
