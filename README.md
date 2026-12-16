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

- The Markdown files in `reports/markdown/` are the authoritative text sources for the published HTML and supplementary PDF editions. Original model-authored report bodies are preserved; any later Abstract is a clearly marked, provenance-recorded addition.
- Individual HTML report pages are generated from those Markdown files using Pandoc. The conversion is a presentation transformation; it does not rewrite, shorten, or editorially normalize report prose.
- Original PDFs in `reports/pdf/` are copied to the published site unchanged. Where a post-generation Abstract has been added, a separately named supplementary PDF edition is generated from Markdown; the original PDF remains available beside it.
- Each catalogue record exposes Markdown, the preserved original PDF, any separately identified supplementary PDF editions, and generated HTML. The Leo AI HTML page is the first scholarly publication pilot and is co-located with its unchanged PDF; the other ten HTML pages remain under `/analyses/` for now. Links do not force file downloads.
- Factual descriptions and report metadata are maintained separately in `metadata/analyses.json`.
- Shared Schema.org JSON-LD identity and Dataset metadata are maintained in `metadata/structured-data.json` and rendered consistently into the landing page and all report pages.
- The build emits a DCAT 3 dataset catalogue as `dataset.jsonld` and `dataset.ttl`, with explicit distributions, media types, canonical DIO/ODI SKOS subject URIs, and SHA-256 checksums for the original Markdown/PDF sources.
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

The generated `site/` directory contains the deployable static website, individual HTML pages, unchanged Markdown/PDF sources, machine-readable Dataset catalogues, and source-integrity metadata. It is a build output and is not maintained by hand.

## Build locally

Requirements: Python 3 and [Pandoc](https://pandoc.org/).

From the repository root:

```bash
python3 scripts/build.py
```

The build verifies every Markdown/PDF pair and exact filename matching, checks that the catalogue and source inventory agree, copies source files without modifying them, calculates SHA-256 hashes for the published source-integrity manifest, and generates the static pages, sitemap, robots.txt, and `llms.txt`.

## GitHub Pages

The workflow in `.github/workflows/pages.yml` builds and deploys the site after relevant changes are pushed to `main`. In repository settings, configure **Settings → Pages → Build and deployment → Source → GitHub Actions**.

Expected project URL: <https://dan-beranek.github.io/dio-to-dio/>.

## Visual identity

The logo assets in `assets/brand/` are exact copies of the canonical DIO/ODI SVG files from the author's [DIO/ODI concept repository](https://github.com/dan-beranek/dio-odi-autorsky-koncept). They are not redrawn or approximated.

## Scholarly HTML and DIO optimization experiment

The publication layer is part of an ongoing DIO optimization experiment. The current iteration makes the paper's opening material, catalogue metadata, and publication-stage additions separately identifiable.

- **Paper-content layer:** an Abstract (or a structurally distinct Executive Summary) appears immediately after the bibliographic header. A flat source `Executive Summary` without subordinate headings, figures, tables or code blocks is rendered under the heading `Abstract` in HTML, regardless of word count. Existing lists are preserved. This is presentation-only relabelling; original Markdown and PDF headings/content remain unchanged. The report body follows the opening material. A post-generation Abstract may be added to the Markdown source, but it remains separate from the original report body and its provenance is recorded.
- **Catalogue-metadata layer:** the Catalogue record follows the paper opening and is explicitly marked with `data-document-layer="catalogue-metadata"`. It describes the report and its production context; it is not a section of the paper. Where an Abstract was generated in a follow-up, the record identifies its authoring model, prompt, date, and provenance.
- **Publication-metadata note:** the publication note is explicitly marked with `data-document-layer="publication-metadata"` and `data-metadata-kind="source-rendering-note"`. It sits outside the paper body and uses the same dark surface treatment as the Catalogue record.
- **Abstract extraction:** the new follow-up Abstracts are single paragraphs. HTML extraction is configured to isolate that paragraph so adjacent material such as a research question or scope statement stays in the report body.
- **Model authorship:** an Abstract follow-up ordinarily uses the model that produced the original report. Where that model is replaced by a substitute, the authoring model is named explicitly and is not conflated with the original producing system. Gemini Pro Latest is the documented exception: its follow-up Abstract was generated by Gemini 4 Hydrogen at the xhigh thinking level in Google AI Studio.
- **PDF integrity and editions:** original PDF files are preserved unchanged. The project creates separate supplementary PDF editions with visible publication notes, distinct filenames, separate DCAT distributions, and SHA-256 checksums. The edition generator works from a temporary Markdown copy and never overwrites the original PDF. Its source is `scripts/build_abstract_pdf_editions.py`.

### Abstract audit and naming

The initial source audit identified three reports without a standalone opening `Abstract` heading: Gemini Deep Research, Gemini Pro Latest, and Mistral. Only Gemini Pro Latest and Mistral lacked any opening summary. Gemini Deep Research already had a structured `Executive Summary` with a diagram; it now also has a separately generated single-paragraph `Abstract` before that retained Executive Summary. All six other Executive Summaries lack subordinate headings, figures, tables or code blocks and are relabelled as `Abstract` in HTML, including Lumo's numbered findings (whose list structure is preserved). No new text was generated for these six reports.

### Standard follow-up prompt

Prompt ID `ABSTRACT-FU-01`. The same instruction is used for each eligible report:

> Using the full paper you produced in this conversation, write a single-paragraph scholarly abstract of approximately 150–200 words.
>
> Faithfully summarize the paper’s research aim, scope, approach, principal findings, and conclusions. Include material limitations where relevant. Base every statement solely on the paper, preserve its terminology and degree of certainty, and do not introduce unsupported information, claims, interpretations, or recommendations.
>
> Return only the abstract text, without a heading, keywords, citations, or commentary.

### Abstract provenance register

- **Mistral — completed:** supplied by Mistral in a follow-up to the original report conversation on 16 December 2026. Prompt: `ABSTRACT-FU-01`. Length: 197 words. Reproduced verbatim. Exact model/deployment version was not supplied. Original report body and original PDF remain unchanged; a separate PDF edition with Abstract is published.
- **Gemini Deep Research — completed:** a single-paragraph Abstract was supplied as Gemini Deep Research model output and recorded on 16 December 2026 using prompt `ABSTRACT-FU-01`. Length: 175 words. Reproduced verbatim. The original structured Executive Summary and its diagram remain immediately after the new Abstract. Exact model build and execution platform were not separately recorded. The original PDF is preserved alongside a separate PDF edition with Abstract.
- **Gemini Pro Latest report — completed using a substitute model:** the original report was produced by Gemini Pro Latest. Its follow-up Abstract was supplied by **Gemini 4 Hydrogen** (model ID `gemini-4-hydrogen`) in **Google AI Studio**, with the **xhigh** thinking level, on 16 December 2026. Prompt: `ABSTRACT-FU-01`. Length: 197 words. Reproduced verbatim. Gemini 4 Hydrogen did not produce the original report; the substitution is explicitly identified in the Catalogue record and publication note. The original PDF is preserved alongside a separate PDF edition with Abstract.
  - Official references: [Gemini 4 Hydrogen in Google AI Studio](https://aistudio.google.com/models/hydrogen); [Google Cloud Gemini 4 Hydrogen developer guide](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-4-hydrogen). These identify the model and document `xhigh` as a supported thinking level.

The experiment evaluates whether visible abstracts, stable scholarly citation metadata, explicit separation of paper content from catalogue metadata, and transparently versioned PDF editions improve machine parsing, semantic layer recognition, and reconstruction across discovery systems. These are research objectives, not claims of guaranteed indexing or record merging.
