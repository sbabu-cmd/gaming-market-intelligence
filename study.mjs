const key = "gamescope:study:v1";
export function study(
  storage,
  random = () => crypto.getRandomValues(new Uint32Array(1))[0],
) {
  let state = JSON.parse(storage.getItem(key));
  const persist = () => storage.setItem(key, JSON.stringify(state));
  return {
    get arm() {
      return state?.arm;
    },
    enroll() {
      if (!state) {
        state = { arm: random() % 2 ? "reason" : "control", events: [] };
        persist();
      }
    },
    log(action) {
      if (!state || !["impression", "save", "open", "similar"].includes(action))
        return;
      if (state.events.length < 500) {
        state.events.push([action, Date.now()]);
        persist();
      }
    },
    export() {
      return JSON.stringify(state);
    },
    erase() {
      state = null;
      storage.removeItem(key);
    },
  };
}
