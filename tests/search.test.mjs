import assert from "node:assert/strict";
import { rank } from "../web/api/search.mjs";
assert.ok(rank("Portal 2", "bm25").ids.includes(620));
assert.deepEqual(rank("xxxyyyunknown", "sql").ids, []);
assert.ok(
  rank("relaxing farming and village friendships", "dense").method.startsWith(
    "recorded",
  ),
);
assert.match(rank("puzzle", "dense").method, /fallback/);
