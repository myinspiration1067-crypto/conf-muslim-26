// Smoke test for Nebius Token Factory. No dependencies (Node 18+).
// Usage: node --env-file=.env scripts/nebius-check.mjs ["your prompt"]
const base = process.env.NEBIUS_BASE_URL || "https://api.tokenfactory.eu-south1.nebius.com/v1/";
const key = process.env.NEBIUS_API_KEY;
const model = process.env.NEBIUS_MODEL;
if (!key) { console.error("NEBIUS_API_KEY missing: copy .env.example to .env and fill it in."); { process.exitCode = 1; await new Promise(r=>setTimeout(r,0)); process.exit(); } }

const headers = { Authorization: `Bearer ${key}`, "Content-Type": "application/json" };

const list = await fetch(new URL("models", base), { headers });
if (!list.ok) { console.error("models:", list.status, await list.text()); { process.exitCode = 1; await new Promise(r=>setTimeout(r,0)); process.exit(); } }
const ids = (await list.json()).data.map(m => m.id);
console.log(`Key works. ${ids.length} models, e.g.:\n  ` + ids.filter(i => /deepseek|glm|qwen|kimi/i.test(i)).slice(0, 12).join("\n  "));

const pick = model || ids.find(i => /DeepSeek-V4\.1-Flash.*fast/i.test(i)) || ids.find(i => /flash/i.test(i)) || ids[0];
const prompt = process.argv[2] || "Say salam and one sentence about what you can do, in under 25 words.";
const t0 = Date.now();
const r = await fetch(new URL("chat/completions", base), {
  method: "POST", headers,
  body: JSON.stringify({ model: pick, max_tokens: 200, messages: [{ role: "user", content: prompt }] }),
});
if (!r.ok) { console.error("chat:", r.status, await r.text()); { process.exitCode = 1; await new Promise(r=>setTimeout(r,0)); process.exit(); } }
const j = await r.json();
console.log(`\n${pick} (${Date.now() - t0} ms):\n${j.choices[0].message.content}\nusage: ${JSON.stringify(j.usage)}`);
