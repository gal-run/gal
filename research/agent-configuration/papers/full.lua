-- What pandoc needs to know for full.py: tables get columns that fit what they hold, long code can break, figures are drawn, and signs that the text font lacks are set as formulas.
local SIGNS = { ["→"] = "\\to", ["←"] = "\\gets", ["↔"] = "\\leftrightarrow", ["≤"] = "\\le", ["≥"] = "\\ge", ["≠"] = "\\ne", ["∈"] = "\\in", ["∉"] = "\\notin", ["∀"] = "\\forall", ["∃"] = "\\exists", ["∅"] = "\\emptyset", ["∪"] = "\\cup", ["∩"] = "\\cap", ["⋃"] = "\\bigcup",
  ["⊆"] = "\\subseteq", ["⊂"] = "\\subset", ["⊄"] = "\\not\\subset", ["∘"] = "\\circ", ["∧"] = "\\wedge", ["∨"] = "\\vee", ["¬"] = "\\neg", ["κ"] = "\\kappa", ["Σ"] = "\\Sigma", ["∑"] = "\\sum", ["⟨"] = "\\langle", ["⟩"] = "\\rangle", ["ℕ"] = "\\mathbb{N}", ["₀"] = "_0", ["₁"] = "_1", ["₂"] = "_2", ["ⱼ"] = "_j", ["ᵢ"] = "_i" }

local LONG = 24  -- a word of more letters, such as an address, may break at its signs

local function str(el)
  if utf8.len(el.text) > LONG and el.text:find("[/.-]") then
    local parts = pandoc.List()
    for part in el.text:gmatch("[^/.-]*[/.-]*") do if part ~= "" then parts:insert(pandoc.Str(part)); parts:insert(pandoc.RawInline("latex", "\\allowbreak{}")) end end
    return parts
  end
  local out, plain = pandoc.List(), ""
  for _, c in utf8.codes(el.text) do
    local s = utf8.char(c)
    if SIGNS[s] then if plain ~= "" then out:insert(pandoc.Str(plain)); plain = "" end; out:insert(pandoc.RawInline("latex", "$" .. SIGNS[s] .. "$")) else plain = plain .. s end
  end
  if #out == 0 then return nil end
  if plain ~= "" then out:insert(pandoc.Str(plain)) end
  return out
end

local function code(el)
  local t = el.text:gsub("[\\{}$&#^_%%~]", function(c) return ({ ["\\"] = "\\textbackslash{}", ["^"] = "\\textasciicircum{}", ["~"] = "\\textasciitilde{}" })[c] or "\\" .. c end)
  t = t:gsub("([/_.,=:(-])", "%1\\allowbreak{}"):gsub("\\\\allowbreak{}", "\\")
  return pandoc.RawInline("latex", "\\texttt{" .. t:gsub("  ", "\\ \\ ") .. "}")
end

local function width(cell) return utf8.len(pandoc.utils.stringify(cell.contents)) or 0 end
local function word(cell)
  local most = 0
  for w in pandoc.utils.stringify(cell.contents):gmatch("%S+") do
    if utf8.len(w) > LONG then for part in w:gmatch("[^/_.-]+") do most = math.max(most, utf8.len(part)) end else most = math.max(most, utf8.len(w)) end
  end
  return most
end

local function columns(t)
  local n = #t.colspecs; local full, least, sum, all = {}, {}, {}, 0; local rows = pandoc.List(); rows:extend(t.head.rows); for _, b in ipairs(t.bodies) do rows:extend(b.body) end
  for i = 1, n do full[i], least[i], sum[i] = 3, 3, 0; for _, r in ipairs(rows) do local w = width(r.cells[i]); full[i] = math.max(full[i], w + 1); least[i] = math.max(least[i], word(r.cells[i]) + 2); sum[i] = sum[i] + w end; all = all + full[i] end
  local LINE = tonumber(os.getenv("LINE") or 104) - 2.6 * n
  if all <= LINE then for i = 1, n do t.colspecs[i][2] = nil end; return t end
  -- a column gets room by the root of what it holds, which keeps the table short, but never less than its longest word or more than its longest cell
  local low, high, w = 0, 1e4, {}
  for _ = 1, 60 do local k, total = (low + high) / 2, 0; for i = 1, n do w[i] = math.max(least[i], math.min(full[i], k * math.sqrt(sum[i]))); total = total + w[i] end; if total > LINE then high = k else low = k end end
  local total = 0; for i = 1, n do total = total + w[i] end; for i = 1, n do t.colspecs[i][2] = w[i] / total end
  return t
end

local function whole(t)  -- a short table stays on one page
  local rows = 0; for _, b in ipairs(t.bodies) do for _, r in ipairs(b.body) do local lines = 1; for i, c in ipairs(r.cells) do local w = t.colspecs[i][2]; if w then lines = math.max(lines, math.ceil(width(c) / (w * 100))) end end; rows = rows + lines end end
  if rows < 22 then return { pandoc.RawBlock("latex", "\\Needspace{" .. rows + 4 .. "\\baselineskip}"), t } end
end

local function figure(f)
  local name = nil; f = f:walk({ Image = function(i) name = i.src:match("figures/([%w-]+)%.svg") end })
  local words = pandoc.write(pandoc.Pandoc({ pandoc.Plain(pandoc.utils.blocks_to_inlines(f.caption.long)) }), "latex")
  return pandoc.RawBlock("latex", "\\begin{figure}[t]\\centering\n\\adjustbox{max width=\\textwidth}{\\input{" .. name .. ".tex}}\n\\caption{" .. words .. "}\n\\end{figure}")
end

local function together(b)  -- a short example stays on one page
  local _, lines = b.text:gsub("\n", ""); if lines < 30 then return { pandoc.RawBlock("latex", "\\needspace{" .. lines + 3 .. "\\baselineskip}"), b } end
end

return { { Table = columns }, { Str = str, Code = code, CodeBlock = together }, { Figure = figure, Table = whole } }  -- in this order: a table is measured while its code is still text
