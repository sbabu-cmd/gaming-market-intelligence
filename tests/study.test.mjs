import assert from "node:assert/strict";
import { study } from "../web/study.mjs";
let raw = null;
const store = {
  setItem: (_, v) => (raw = v),
  getItem: () => raw,
  removeItem: () => (raw = null),
};
const s = study(store, () => 1);
s.log("save");
assert.equal(raw, null);
s.enroll();
s.log("secret");
s.log("save");
assert.equal(study(store).arm, "reason");
assert.equal(JSON.parse(raw).events.length, 1);
s.erase();
assert.equal(raw, null);
