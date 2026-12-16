# Markdown report sources

The Markdown files in this directory are the authoritative text sources for the generated HTML report pages. Preserve each original model-authored report body verbatim.

## Abstract handling

- A source Abstract is retained as Abstract.
- A concise, unstructured Executive Summary may be presented as Abstract without rewriting its prose. The source heading and text remain unchanged in Markdown.
- Where a separate Abstract is present before a structured Executive Summary, both are retained in the HTML paper-content layer. The structured Executive Summary, including its subsections, diagrams, tables, and findings, is preserved in full.
- A clearly marked post-generation Abstract may be added to the corresponding Markdown file when its model authorship is attributable. Keep it separate from the original report body and record the supplied model identity/version as available, the date the text was received, the exact generation prompt only when known, and any transcription/editing status in the public project documentation and catalogue metadata.
- If an Abstract and front matter need a visually separated boundary from other source material (for example Mistral's Research question and Scope statement), an HTML comment marker may be used. The marker is not part of the rendered report.

The original PDFs are maintained separately in `../pdf/` and must remain unchanged. The build may use these Markdown sections to create separately named PDF editions, but it must not regenerate or replace the originals.
