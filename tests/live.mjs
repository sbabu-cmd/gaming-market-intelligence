import assert from 'node:assert/strict';
const root = 'https://gamescope-discovery.vercel.app/';
const get = path => fetch(root + path, {signal: AbortSignal.timeout(30000)});
const catalog = await (await get('catalog.json')).json();
const ids = new Set(catalog.games.map(g => g.id));
for (const mode of ['dense','hybrid','rerank']) {
  const results = [];
  for (const q of [catalog.examples[0], 'calm fishing on a lake', 'high speed car races through city streets']) {
    const r = await get('api/neural?' + new URLSearchParams({mode,q}));
    assert.equal(r.status,200);
    const data = await r.json();
    assert.equal(data.method,'live '+mode);
    assert.equal(new Set(data.ids).size,10);
    assert.ok(data.ids.every(id => ids.has(id)));
    results.push(data.ids);
  }
  assert.notDeepEqual(results[1],results[2]);
  console.log(mode,'passed');
}
for (const file of ['vectors.npy','cross-encoder.onnx','sentence-transformers.onnx']) {
  const response = await get('inference/'+file);
  assert.equal(response.status,404);
  assert.ok(Number(response.headers.get('content-length'))<10000);
  assert.ok((await response.arrayBuffer()).byteLength<10000);
}
