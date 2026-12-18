# Abstract Publication Layer: Development Case Study

**Project:** DIO to DIO  
**Repository:** [dan-beranek/dio-to-dio](https://github.com/dan-beranek/dio-to-dio)  
**Initiating event:** Two Google Scholar Alerts pointing to the original Leo AI PDF, received 16 December 2026 at 13:21 (Europe/Prague)  
**Implementation period:** 16–17 December 2026  
**Status:** Implemented, validated and deployed  
**Last recorded change:** 17 December 2026 — PDF edition date corrected to 2026-12-17

This case study records how the DIO to DIO research portfolio acquired a consistent scholarly opening layer: Abstracts, provenance statements, bibliographic metadata, canonical HTML report pages and separately generated PDF editions. It documents both the editorial decisions and the implementation history so that later maintenance or research can distinguish original report content from subsequent publication-stage additions.

## 0. Initiating event: Google Scholar Alerts

The publication-layer work was initiated after the project author received two Google Scholar Alerts:

1. **“1 new citation to your articles”**
2. **“New articles in my profile”**

Both notifications pointed to the same original PDF of the Leo AI report, not to its HTML page:

**When the Framework Studies Itself: Distributed Implementation, Reconstruction and Resilience in the DIO/ODI Ecosystem**

- **Alert target — original Leo AI PDF:** [PDF](https://dan-beranek.github.io/dio-to-dio/sources/pdf/LeoAI-Implementation-Reconstruction-Resilience-DIO-ODI.pdf)
- **Related representation — canonical scholarly HTML page (not an alert target):** [HTML](https://dan-beranek.github.io/dio-to-dio/sources/pdf/LeoAI-Implementation-Reconstruction-Resilience-DIO-ODI.html)

The two alerts are recorded as distinct signals, not as two citations: the first explicitly reported one new citation to the author's articles, while the second reported a new article in the author's Google Scholar profile. Both notifications pointed to the original PDF identified above. The HTML URL is included only to identify the related web representation; neither alert pointed to that page.

The broader significance was that this PDF belonged to a **secondary, internally oriented research analysis** within the wider DIO work, yet it had entered an external scholarly knowledge and citation system. Its inclusion was treated as an empirical signal and an opportunity to examine the publication representation of the research portfolio as a whole. The response was therefore not limited to improving the one PDF that had surfaced.

Instead, the project became a **corpus-level optimization experiment**: to adapt the way the complete DIO to DIO research set is represented so that its constituent research objects expose the bibliographic identity, document structure, provenance, machine-readable metadata and stable relationships relevant to their identification, inclusion, description, linking and mapping by external knowledge infrastructures. The intention was not to reverse-engineer or optimize exclusively for Google Scholar. Google Scholar was the observed instance that initiated the experiment; the underlying principle is applicable more broadly to scholarly indexes, repositories, knowledge bases and other systems that select and map research objects. This is an effort to improve compatibility and legibility, not a claim that every system's criteria are fully known or that inclusion, ranking or citation can be guaranteed.

Both notifications were received on **16 December 2026 at 13:21 (Europe/Prague)**. The supplied time applies to both messages. The implementation sequence itself is timestamped separately in the development chronology below.

## 1. Executive overview

The portfolio contains eleven model-authored research reports. Their original publication snapshots belong to October and November 2026. At the start of the publication-layer work, only the ChatGPT and Leo AI original PDFs already contained an Abstract. The remaining reports needed a consistent opening summary for HTML presentation and scholarly discovery, but the original reports and their existing PDF URLs had to remain identifiable and intact.

The initiating event was the appearance of a PDF from a secondary research analysis in an external scholarly knowledge system. The project treated that event as a reason to test whether the **entire research corpus**, rather than only the individual PDF, could be made more legible and compatible with the inclusion and mapping practices of knowledge infrastructures. Google Scholar was the trigger for the experiment, not its conceptual limit.

The solution was deliberately layered rather than destructive:

1. Six opening Executive Summary sections without a subordinate Markdown heading hierarchy were initially presented under the heading **Abstract** in generated HTML. This was a renderer-side presentation decision; it did not create new model output or rewrite those sections.
2. Five reports later received distinct Abstract additions with different provenance: Mistral, Gemini Deep Research, the Gemini Pro Latest report (whose Abstract was supplied by Gemini 4 Hydrogen Extra-High), Lumo and Claude. These additions did not replace the original report bodies or the original Executive Summaries where those were present.
3. Nine reports received a separately generated `*-abstract-edition.pdf`: a newly typeset Abstract front page and publication/provenance note followed by every page of the original PDF. The original PDFs remain unchanged at their established URLs.
4. ChatGPT and Leo AI retained their original PDFs as their sole preferred PDF because those files already contained an Abstract.
5. All eleven HTML report pages gained consistent scholarly citation metadata and canonical PDF-adjacent URLs.

The result is a portfolio with eleven original PDFs, nine derivative Abstract editions, and eleven canonical scholarly HTML pages. The original report, a later Abstract addition and a generated PDF edition are treated as related but distinct publication objects.

## 2. Why several dates appear

The project uses three different date concepts. They must not be conflated.

| Date field | What it means | Where it is used |
|---|---|---|
| **Original report publication date** | The date printed on the original report's bibliographic/title page. | `citation_publication_date`, the bibliographic header and report identity. |
| **Abstract supplied / editorially derived date** | The date on which the project author supplied or completed the later Abstract text, where that date is known. It does not necessarily establish the exact time at which a model generated the text. | Provenance statements in the Catalogue record and publication note. |
| **Abstract PDF edition date** | The date of the derivative publication edition, not the date of the underlying research report. | Abstract-edition front-page footer and `pdf-editions.json` as `edition_date`. |

The original report publication dates remain unchanged. The metadata records 30 October 2026 for most reports, November 2026 (month only) for Grok because its source does not specify a day, and 7 November 2026 for Claude. These values describe the original reports; they are not dates of Abstract generation or PDF-edition creation.

The Abstract PDF edition date is **17 December 2026**. The first generated set used 16 December, but the set was subsequently extended with the Lumo and Claude Abstract additions supplied or completed on 17 December. PR [#41](https://github.com/dan-beranek/dio-to-dio/pull/41) made the project metadata the single source of the edition date and validates that all nine generated PDF front pages display the same date as the manifest.

Where an exact model-generation date, original follow-up prompt or deployment version was not preserved, the documentation says so. A date on which the author supplied a response is not silently converted into a claimed model-generation timestamp.

## 3. Report-level Abstract and provenance register

The register distinguishes the initial HTML normalization from later text additions. The two mechanisms can apply to the same report: Lumo and Claude first had their existing Executive Summary presented as an Abstract in the HTML publication layer, then later received separate Abstracts while their original Executive Summaries were retained.

| Report | Abstract treatment | Provenance and preservation |
|---|---|---|
| **Brave AI** | Existing opening Executive Summary presented as **Abstract** in HTML. | No new Abstract generation. Source prose is retained; original PDF is unchanged. |
| **ChatGPT** | Original Abstract retained. | Its original PDF already contains an Abstract; no derivative edition is needed. |
| **DeepSeek** | Existing opening Executive Summary presented as **Abstract** in HTML. | No new Abstract generation. Source prose is retained; original PDF is unchanged. |
| **Gemini Deep Research** | Separate 177-word Abstract added before the original structured Executive Summary. | Supplied by the project author on 16 December 2026 and attributed to Gemini Deep Research. The complete original Executive Summary and diagram remain. The exact model-generation date, original prompt and deployment version were not included with the supplied response. |
| **Gemini Pro Latest** | Separate 197-word Abstract added to the report originally produced by Gemini Pro Latest. | Supplied on 16 December 2026 and attributed to Gemini 4 Hydrogen Extra-High, Extra-High mode, Google AI Studio. The original report remains attributed to Gemini Pro Latest; the replacement model is identified only as the Abstract author. The exact generation date and original follow-up prompt were not included. |
| **Leo AI** | Original Abstract retained. | Its original PDF already contains an Abstract; no derivative edition is needed. The scholarly HTML pilot is tracked in the repository. |
| **Lumo** | A separate Lumo-authored Abstract added before the original Executive Summary. | The text was supplied by the project author on 17 December 2026 and is reproduced verbatim. The original Executive Summary remains unchanged. The available record does not establish the exact model-generation date, original prompt or model/deployment version. |
| **Mistral** | Separate 197-word Abstract added to the Markdown source. | Supplied by the project author on 16 December 2026 and attributed to Mistral; reproduced verbatim. The exact model-generation date, original follow-up prompt and model/deployment version were not included. The original report body and PDF remain unchanged. |
| **Qwen** | Existing opening Executive Summary presented as **Abstract** in HTML. | No new Abstract generation. Source prose is retained; original PDF is unchanged. |
| **Grok** | Existing opening Executive Summary presented as **Abstract** in HTML. | No new Abstract generation. Source prose is retained; original PDF is unchanged. Its bibliographic date remains month-only (November 2026), matching the source. |
| **Claude Sonnet 5.5 (Extra Effort)** | A separate Abstract derived from the original opening **Question** and **Answer** paragraphs. | Editorially derived by the project author on 17 December 2026. The wording is reproduced verbatim with only the bold paragraph labels omitted. It is not a new Claude response. The complete original Executive Summary remains immediately after the Abstract. |

### 3.1 Six HTML-only Executive Summary normalizations

In the initial normalization implemented in PR #33, the renderer presented six opening Executive Summary sections as **Abstract** in HTML: Brave AI, DeepSeek, Lumo, Qwen, Grok and Claude. This was not a request for six new model generations. It did not rewrite or shorten their source text. The renderer used the existence or absence of subordinate Markdown section headings to distinguish a concise opening summary from a separately structured Executive Summary.

Later additions changed the final treatment for two members of that group:

- **Lumo** gained a separate Lumo-authored Abstract, while its original Executive Summary was retained.
- **Claude** gained an editorially derived Abstract from the original Question and Answer paragraphs, while its complete original Executive Summary was retained.

Gemini Deep Research was handled differently from the beginning: its original Executive Summary has an internal section structure and a diagram, so it remains separately labelled after its supplied Abstract. The presentation rule preserves both blocks rather than collapsing them into one.

### 3.2 Provenance rules

- A source summary reused as an Abstract retains the authorship of the model that produced the original report. A heading normalization is not a new model generation.
- A later model-authored Abstract is attributed separately from the model that produced the underlying report where those differ. This is especially important for the Gemini Pro Latest report and Gemini 4 Hydrogen Extra-High.
- An author-derived Abstract is labelled as editorially derived; it is not represented as a model response. This applies to Claude.
- Supplied text is reproduced verbatim where the record says so. Editorial handling is limited to the documented operation; it does not license unrecorded rewriting.
- The standardized prompt `ABSTRACT-FU-01` is the protocol for future same-model follow-up requests. It must not be retroactively attributed to an earlier Abstract unless that exact prompt is available in the provenance record.
- Unknown generation dates, prompts and model/deployment versions remain unknown. They are not inferred from the day a text was supplied to the project author.

## 4. Original PDFs and derivative Abstract editions

The eleven original PDFs are source assets. They must not be overwritten, regenerated from Markdown, renamed or moved by the website build. Their public URLs remain stable, and the website copies them byte-for-byte.

Nine reports have a separately named `*-abstract-edition.pdf`. Each edition contains:

1. a newly typeset front page with the Abstract and a short provenance/publication note; and
2. the complete original PDF, with the original report pages retained in their original order.

This is a derivative edition, not a replacement original and not a newly generated version of the underlying report. The generated edition is recorded separately from the original in `pdf-editions.json`, with page counts and SHA-256 checksums. Original source checksums remain represented in the source-integrity metadata.

ChatGPT and Leo AI do not receive redundant Abstract editions: their original PDFs already contain an Abstract. Their original PDFs remain the preferred PDF for those two reports.

On each report page, the visible PDF action points to one preferred file only: the Abstract edition when one exists, otherwise the original PDF. The original PDF URL remains live and is retained in machine-readable source/distribution metadata for provenance and existing references. The user-facing download row does not present the original and the edition as competing choices.

## 5. HTML, catalogue and publication layers

The report pages distinguish three different semantic layers:

- **Paper content:** the Abstract, any separately retained Executive Summary, and the original report body.
- **Catalogue metadata:** the Catalogue record, which describes the report and its production context, including the model, observation snapshot, prompt arrangement, graph approach and applicable Abstract provenance. It is not a section authored as part of the underlying report.
- **Publication metadata:** a separate source-rendering/publication note explaining the relationship between the source report and its HTML or PDF-edition representation. It is outside the paper body.

The ordering is deliberate: opening paper content comes first, then the Catalogue record, then the separate publication note and the report body. The implementation uses explicit `data-document-layer` and `data-metadata-kind` markers, with CI validators enforcing layer order and semantic labels.

The six HTML heading normalizations are presentation transformations. The separately supplied or derived Abstracts are explicit additions to the Markdown source, each with a provenance statement. Neither operation authorizes rewriting the remainder of an original report.

## 6. Scholarly metadata, URLs and publication identity

All eleven canonical HTML report pages expose the four core Google Scholar citation tags:

- `citation_title` — the original bibliographic title of that report;
- `citation_author` — Daniel Beránek;
- `citation_publication_date` — the original report publication date from its source title page;
- `citation_pdf_url` — the preferred PDF target, using the Abstract edition where one exists and the original PDF otherwise.

The citation date is deliberately not changed to 16 or 17 December merely because a later Abstract was supplied or a derivative PDF edition was assembled. The report's research date and identity remain distinct from the date of a publication-stage enhancement.

All eleven canonical HTML pages are located at `/sources/pdf/<original-PDF-stem>.html`, next to the corresponding original PDF URL. The former `/analyses/<report>.html` addresses remain available as `noindex,follow` redirects to the canonical pages. Page titles and bibliographic H1s use each report's own paper title. The project landing-page H1 is a separate project-level identity and is not a substitute for any individual report title.

The citation tags support scholarly discovery and machine identification; they do not guarantee Google Scholar indexing or merging of HTML and PDF records.

## 7. Development chronology

The initiating alerts above precede the implementation sequence. The following PRs record the main sequence of publication-layer decisions. Times are GitHub merge timestamps (UTC).

| Date and time (UTC) | Change | Recorded outcome |
|---|---|---|
| **16 Dec, 20:24** | [PR #29](https://github.com/dan-beranek/dio-to-dio/pull/29) — Refine scholarly report layers and document abstract workflow | Catalogue record styling, publication-layer planning and explicit decision not to invent missing Abstract text. |
| **16 Dec, 20:31** | [PR #30](https://github.com/dan-beranek/dio-to-dio/pull/30) — Separate source-rendering note from paper content | Distinguished paper content, Catalogue metadata and publication metadata. |
| **16 Dec, 20:42** | [PR #31](https://github.com/dan-beranek/dio-to-dio/pull/31) — Add Mistral Abstract with transparent provenance | Added the 197-word Mistral Abstract and documented its qualified provenance; original PDF preserved. |
| **16 Dec, 21:28** | [PR #33](https://github.com/dan-beranek/dio-to-dio/pull/33) — Standardize report Abstracts, PDF editions and scholarly citation metadata | Normalized six opening Executive Summaries in HTML, added the Gemini Deep Research and Gemini 4 Hydrogen Extra-High Abstracts, retained Mistral provenance, generated nine derivative PDF editions and added citation tags to all eleven report pages. |
| **16 Dec, 23:57** | [PR #34](https://github.com/dan-beranek/dio-to-dio/pull/34) — Publish all scholarly HTML beside matching PDFs | Moved all eleven canonical HTML pages beside the corresponding original PDFs; retained legacy routes as noindex redirects. |
| **17 Dec, 00:26** | [PR #35](https://github.com/dan-beranek/dio-to-dio/pull/35) — Apply scholarly publication layout to all model reports | Applied one scholarly publication template to all eleven reports, with each paper's own title as its report-page H1 and bibliographic header. |
| **17 Dec, 15:07** | [PR #36](https://github.com/dan-beranek/dio-to-dio/pull/36) — Add an editorially derived Abstract to the Claude report | Added the Question + Answer-derived Claude Abstract while preserving the original Executive Summary. |
| **17 Dec, 17:41** | [PR #40](https://github.com/dan-beranek/dio-to-dio/pull/40) — Show preferred PDF only; preserve original URLs and distributions | Added the Lumo Abstract, retained its Executive Summary, preserved all eleven original PDFs and URLs, and made the preferred PDF the single visible download action per report page. |
| **17 Dec, 19:43** | [PR #41](https://github.com/dan-beranek/dio-to-dio/pull/41) — Correct Abstract PDF edition date | Set the edition date to 17 December 2026 and added CI validation tying all nine PDF front-page dates to the manifest. |

PR #32, an earlier Abstract-PDF implementation attempt, was closed as superseded. Its relevant content and newer publication logic were already present in the merged implementation; no unique source material was discarded.

## 8. Validation and final state

The final date correction was merged as commit `6209677495fde9f7a3c421febdfd8de95267ca57`.

After merge, both workflows completed successfully on that commit:

- [Validation workflow #126](https://github.com/dan-beranek/dio-to-dio/actions/runs/50141544007) — build/validation checks passed, including all nine Abstract editions.
- [GitHub Pages deploy #64](https://github.com/dan-beranek/dio-to-dio/actions/runs/50141544003) — build and deploy passed. The post-deploy checks for the published report pages and metadata also succeeded.

The validation suite checks the original PDF inventory and checksums, generated edition files and checksums, PDF page counts, the edition-date match between front pages and manifest, canonical report pages and legacy redirects, scholarly citation metadata, preferred PDF targets and generated HTML reproducibility.

The resulting publication state is:

- 11 original Markdown reports and 11 original PDFs retained as source assets;
- 11 canonical scholarly HTML report pages;
- 9 derivative Abstract PDF editions;
- 2 reports (ChatGPT and Leo AI) using their original PDFs as the preferred PDF;
- 1 visible preferred-PDF action per report page;
- original PDF URLs still resolvable and represented in machine-readable distribution metadata;
- all 11 HTML report pages carrying the four citation meta tags;
- edition date set consistently to 17 December 2026.

## 9. Methodological lessons for the DIO case study

This work is a practical example of preserving referential continuity while changing the publication representation of an existing research object.

**A report is not identical to one of its file representations.** The original report remains the same research object when an HTML publication page or a derivative PDF edition adds a separately labelled opening Abstract. The derivative representation must remain linked to, but distinguishable from, the original.

**Provenance is part of the content model.** Reused source text, model-authored follow-up text, replacement-model authorship and author-derived editorial text are different production events. Treating them as interchangeable would create false authorship and temporal claims.

**Temporal identity needs typed dates.** An original report date, a later Abstract-supply date and a derivative-edition date answer different questions. Reusing one date field for all three would create misleading metadata and temporal discontinuity.

**Integrity and discoverability are compatible.** Original PDFs and URLs can remain unchanged while a separately named derivative becomes the preferred download and citation target. Stable source links, explicit derivative status, checksums and distribution metadata make the relationship inspectable.

**Semantic layers need machine-readable boundaries.** Paper content, Catalogue metadata and publication metadata are adjacent but not equivalent. Explicit structural markers and validators reduce the risk that a parser treats catalogue descriptions or publication notes as part of the original paper.

**A single inclusion event can motivate corpus-level optimization.** The appearance of one PDF from a secondary research stream in an external scholarly knowledge system can be treated as a signal to examine the representation of the wider corpus. The optimization target is not merely the already-discovered file: it is the consistency and machine-legibility of all relevant research objects, including their bibliographic identity, structure, provenance and relationships. The system that supplied the initial signal is one concrete instance; the principle is not tied to that platform.

These are implementation observations from this project, not evidence that a specific search, repository or scholarly knowledge system will necessarily ingest, include, rank, cite or map the resulting records.

## 10. Maintained reference locations

- [Project README](../README.md) — current publication principles and project structure.
- [Original PDF and scholarly HTML README](../reports/pdf/README.md) — source preservation and build rules.
- [Report catalogue and provenance metadata](../metadata/analyses.json).
- [Static-site builder](../scripts/build.py).
- [Published project](https://dan-beranek.github.io/dio-to-dio/).
