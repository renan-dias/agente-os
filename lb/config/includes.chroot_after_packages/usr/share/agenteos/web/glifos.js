// Glifos 7x7 em matriz de pontos (originais do AGENTE/OS). "x" = ponto aceso, "r" = ponto vermelho.
const GLIFOS = {
  inicio:   ["xxx.xxx","xxx.xxx","xxx.xxx",".......","xxx.xxx","xxx.xxr","xxx.xxx"],
  agentes:  ["..xxx..",".x...x.",".x...x.","..xxx..",".......","xxxxxxx","x.....x"],
  tarefas:  ["..xxx..",".x.x.x.","x..x..x","x..xxrx","x.....x",".x...x.","..xxx.."],
  agenda:   [".x...x.","xxxxxxx","x.....x","x.x.x.x","x.....x","x.x.r.x","xxxxxxx"],
  rotinas:  ["..xxxx.",".x...xx","x.....x","x.....x","xx...x.",".xxxx..","......."],
  aprender: ["..xxx..",".x...x.","x..r..x","x.....x",".x...x.","..x.x..","..xxx.."],
  modelos:  [".x.x.x.","xxxxxxx",".x...x.","xx.r.xx",".x...x.","xxxxxxx",".x.x.x."],
  web:      ["..xxx..",".x.x.x.","x..x..x","xxxxxxx","x..x..x",".x.x.r.","..xxx.."],
  pixel:    ["xxxxxxx","x.....x","x.x.x.x","x.....x","x.xxx.x","x.....x","xxxxxxx"],
  config:   ["...x...",".x.x.x.","..xxx..","xxx.xxx","..xxx..",".x.x.x.","...x..."],
  nucleo:   ["..xxx..",".x...x.","x..x..x","x.xrx.x","x..x..x",".x...x.","..xxx.."],
  perfis:   ["...x...","..x.x..",".x...x.","x..r..x",".x...x.","..x.x..","...x..."],
  voz:      ["...x...",".x.x...",".x.x.x.","xx.x.xx",".x.x.x.",".x.x...","...x..."],
  mais:     ["...x...","...x...","...x...","xxxxxxx","...x...","...x...","...x..."],
  play:     [".x.....",".xx....",".xxx...",".xxxx..",".xxx...",".xx....",".x....."],
};
function glifo(nome, tam = 16, cor = "#f2f2f2") {
  const g = GLIFOS[nome] || GLIFOS.mais; const p = tam / 7; const r = p * 0.38;
  let s = `<svg width="${tam}" height="${tam}" viewBox="0 0 ${tam} ${tam}">`;
  g.forEach((linha, y) => [...linha].forEach((c, x) => {
    if (c === "x") s += `<circle class="on" cx="${x * p + p / 2}" cy="${y * p + p / 2}" r="${r}" fill="${cor}"/>`;
    else if (c === "r") s += `<circle cx="${x * p + p / 2}" cy="${y * p + p / 2}" r="${r}" fill="#E8302A"/>`;
  }));
  return s + "</svg>";
}
// anel de pontos (estilo widget do Nothing OS)
function anel(pct, tam = 120, n = 36, rotulo = "", sub = "") {
  const c = tam / 2, R = tam / 2 - 8; let s = `<svg class="anel" width="${tam}" height="${tam}" viewBox="0 0 ${tam} ${tam}">`;
  for (let i = 0; i < n; i++) {
    const a = -Math.PI / 2 + (i / n) * Math.PI * 2, on = i / n < pct / 100;
    s += `<circle cx="${c + R * Math.cos(a)}" cy="${c + R * Math.sin(a)}" r="${on ? 2.6 : 1.6}" fill="${on ? (i === Math.floor((pct / 100) * n) - 1 ? "#E8302A" : "#f2f2f2") : "#333"}"/>`;
  }
  s += `<text x="${c}" y="${c + 4}" text-anchor="middle" font-family="Doto" font-weight="900" font-size="${tam / 5}" fill="#f2f2f2">${rotulo}</text>`;
  s += `<text x="${c}" y="${c + tam / 5}" text-anchor="middle" font-family="Geist Mono" font-size="8.5" letter-spacing="1" fill="#8a8a8a">${sub}</text>`;
  return s + "</svg>";
}
