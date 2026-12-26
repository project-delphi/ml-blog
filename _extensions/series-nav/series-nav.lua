--[[
series-nav: "Part N of M" at the top of a series post, previous/next at the bottom.

Usage, in a post whose front matter sets `series-dir` (relative to the post):

    series-dir: ../../series/contrasting-clusters

    {{< series-nav top >}}
    ...
    {{< series-nav bottom >}}

The series folder holds `parts.yml` (a list of {part, slug, title, status}) and
`index.qmd`, the landing page, whose `title` names the series. A part that is cut into
pages lists each page as its own entry, numbered 1.1, 1.2 and so on. Such a page reads
"Part 1 of M in <series>, page 2 of 5", and M counts whole parts, not entries. A part links to a
sibling as `../<slug>/`, a directory link, which stays live from a draft page
(AGENTS.md, "Drafts"). A part with `status: planned` is named but not linked.

Shortcodes resolve after execution, so editing parts.yml updates every post on
the next render without re-executing any of them.
--]]

local function read_file(path)
  local f = io.open(path, "r")
  if not f then
    return nil
  end
  local text = f:read("a")
  f:close()
  return text
end

local function load_series(series_dir)
  local yml = read_file(pandoc.path.join({ series_dir, "parts.yml" }))
  if not yml then
    error("series-nav: cannot read parts.yml in " .. series_dir)
  end
  -- parts.yml is a bare list; nest it under a key so Pandoc reads it as metadata.
  local wrapped = "---\nparts:\n  " .. yml:gsub("\n", "\n  ") .. "\n---\n"
  local parts = pandoc.read(wrapped, "markdown").meta.parts
  local index = read_file(pandoc.path.join({ series_dir, "index.qmd" }))
  local title = index and pandoc.read(index, "markdown").meta.title
  return parts, title and pandoc.utils.stringify(title) or "this series"
end

local function current_slug()
  local input = quarto.doc.input_file or PANDOC_STATE.input_files[1]
  return pandoc.path.filename(pandoc.path.directory(input))
end

local function part_inlines(part, label)
  local text = label .. "Part " .. pandoc.utils.stringify(part.part) .. ": " .. pandoc.utils.stringify(part.title)
  if pandoc.utils.stringify(part.status or "") == "planned" then
    return { pandoc.Str(text) }
  end
  return { pandoc.Link(text, "../" .. pandoc.utils.stringify(part.slug) .. "/") }
end

-- An entry's whole part, and its page when the part is cut into pages: "1.2" is
-- part "1", page 2, and "3" is part "3" with no page. An entry with no `part:` takes
-- its place in the list.
local function whole_and_page(p, i)
  local label = pandoc.utils.stringify(p.part or i)
  local whole, page = label:match("^(%d+)%.(%d+)$")
  if whole then
    return whole, tonumber(page)
  end
  return label, nil
end

-- The series named by this document's `series-dir`: its parts, title, folder
-- path on disk, and the folder as a link from this document.
local function series_for(meta)
  local rel = meta["series-dir"]
  if not rel then
    error("series-nav: set series-dir in the front matter")
  end
  rel = pandoc.utils.stringify(rel)
  local input = quarto.doc.input_file or PANDOC_STATE.input_files[1]
  local series_dir = pandoc.path.normalize(pandoc.path.join({ pandoc.path.directory(input), rel }))
  local parts, series_title = load_series(series_dir)
  return parts, series_title, series_dir, rel:gsub("/*$", "") .. "/"
end

-- The entry whose own `part:` field is n, not the nth in the list, so an
-- interlude or a reordered parts.yml cannot send a link to the wrong post.
local function find_part(parts, n)
  for _, p in ipairs(parts) do
    if tonumber(pandoc.utils.stringify(p.part or "")) == n then
      return p
    end
  end
  return nil
end

return {
  -- {{< series-link 2 >}} -> "Part 2", linked unless that part is planned.
  -- {{< series-link 2 text="the double-dipping post" >}} sets the link text.
  ["series-link"] = function(args, kwargs, meta)
    local n = tonumber(pandoc.utils.stringify(args[1] or ""))
    local parts = series_for(meta)
    local part = n and find_part(parts, n)
    if not part then
      error("series-link: no part " .. tostring(args[1]))
    end
    local text = pandoc.utils.stringify(kwargs["text"] or "")
    if text == "" then
      text = "Part " .. n
    end
    if pandoc.utils.stringify(part.status or "") == "planned" then
      return pandoc.Str(text)
    end
    return pandoc.Link(text, "../" .. pandoc.utils.stringify(part.slug) .. "/")
  end,

  ["series-nav"] = function(args, kwargs, meta)
    local where = args[1] and pandoc.utils.stringify(args[1]) or "top"
    local parts, series_title, series_dir, home = series_for(meta)

    local slug, here = current_slug(), nil
    for i, p in ipairs(parts) do
      if pandoc.utils.stringify(p.slug) == slug then
        here = i
      end
    end
    if not here then
      error("series-nav: " .. slug .. " is not listed in " .. series_dir .. "/parts.yml")
    end

    if where == "top" then
      local whole, page = whole_and_page(parts[here], here)
      local seen, wholes, pages = {}, 0, 0
      for i, p in ipairs(parts) do
        local w = whole_and_page(p, i)
        if not seen[w] then
          seen[w] = true
          wholes = wholes + 1
        end
        if w == whole then
          pages = pages + 1
        end
      end
      local line = {
        pandoc.Str("Part " .. whole .. " of " .. wholes .. " in "),
        pandoc.Link(series_title, home),
      }
      if page then
        table.insert(line, pandoc.Str(", page " .. page .. " of " .. pages))
      end
      return pandoc.Div(pandoc.Para({ pandoc.Emph(line) }), { class = "series-nav series-nav-top" })
    end

    local lines = {}
    if here > 1 then
      table.insert(lines, part_inlines(parts[here - 1], "Previous: "))
    end
    if here < #parts then
      table.insert(lines, part_inlines(parts[here + 1], "Next: "))
    end
    table.insert(lines, { pandoc.Str("All parts: "), pandoc.Link(series_title, home) })
    local inlines = {}
    for i, line in ipairs(lines) do
      if i > 1 then
        table.insert(inlines, pandoc.LineBreak())
      end
      for _, x in ipairs(line) do
        table.insert(inlines, x)
      end
    end
    return pandoc.Div(pandoc.Para(inlines), { class = "series-nav series-nav-bottom" })
  end,
}
