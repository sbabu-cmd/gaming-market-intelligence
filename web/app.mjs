import { study } from "./study.mjs";
const $ = (id) => document.getElementById(id);
const node = (parent, type, text, click) => {
  const el = document.createElement(type);
  el.textContent = text;
  if (click) el.onclick = click;
  parent.append(el);
  return el;
};
const ctx = document.querySelector("canvas").getContext("2d");
ctx.canvas.width = 960;
ctx.canvas.height = 440;
for (let i = 0; i < 46; i++) {
  ctx.beginPath();
  for (let x = 0; x < 960; x++)
    ctx.lineTo(
      x,
      220 +
        i * 3 +
        Math.sin(x / 115 + i / 18) * 95 +
        Math.sin(x / 54 - i / 17) * 50,
    );
  ctx.strokeStyle = "hsla(" + (158 + i * 1.8) + ",75%,68%,.6)";
  ctx.stroke();
}
const exp = study(localStorage);
function consent() {
  $("join").hidden = !!exp.arm;
  $("erase").hidden = $("download").hidden = !exp.arm;
}
$("join").onclick = () => {
  exp.enroll();
  consent();
  render();
};
$("erase").onclick = () => {
  exp.erase();
  consent();
  render();
};
$("download").onclick = () => {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([exp.export()], { type: "application/json" }),
  );
  a.download = "study.json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
};
consent();
const saved = new Set(JSON.parse(localStorage.getItem("saved") || "[]"));
const { games, cards, examples } = await fetch("catalog.json")
  .then((r) => r.json())
  .catch((e) => {
    $("status").textContent = "Catalog unavailable. Reload to retry.";
    throw e;
  });
const map = new Map(games.map((g) => [g.id, g]));
const api =
  location.hostname === "127.0.0.1" || location.hostname === "localhost";
const lookup = async (path, params) => {
  if (!api) {
    if (!location.hostname.endsWith(".vercel.app") || path !== "search")
      return null;
    path = "api/search";
  }
  try {
    const r = await fetch(path + "?" + new URLSearchParams(params), {
      signal: AbortSignal.timeout(4500),
    });
    return r.ok ? await r.json() : null;
  } catch {
    return null;
  }
};
let list,
  limit,
  label,
  seed,
  version = 0;
function show(items, title, game) {
  version++;
  list = items;
  limit = 9;
  label = title;
  seed = game;
  render();
}
function render() {
  $("saved").textContent = "Saved · " + saved.size;
  $("status").textContent =
    label +
    " · " +
    list.length +
    " games" +
    (list.length ? "" : " — try a different title or tag");
  $("results").replaceChildren();
  if (seed) exp.log("impression");
  list.slice(0, limit).forEach((g, i) => {
    const card = node($("results"), "article", "");
    const row = node(card, "div", "");
    row.className = "row";
    node(row, "small", String(i + 1).padStart(2, "0") + " / STEAM");
    const btn = node(
      row,
      "button",
      saved.has(g.id) ? "✓ Saved" : "+ Save",
      () => {
        if (saved.has(g.id)) saved.delete(g.id);
        else {
          saved.add(g.id);
          exp.log("save");
        }
        localStorage.setItem("saved", JSON.stringify([...saved]));
        if (label === "Saved games") list = list.filter((x) => saved.has(x.id));
        render();
      },
    );
    btn.setAttribute("aria-pressed", saved.has(g.id));
    node(card, "h3", g.title);
    node(card, "p", g.tags.slice(0, 3).join(" · "));
    if (seed && exp.arm !== "control")
      node(
        card,
        "p",
        "At least ten sampled accounts played both this game and " +
          seed.title +
          " for an hour each.",
      );
    node(
      card,
      "div",
      g.positive + "% positive · " + g.reviews.toLocaleString() + " reviews",
    );
    const m = node(card, "meter", "");
    m.max = 100;
    m.value = g.positive;
    m.setAttribute("aria-label", "Positive reviews");
    const actions = node(card, "div", "");
    actions.className = "row";
    const link = node(actions, "a", "Steam ↗", () => exp.log("open"));
    link.href = "https://store.steampowered.com/app/" + g.id + "/";
    link.target = "_blank";
    link.rel = "noreferrer";
    if (g.related.length)
      node(actions, "button", "Played together →", () => {
        exp.log("similar");
        show(
          g.related.map((id) => map.get(id)),
          "Related to " + g.title,
          g,
        );
        $("status").scrollIntoView();
      });
  });
  $("more").hidden = limit >= list.length;
}
$("more").onclick = () => {
  limit += 9;
  render();
};
$("saved").onclick = () =>
  show(
    games.filter((g) => saved.has(g.id)),
    "Saved games",
  );
$("all").onclick = () => {
  $("query").value = "";
  show(games, "Most reviewed");
};
$("all").click();
const queries = Object.keys(examples.sql);
for (const q of queries) node($("ideas"), "option", q).value = q;
let sample = 0;
$("example").onclick = () => {
  $("query").value = queries[sample++ % queries.length];
  $("search").requestSubmit();
};
$("mode").onchange = () => {
  if ($("query").value) $("search").requestSubmit();
};
$("search").onsubmit = async (e) => {
  e.preventDefault();
  const q = $("query").value.trim(),
    mode = $("mode").value;
  if (!q) return $("all").click();
  const v = ++version;
  $("status").textContent = "Searching…";
  const live = await lookup("search", { q, mode });
  if (v !== version) return;
  const ids = live?.ids || examples[mode][q];
  if (ids)
    return show(
      ids.map((id) => map.get(id)),
      live ? "API · " + live.method : "Recorded benchmark · " + mode,
    );
  const terms = q.toLowerCase().split(/\s+/);
  const matches = games.filter((g) =>
    terms.every((t) =>
      (g.title + " " + g.tags.join(" ")).toLowerCase().includes(t),
    ),
  );
  show(
    matches,
    "Local title & tag matches · use sample queries for all five models",
  );
};
for (const c of cards)
  node($("choices"), "button", c.question, () => {
    $("question").value = c.question;
    $("ask").requestSubmit();
  });
$("ask").onsubmit = async (e) => {
  e.preventDefault();
  const q = $("question").value.trim();
  const c =
    (await lookup("ask", { q })) ||
    cards.find((c) => c.question.toLowerCase() === q.toLowerCase());
  $("answer").textContent =
    c?.answer || "No verified answer. Choose a listed question.";
  if (c?.source)
    node($("answer"), "a", " View evidence ↗").href =
      "https://github.com/sbabu-cmd/gaming-market-intelligence/blob/main/" +
      c.source;
};
