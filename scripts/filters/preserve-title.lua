local function trim(s)
  return (s:gsub("^%s+", ""):gsub("%s+$", ""))
end
local function html_escape(s)
  return s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"):gsub('"', "&quot;")
end

function RawBlock(el)
  if el.format ~= "tex" then return nil end
  local s = el.text
  if s:match("\\begin{center}") and s:match("\\end{center}") then
    -- Bibliographic title, author, affiliation, email and publication date are
    -- rendered once by the shared HTML paper header from metadata/analyses.json.
    -- Suppress the legacy source-level title block to prevent a duplicate title
    -- and duplicate author/date signals in the full-text HTML representation.
    return {}
  end
  -- A page break is a print-layout instruction, not report prose.
  if trim(s) == "\\newpage" then return {} end
  -- Never discard an unrecognized TeX block; expose its source verbatim.
  return pandoc.CodeBlock(s, pandoc.Attr("", {"raw-tex-source"}))
end

function RawInline(el)
  -- A literal HTML tag used as an example must remain visible as text.
  if el.format == "html" and el.text:match("^<link%s") then
    return pandoc.Str(el.text)
  end
  return nil
end
