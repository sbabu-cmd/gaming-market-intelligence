import data from "../catalog.json" with { type: "json" };
const tokenize = (text) => text.toLowerCase().match(/[\p{L}\p{N}]+/gu) || [];
const counts = new Map();
const docs = data.games.map((g) => {
  const text = [g.title, ...g.tags].join(" ").toLowerCase();
  const terms = tokenize(text);
  for (const t of new Set(terms)) counts.set(t, (counts.get(t) || 0) + 1);
  return { id: g.id, text, terms };
});
const avg = docs.reduce((a, d) => a + d.terms.length, 0) / docs.length;
export function rank(q, mode) {
  if (!Object.hasOwn(data.examples, mode)) mode = "sql";
  if (Object.hasOwn(data.examples[mode], q))
    return { method: "recorded " + mode, ids: data.examples[mode][q] };
  const words = [...new Set(tokenize(q))];
  const bm = mode === "bm25";
  const matches = docs
    .map(({ text, id, terms }) => {
      let score = 0;
      for (const w of words) {
        if (!bm) {
          score += Number(text.includes(w));
          continue;
        }
        const f = terms.filter((t) => t === w).length;
        if (f)
          score +=
            (Math.log((docs.length + 1) / (counts.get(w) + 0.5)) * 2.2 * f) /
            (f + 1.2 * (0.25 + (0.75 * terms.length) / avg));
      }
      return { id, score };
    })
    .filter((d) => d.score > 0)
    .sort((a, b) => b.score - a.score);
  return {
    method: bm
      ? "BM25 on titles and tags"
      : mode === "sql"
        ? "keyword matches"
        : "keyword fallback · choose a sample for neural results",
    ids: matches.slice(0, 50).map((d) => d.id),
  };
}
export default function handler(req, res) {
  const { q, mode } = req.query;
  if (
    typeof q !== "string" ||
    !q.trim() ||
    q.length > 160 ||
    typeof mode !== "string"
  )
    return res.status(400).json({ error: "Invalid query" });
  res.json(rank(q, mode));
}
