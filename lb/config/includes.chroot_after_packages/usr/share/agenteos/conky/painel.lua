-- AGENTE/OS: widgets do dia a dia (relógio, bateria, Wi-Fi, som/brilho, agenda, armazenamento, clima, agente)
dofile('/usr/share/agenteos/conky/base.lua')
local DIAS = {"domingo","segunda","terça","quarta","quinta","sexta","sábado"}
local MESES = {"jan","fev","mar","abr","mai","jun","jul","ago","set","out","nov","dez"}

function conky_painel()
  with_cr(function(cr)
    local st = kv("/usr/bin/agenteos-status", 5)
    -- RELÓGIO
    local z = os.date("%z"); card(cr, 0, 0, 420, 170, "RELÓGIO", "UTC" .. z:sub(1,1) .. tonumber(z:sub(2,3)))
    text(cr, 22, 128, os.date("%H:%M"), "Doto", 104, C.white, true, 2)
    local t = os.date("*t")
    text(cr, 24, 154, DIAS[t.wday] .. ", " .. t.day .. " " .. MESES[t.month], "Geist", 13, C.sec)
    -- BATERIA
    local bx, by = 525, 85
    circle(cr, bx, by, 85)
    local pct = tonumber(st.bat_pct)
    if pct then
      dot_ring(cr, bx, by, 70, 40, pct / 100, 4, true)
      text(cr, bx, by + 14, tostring(pct), "Doto", 48, C.white, true, 1, "c")
      text(cr, bx, by - 26, "BATERIA", "Geist Mono", 10, C.dim, false, 2, "c")
      text(cr, bx, by + 38, st.bat_info or "", "Geist Mono", 10, C.sec, false, 1, "c")
    else
      dot_ring(cr, bx, by, 70, 40, 1, 3)
      glyph(cr, "plug", bx - 22, by - 34, 3)
      text(cr, bx, by + 30, "NA TOMADA", "Geist Mono", 10, C.sec, false, 2, "c")
    end
    -- WI-FI
    local wx, wy = 715, 85
    circle(cr, wx, wy, 85)
    glyph(cr, "wifi", wx - 26, wy - 52, 3.5, (st.net_on == "1") and C.white or C.dim)
    text(cr, wx, wy + 20, st.net_nome or "OFFLINE", "Geist", 14, C.white, true, 0, "c")
    text(cr, wx, wy + 40, st.net_info or "", "Geist Mono", 10, C.dim, false, 1, "c")
    -- AGENDA
    card(cr, 0, 190, 420, 180, "AGENDA DE HOJE", (st.ag_n or "0") .. " EVENTOS")
    local y = 230
    local n = tonumber(st.ag_n) or 0
    if n == 0 then
      text(cr, 22, 262, "Nada marcado para hoje.", "Geist", 15, C.sec)
      text(cr, 22, 286, "Abra a Agenda para criar um evento.", "Geist", 12, C.dim)
    end
    for i = 1, math.min(n, 4) do
      local hora = st["ag" .. i .. "_h"] or ""; local tit = st["ag" .. i .. "_t"] or ""
      local prox = (st.ag_prox == tostring(i))
      if prox then rrect(cr, 12, y - 4, 396, 34, 14); rgba(cr, {0.11,0.11,0.11,1}); cairo_fill(cr) end
      text(cr, 24, y + 19, hora, "Doto", 20, prox and C.white or C.sec, true)
      text(cr, 110, y + 18, tit:sub(1, 34), "Geist", 14, prox and C.white or C.sec, prox)
      if prox then text(cr, 396, y + 18, "PRÓXIMO", "Geist Mono", 9, C.white, false, 1, "r") end
      y = y + 36
    end
    -- SOM E BRILHO
    card(cr, 440, 190, 360, 180, "SOM E BRILHO")
    glyph(cr, "speaker", 462, 236, 2)
    local vol = tonumber(st.vol) or 0
    dot_bar(cr, 510, 251, 220, 24, vol / 100, 3.4)
    text(cr, 780, 256, (st.mudo == "1") and "MUDO" or tostring(vol), "Doto", 18, C.white, true, 0, "r")
    glyph(cr, "sun", 462, 300, 2)
    local bri = tonumber(st.bri)
    dot_bar(cr, 510, 315, 220, 24, (bri or 0) / 100, 3.4)
    text(cr, 780, 320, bri and tostring(bri) or "n/d", "Doto", 18, C.white, true, 0, "r")
    text(cr, 462, 354, "Fn+teclas ou o ícone do painel ajustam", "Geist", 11, C.dim)
    -- ARMAZENAMENTO
    local sx, sy = 85, 475
    circle(cr, sx, sy, 85)
    local used = tonumber(conky_parse("${fs_used_perc /}")) or 0
    dot_ring(cr, sx, sy, 70, 40, used / 100, 4)
    text(cr, sx, sy - 22, "LIVRE", "Geist Mono", 10, C.dim, false, 2, "c")
    text(cr, sx, sy + 12, conky_parse("${fs_free /}"):gsub("iB", ""), "Doto", 26, C.white, true, 0, "c")
    text(cr, sx, sy + 34, used .. "% USADO", "Geist Mono", 9, C.sec, false, 1, "c")
    -- CLIMA
    card(cr, 190, 390, 230, 170, "CLIMA", (st.cl_cidade or ""):upper():sub(1, 14))
    if st.cl_temp then
      text(cr, 22 + 190, 470, st.cl_temp .. "°", "Doto", 56, C.white, true)
      glyph(cr, st.cl_icone or "cloud", 330, 425, 3)
      text(cr, 212, 506, st.cl_desc or "", "Geist", 13, C.sec)
      text(cr, 212, 530, "MÍN " .. (st.cl_min or "-") .. "  MÁX " .. (st.cl_max or "-"), "Geist Mono", 10, C.dim, false, 1)
    else
      glyph(cr, "cloud", 212, 420, 3)
      text(cr, 212, 500, "Sem dados ainda", "Geist", 13, C.sec)
      text(cr, 212, 522, "precisa de internet", "Geist Mono", 10, C.dim)
    end
    -- AGENTE
    card(cr, 440, 390, 360, 170, "AGENTE", "NATIVO")
    image(cr, st.ag_logo or "/usr/share/agenteos/logos/1-orbe-128.png", 460, 425, 96)
    text(cr, 574, 462, (st.agente or "AGENTE"):upper():sub(1, 12), "Doto", 30, C.white, true, 1)
    text(cr, 576, 490, st.ia_estado or "sem modelo", "Geist", 13, C.sec)
    text(cr, 576, 512, "voz: " .. (st.voz or "preparando"), "Geist Mono", 10, C.dim)
    text(cr, 576, 532, "chacoalhe o mouse ou Super+Espaço", "Geist Mono", 9, C.dim)
    if st.ia_ativo == "1" then dot(cr, 776, 405, 5, C.red) end
  end)
  return ""
end
