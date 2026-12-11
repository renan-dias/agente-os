-- AGENTE/OS: biblioteca de desenho dos widgets (cairo), estilo Nothing: preto, branco, cinzas e UM vermelho.
require 'cairo'
pcall(require, 'cairo_xlib')
dofile('/usr/share/agenteos/conky/glyphs.lua')

C = { card = {0.067,0.067,0.067,0.92}, line = {0.17,0.17,0.17,1}, off = {0.19,0.19,0.19,1},
      dim = {0.50,0.50,0.50,1}, sec = {0.70,0.70,0.70,1}, white = {0.96,0.96,0.96,1}, red = {0.91,0.19,0.16,1} }

function rgba(cr, c) cairo_set_source_rgba(cr, c[1], c[2], c[3], c[4] or 1) end

function rrect(cr, x, y, w, h, r)
  cairo_new_path(cr)
  cairo_arc(cr, x + w - r, y + r, r, -math.pi/2, 0)
  cairo_arc(cr, x + w - r, y + h - r, r, 0, math.pi/2)
  cairo_arc(cr, x + r, y + h - r, r, math.pi/2, math.pi)
  cairo_arc(cr, x + r, y + r, r, math.pi, 3*math.pi/2)
  cairo_close_path(cr)
end

function card(cr, x, y, w, h, label, right)
  rrect(cr, x, y, w, h, 26); rgba(cr, C.card); cairo_fill_preserve(cr)
  rgba(cr, C.line); cairo_set_line_width(cr, 1); cairo_stroke(cr)
  if label then text(cr, x + 22, y + 30, label, "Geist Mono", 11, C.dim, false, 2) end
  if right then text(cr, x + w - 22, y + 30, right, "Geist Mono", 11, C.dim, false, 2, "r") end
end

function circle(cr, cx, cy, r)
  cairo_new_path(cr)
  cairo_arc(cr, cx, cy, r, 0, 2*math.pi); rgba(cr, C.card); cairo_fill_preserve(cr)
  rgba(cr, C.line); cairo_set_line_width(cr, 1); cairo_stroke(cr)
end

-- texto; track = espaçamento extra entre letras (rótulos caixa-alta)
function text(cr, x, y, s, face, size, col, bold, track, align)
  s = tostring(s or "")
  cairo_select_font_face(cr, face, CAIRO_FONT_SLANT_NORMAL, bold and CAIRO_FONT_WEIGHT_BOLD or CAIRO_FONT_WEIGHT_NORMAL)
  cairo_set_font_size(cr, size); rgba(cr, col)
  local ext = cairo_text_extents_t:create(); track = track or 0
  local total = 0
  for ch in s:gmatch("[%z\1-\127\194-\244][\128-\191]*") do cairo_text_extents(cr, ch, ext); total = total + ext.x_advance + track end
  total = total - track
  if align == "r" then x = x - total elseif align == "c" then x = x - total / 2 end
  if track == 0 then cairo_move_to(cr, x, y); cairo_show_text(cr, s); return total end
  for ch in s:gmatch("[%z\1-\127\194-\244][\128-\191]*") do
    cairo_move_to(cr, x, y); cairo_show_text(cr, ch); cairo_text_extents(cr, ch, ext); x = x + ext.x_advance + track
  end
  return total
end

function dot(cr, x, y, r, col) cairo_new_path(cr); cairo_arc(cr, x, y, r, 0, 2*math.pi); rgba(cr, col); cairo_fill(cr) end

-- anel de pontos (n pontos, fração acesa)
function dot_ring(cr, cx, cy, r, n, frac, dr, accent_low)
  local lit = math.floor(n * frac + 0.5)
  for i = 0, n - 1 do
    local a = -math.pi/2 + 2*math.pi*i/n
    local col = (i < lit) and C.white or C.off
    if accent_low and i < lit and frac < 0.15 then col = C.red end
    dot(cr, cx + r*math.cos(a), cy + r*math.sin(a), (i < lit) and dr or dr*0.7, col)
  end
end

-- barra de pontos
function dot_bar(cr, x, y, w, n, frac, dr)
  local lit = math.floor(n * frac + 0.5)
  for i = 0, n - 1 do dot(cr, x + i * (w / (n - 1)), y, (i < lit) and dr or dr*0.6, (i < lit) and C.white or C.off) end
end

function glyph(cr, name, x, y, pitch, col)
  local g = GLYPHS[name]; if not g then return end
  for j = 1, 15 do
    local row = g[j]
    for i = 1, 15 do
      if row:sub(i, i) == "1" then dot(cr, x + (i - 0.5) * pitch, y + (j - 0.5) * pitch, pitch * 0.42, col or C.white) end
    end
  end
end

function image(cr, path, x, y, size)
  local s = cairo_image_surface_create_from_png(path)
  if cairo_surface_status(s) ~= 0 then cairo_surface_destroy(s); return end
  local w = cairo_image_surface_get_width(s)
  cairo_save(cr); cairo_translate(cr, x, y); cairo_scale(cr, size / w, size / w)
  cairo_set_source_surface(cr, s, 0, 0); cairo_paint(cr); cairo_restore(cr); cairo_surface_destroy(s)
end

-- lê "chave=valor" de um comando, com cache por N segundos
_cache = {}
function kv(cmd, every)
  local now = os.time(); local c = _cache[cmd]
  if c and now - c.t < (every or 5) then return c.v end
  local v = {}; local p = io.popen(cmd .. " 2>/dev/null")
  if p then for line in p:lines() do local k, val = line:match("^([%w_]+)=(.*)$"); if k then v[k] = val end end; p:close() end
  _cache[cmd] = { t = now, v = v }; return v
end

function with_cr(fn)
  if conky_window == nil then return end
  local cs = cairo_xlib_surface_create(conky_window.display, conky_window.drawable, conky_window.visual, conky_window.width, conky_window.height)
  local cr = cairo_create(cs)
  local ok, err = pcall(fn, cr)
  if not ok then print("agenteos-widgets: " .. tostring(err)) end
  cairo_destroy(cr); cairo_surface_destroy(cs)
end
