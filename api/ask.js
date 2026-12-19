// POST /api/ask { question } -> { answer }
// The elder answers ONLY from this act's content (content/act1.json) and cites its sources,
// via Nebius Token Factory (OpenAI-compatible). Key stays server-side.
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const content = require('../content/act1.json');

const BASE = process.env.NEBIUS_BASE_URL || 'https://api.tokenfactory.eu-south1.nebius.com/v1/';
const MODEL = process.env.NEBIUS_MODEL || 'deepseek-ai/DeepSeek-V4.1-Flash-1017-fast';

function knowledge() {
  if (content.knowledge) return content.knowledge.map((k) => `- ${k.text} (source: ${k.source})`).join('\n');
  const out = [];
  for (const [id, g] of Object.entries(content.minigames)) {
    out.push(`## ${g.title} (source: ${g.source || 'none given'})`);
    if (g.items) out.push(g.items.map((s, i) => `${i + 1}. ${s}`).join('\n'));
    if (g.pairs) out.push(g.pairs.map(([a, b]) => `${a} = ${b}`).join('\n'));
    if (g.questions) out.push(g.questions.map((q) => `Q: ${q.q}\nA: ${q.choices[q.answer]}. ${q.explain || ''}`).join('\n'));
  }
  return out.join('\n\n');
}

const SYSTEM = `You are ${Object.values(content.maps || {}).flatMap((m) => m.npcs || []).find((n) => n.id === 'elder')?.name || 'the village elder'}, a kind, warm grandfather in a children's learning game. The player is a child (about 7 to 12 years old).

Rules:
- Answer ONLY using the knowledge below. Keep it to 2 or 3 short, simple sentences a child understands.
- When you answer from the knowledge, end with the source of the line you used, in brackets, exactly as written there (only that one source). When you are not sure, give no source.
- If the knowledge does not cover the question, or it asks for a religious ruling (halal/haram, fatwa, what is allowed), say kindly that you are not sure and they should ask their parents or their ustaz/ustazah. Do not guess.
- Never invent Quran verses, hadith, or sources. Never discuss anything unsafe or unrelated to learning; gently steer back to the village.

Knowledge:
${knowledge()}`;

export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'POST only' });
  const key = process.env.NEBIUS_API_KEY;
  if (!key) return res.status(500).json({ error: 'Server is missing NEBIUS_API_KEY' });

  let body = req.body;
  if (typeof body === 'string') { try { body = JSON.parse(body); } catch { body = {}; } }
  const question = String(body?.question || '').trim().slice(0, 200);
  if (!question) return res.status(400).json({ error: 'Ask a question' });

  try {
    const r = await fetch(new URL('chat/completions', BASE), {
      method: 'POST',
      headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
      signal: AbortSignal.timeout(25_000),
      body: JSON.stringify({
        model: MODEL,
        max_tokens: 600,
        temperature: 0.3,
        messages: [{ role: 'system', content: SYSTEM }, { role: 'user', content: question }],
      }),
    });
    if (!r.ok) return res.status(502).json({ error: `Model error ${r.status}` });
    const j = await r.json();
    const answer = (j.choices?.[0]?.message?.content || '').replace(/<think>[\s\S]*?<\/think>/g, '').trim();
    return res.status(200).json({ answer: answer || "Hmm, I'm not sure. Ask your parents or your ustaz." });
  } catch (e) {
    return res.status(504).json({ error: 'The elder took too long to answer' });
  }
}
