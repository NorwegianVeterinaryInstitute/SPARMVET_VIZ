-- Layout of the demo PDF: a long word (a shell command) may break after any character; text unchanged.
local LIMIT = 20
local escapes = {
  ["\\"] = "\\textbackslash{}", ["{"] = "\\{", ["}"] = "\\}", ["$"] = "\\$", ["&"] = "\\&",
  ["#"] = "\\#", ["^"] = "\\^{}", ["_"] = "\\_", ["%"] = "\\%", ["~"] = "\\~{}",
}
local function breakable(text)
  local out = {}
  for _, cp in utf8.codes(text) do
    local c = utf8.char(cp)
    out[#out + 1] = (escapes[c] or c) .. "\\allowbreak{}"
  end
  return table.concat(out)
end
local function longest_word(text)
  local longest = 0
  for word in text:gmatch("%S+") do
    local n = utf8.len(word) or #word
    if n > longest then longest = n end
  end
  return longest
end
function Code(el)
  if FORMAT:match("latex") and longest_word(el.text) >= LIMIT then
    return pandoc.RawInline("latex", "\\texttt{" .. breakable(el.text) .. "}")
  end
end
function Str(el)
  if FORMAT:match("latex") and longest_word(el.text) >= LIMIT then
    return pandoc.RawInline("latex", breakable(el.text))
  end
end

-- The picture is a meme: keep it at a modest size.
function Image(el)
  el.attributes["width"] = "7cm"
  return el
end
