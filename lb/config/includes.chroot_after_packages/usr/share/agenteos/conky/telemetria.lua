-- AGENTE/OS: MODO AVANÇADO — telemetria técnica (CPU, RAM, GPU, temperatura, disco, rede, bateria, IA, relógio)
dofile('/usr/share/agenteos/conky/base.lua')
local hist = {}
function conky_telemetria()
  with_cr(function(cr)
    local st = kv("/usr/bin/agenteos-status --tecnico", 3)
    card(cr, 0, 0, 380, 690, "TELEMETRIA // MODO AVANÇADO")
    dot(cr, 356, 26, 4, C.red)
    -- relógio em matriz de pontos
    text(cr, 22, 84, os.date("%H:%M:%S"), "Doto", 44, C.white, true, 1)
    text(cr, 24, 106, "UPTIME " .. conky_parse("${uptime_short}"), "Geist Mono", 10, C.dim, false, 1)
    -- CPU
    local cpu = tonumber(conky_parse("${cpu cpu0}")) or 0
    dot_ring(cr, 80, 190, 52, 36, cpu / 100, 3.4)
    text(cr, 80, 200, cpu .. "%", "Doto", 26, C.white, true, 0, "c")
    text(cr, 80, 260, "CPU", "Geist Mono", 10, C.dim, false, 2, "c")
    local ncpu = tonumber(st.ncpu) or 1
    text(cr, 160, 140, "NÚCLEOS (" .. ncpu .. ")  " .. conky_parse("${freq_g}") .. " GHz", "Geist Mono", 10, C.dim, false, 1)
    for i = 1, math.min(ncpu, 16) do
      local v = tonumber(conky_parse("${cpu cpu" .. i .. "}")) or 0
      local col_x = 166 + (i - 1) * 12.5
      for j = 0, 9 do dot(cr, col_x, 250 - j * 10, (v / 10 > j) and 3.3 or 2.2, (v / 10 > j) and C.white or C.off) end
    end
    -- RAM / GPU / TEMP
    local ram = tonumber(conky_parse("${memperc}")) or 0
    dot_ring(cr, 70, 340, 42, 30, ram / 100, 3); text(cr, 70, 348, ram .. "%", "Doto", 20, C.white, true, 0, "c")
    text(cr, 70, 400, "RAM " .. conky_parse("${mem}"), "Geist Mono", 9, C.dim, false, 0, "c")
    local gpu = tonumber(st.gpu)
    dot_ring(cr, 190, 340, 42, 30, (gpu or 0) / 100, 3); text(cr, 190, 348, gpu and (gpu .. "%") or "n/d", "Doto", 20, C.white, true, 0, "c")
    text(cr, 190, 400, "GPU", "Geist Mono", 9, C.dim, false, 2, "c")
    local tmp = tonumber(st.temp)
    dot_ring(cr, 310, 340, 42, 30, (tmp or 0) / 100, 3, false)
    text(cr, 310, 348, tmp and (tmp .. "°") or "n/d", "Doto", 20, (tmp and tmp > 85) and C.red or C.white, true, 0, "c")
    text(cr, 310, 400, "TEMP", "Geist Mono", 9, C.dim, false, 2, "c")
    -- DISCO E REDE
    local y = 425
    text(cr, 22, y, "DISCO", "Geist Mono", 10, C.dim, false, 2)
    text(cr, 22, y + 26, "L " .. conky_parse("${diskio_read}") .. "/s   E " .. conky_parse("${diskio_write}") .. "/s", "Geist Mono", 12, C.white)
    text(cr, 22, y + 46, "/  " .. conky_parse("${fs_used /}") .. " de " .. conky_parse("${fs_size /}"), "Geist Mono", 11, C.sec)
    local ifc = st.iface or "lo"
    text(cr, 22, y + 86, "REDE (" .. ifc .. ")", "Geist Mono", 10, C.dim, false, 2)
    local down = conky_parse("${downspeedf " .. ifc .. "}"); local up = conky_parse("${upspeedf " .. ifc .. "}")
    text(cr, 22, y + 112, "↓ " .. down .. " KiB/s   ↑ " .. up .. " KiB/s", "Geist Mono", 12, C.white)
    table.insert(hist, tonumber(down) or 0); if #hist > 34 then table.remove(hist, 1) end
    local mx = 1; for _, v in ipairs(hist) do if v > mx then mx = v end end
    for i, v in ipairs(hist) do
      local h = math.floor(v / mx * 6 + 0.5)
      for j = 0, 5 do dot(cr, 26 + (i - 1) * 10, y + 160 - j * 8, (j < h) and 3 or 2, (j < h) and C.white or C.off) end
    end
    -- BATERIA e IA
    text(cr, 22, y + 190, "BATERIA", "Geist Mono", 10, C.dim, false, 2)
    text(cr, 22, y + 212, st.bat_pct and (st.bat_pct .. "%  " .. (st.bat_info or "")) or "sem bateria (AC)", "Geist Mono", 12, C.white)
    text(cr, 22, y + 236, "IA", "Geist Mono", 10, C.dim, false, 2)
    text(cr, 22, y + 258, (st.agente or "agente") .. ": " .. (st.ia_estado or "sem modelo"), "Geist Mono", 12, C.white)
  end)
  return ""
end
