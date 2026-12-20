// Clasificador de texto lineal para TurboWarp y App Inventor (JavaScript puro).
// M = contenido del modelo exportado en JSON.

const MAPA = { á: "a", à: "a", ä: "a", â: "a", é: "e", è: "e", ë: "e", ê: "e", í: "i", ì: "i", ï: "i", î: "i",
  ó: "o", ò: "o", ö: "o", ô: "o", ú: "u", ù: "u", ü: "u", û: "u", ñ: "n", ç: "c" };

function tokenizar(texto) {
  const tokens = [];
  let actual = "";
  for (let ch of texto.toLowerCase()) {
    ch = MAPA[ch] ?? ch;
    if (/^[a-z0-9]$/.test(ch)) actual += ch;
    else if (actual) { tokens.push(actual); actual = ""; }
  }
  if (actual) tokens.push(actual);
  return tokens;
}

function clasificarTexto(M, frase) {
  if (!M._indice) M._indice = new Map(M.vocabulario.map((w, i) => [w, i]));
  const valor = new Map();
  for (const t of tokenizar(frase)) {
    const i = M._indice.get(t);
    if (i !== undefined) valor.set(i, (valor.get(i) ?? 0) + 1);
  }
  if (M.idf) for (const [i, v] of valor) valor.set(i, v * M.idf[i]);
  if (M.norma_l2 && valor.size) {
    const n = Math.sqrt([...valor.values()].reduce((s, v) => s + v * v, 0));
    for (const [i, v] of valor) valor.set(i, v / n);
  }
  const p = M.sesgos.map((b, c) => {
    let acc = b;
    for (const [i, v] of valor) acc += v * M.pesos[c][i];
    return acc;
  });
  const max = Math.max(...p);
  const e = p.map((x) => Math.exp(x - max));
  const s = e.reduce((a, b) => a + b, 0);
  return e.map((x) => x / s);
}

if (typeof module !== "undefined") module.exports = { tokenizar, clasificarTexto };
