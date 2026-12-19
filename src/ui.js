import { voice, sfx } from './audio.js';
// DOM overlays: dialogue, minigames, ask-the-elder. Each returns a Promise that resolves when closed.
const overlay = document.getElementById('overlay');

const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const shuffle = (a) => { const b = [...a]; for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; };

function open(html, centered = false) {
  overlay.innerHTML = `<div class="box">${html}</div>`;
  overlay.classList.toggle('center', centered);
  overlay.hidden = false;
  return overlay.firstElementChild;
}
export function close() { overlay.hidden = true; overlay.innerHTML = ''; }
export const isOpen = () => !overlay.hidden;

// Typewriter dialogue. Space / Enter / click advances (first press finishes the line).
export function say(name, lines) {
  return new Promise((resolve) => {
    const box = open(`<div class="who">${esc(name || '')}</div><div class="text"></div><div class="hint">▼ space / tap</div>`);
    const text = box.querySelector('.text');
    let i = 0, timer = null, full = '';
    const show = () => {
      full = lines[i]; let n = 0; text.textContent = '';
      const ar = /[\u0600-\u06FF]/.test(full); text.dir = ar ? 'rtl' : 'ltr'; text.classList.toggle('arabic', ar);
      clearInterval(timer);
      timer = setInterval(() => { n += 1; text.textContent = full.slice(0, n); voice(name, full[n - 1] || ''); if (n >= full.length) clearInterval(timer); }, 22);
    };
    const next = (e) => {
      if (e.type === 'keydown' && ![' ', 'Enter', 'e', 'E'].includes(e.key)) return;
      e.preventDefault(); e.stopImmediatePropagation();
      if (text.textContent.length < full.length) { clearInterval(timer); text.textContent = full; return; }
      i += 1;
      if (i < lines.length) return show();
      clearInterval(timer);
      window.removeEventListener('keydown', next, true);
      overlay.removeEventListener('pointerup', next);
      close(); resolve();
    };
    // Defer so the key that opened the dialogue doesn't also skip the first line.
    setTimeout(() => { window.addEventListener('keydown', next, true); overlay.addEventListener('pointerup', next); }, 150);
    show();
  });
}

const sourceLine = (g) => (g.source ? `<div class="source">Source: ${esc(g.source)}</div>` : '');

// Put the items in the right order.
function order(g) {
  return new Promise((resolve) => {
    const box = open(`<h2>${esc(g.title)}</h2><p class="prompt">${esc(g.prompt || '')}</p>
      <ol class="done"></ol><div class="grid"></div><div class="status"></div>${sourceLine(g)}`, true);
    const done = box.querySelector('.done'), grid = box.querySelector('.grid'), status = box.querySelector('.status');
    let next = 0;
    for (const item of shuffle(g.items)) {
      const b = document.createElement('button'); b.className = 'btn'; b.textContent = item;
      b.onclick = () => {
        if (item === g.items[next]) {
          next += 1; b.remove();
          const li = document.createElement('li'); li.textContent = item; done.append(li);
          status.textContent = '';
          if (next === g.items.length) finish(box, g, resolve);
        } else {
          b.classList.remove('bad'); void b.offsetWidth; b.classList.add('bad');
          status.textContent = 'Not yet, what comes before that?';
        }
      };
      grid.append(b);
    }
  });
}

// Match left items to right items.
function match(g) {
  return new Promise((resolve) => {
    const box = open(`<h2>${esc(g.title)}</h2><p class="prompt">${esc(g.prompt || '')}</p>
      <div class="cols"><div class="grid left"></div><div class="grid right"></div></div><div class="status"></div>${sourceLine(g)}`, true);
    const status = box.querySelector('.status');
    let picked = null, matched = 0;
    const mk = (txt, key, side) => {
      const b = document.createElement('button'); b.className = 'btn' + (/[\u0600-\u06FF]/.test(txt) ? ' arabic' : '');
      b.textContent = txt; b.dataset.key = key;
      b.onclick = () => {
        if (b.disabled) return;
        if (side === 'left') { box.querySelectorAll('.left .btn').forEach((x) => x.classList.remove('primary')); picked = b; b.classList.add('primary'); return; }
        if (!picked) { status.textContent = 'Pick one on the left first.'; return; }
        if (picked.dataset.key === String(key)) {
          for (const x of [picked, b]) { x.classList.remove('primary'); x.classList.add('good'); x.disabled = true; } sfx('good');
          picked = null; matched += 1; status.textContent = '';
          if (matched === g.pairs.length) finish(box, g, resolve);
        } else { b.classList.remove('bad'); void b.offsetWidth; b.classList.add('bad'); sfx('bad'); status.textContent = 'Try another one.'; }
      };
      return b;
    };
    g.pairs.forEach(([l], i) => box.querySelector('.left').append(mk(l, i, 'left')));
    shuffle(g.pairs.map((p, i) => [p[1], i])).forEach(([r, i]) => box.querySelector('.right').append(mk(r, i, 'right')));
  });
}

// Multiple-choice questions, one at a time. Wrong answers explain and let you retry.
function quiz(g) {
  return new Promise((resolve) => {
    const box = open(`<h2>${esc(g.title)}</h2><p class="prompt q"></p><div class="grid"></div><div class="status"></div>${sourceLine(g)}`, true);
    const qEl = box.querySelector('.q'), grid = box.querySelector('.grid'), status = box.querySelector('.status');
    let qi = g.leaveOnWrong ? (g._at || 0) : 0;
    const ask = () => {
      const q = g.questions[qi];
      qEl.textContent = `${qi + 1}/${g.questions.length}. ${q.q}`; grid.innerHTML = ''; status.textContent = '';
      q.choices.forEach((c, ci) => {
        const b = document.createElement('button'); b.className = 'btn'; b.textContent = c;
        b.onclick = () => {
          if (ci === q.answer) {
            b.classList.add('good'); sfx('good'); grid.querySelectorAll('.btn').forEach((x) => (x.disabled = true));
            status.textContent = q.explain || 'Correct!';
            setTimeout(() => { qi += 1; if (qi >= g.questions.length) g._at = 0; qi < g.questions.length ? ask() : finish(box, g, resolve); }, 1400);
          } else {
            b.classList.remove('bad'); void b.offsetWidth; b.classList.add('bad'); sfx('bad'); status.textContent = g.wrong || 'Not quite, try again.';
            // leaveOnWrong: send the player back out to find the answer; next time the quiz resumes at this question
            if (g.leaveOnWrong) { g._at = qi; grid.querySelectorAll('.btn').forEach((x) => (x.disabled = true)); setTimeout(() => { close(); resolve(false); }, 1800); }
          }
        };
        grid.append(b);
      });
    };
    ask();
  });
}

function finish(box, g, resolve) {
  const status = box.querySelector('.status');
  status.innerHTML = `<strong style="color:var(--good)">★ ${esc(g.success || 'Well done!')}</strong>`;
  const b = document.createElement('button'); b.className = 'btn primary'; b.textContent = 'Continue';
  b.style.marginTop = '12px'; b.onclick = () => { close(); resolve(true); };
  status.after(b); b.focus();
}

export function minigame(g) {
  if (g.type === 'order') return order(g);
  if (g.type === 'match') return match(g);
  if (g.type === 'quiz') return quiz(g);
  if (g.type === 'catch') return catchWords(g);
  if (g.type === 'boss') return bossFight(g);
  return Promise.resolve(true);
}

// If the AI can't be reached (offline, local build), answer from the act's own lessons.
export const lessons = { list: [] };
function offlineAnswer(q) {
  const words = q.toLowerCase().match(/[a-z]{4,}/g) || [];
  let best = null, score = 0;
  for (const k of lessons.list) {
    const t = k.text.toLowerCase(); const sc = words.filter((w) => t.includes(w)).length;
    if (sc > score) { score = sc; best = k; }
  }
  return best ? `${best.text} (source: ${best.source})` : "Hmm, I'm not sure about that one. Ask Ustaz Airil at the masjid, he knows more than this old man.";
}

// Ask the elder: grounded Q&A through /api/ask (Nebius Token Factory).
export function askElder(name) {
  return new Promise((resolve) => {
    const box = open(`<div class="who">${esc(name)}</div>
      <div>What would you like to ask?</div>
      <form class="ask"><input maxlength="200" placeholder="e.g. Why do we make wudu?" aria-label="Your question" /><button class="btn primary">Ask</button></form>
      <div class="answer"></div>
      <button class="btn bye" style="margin-top:12px">Goodbye</button>`, true);
    const input = box.querySelector('input'), answer = box.querySelector('.answer');
    // The game listens for WASD/Space on window; stop typed keys reaching it.
    for (const ev of ['keydown', 'keyup', 'keypress']) input.addEventListener(ev, (e) => e.stopPropagation());
    box.querySelector('.bye').onclick = () => { close(); resolve(); };
    box.querySelector('form').onsubmit = async (e) => {
      e.preventDefault();
      const question = input.value.trim(); if (!question) return;
      answer.textContent = `${name} is thinking…`;
      try {
        const r = await fetch('/api/ask', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question }) });
        const j = await r.json();
        if (!r.ok || !j.answer) throw new Error('no answer');
        answer.textContent = j.answer;
      } catch { answer.textContent = offlineAnswer(question); }
    };
    setTimeout(() => input.focus(), 50);
  });
}

// Big title card, e.g. chapter names. Fades in, holds, fades out.
export function banner(title, sub = '') {
  return new Promise((resolve) => {
    const el = document.createElement('div'); el.className = 'banner';
    el.innerHTML = `<div class="banner-title">${esc(title)}</div>${sub ? `<div class="banner-sub">${esc(sub)}</div>` : ''}`;
    document.body.append(el);
    requestAnimationFrame(() => el.classList.add('on'));
    setTimeout(() => { el.classList.remove('on'); setTimeout(() => { el.remove(); resolve(); }, 500); }, 2200);
  });
}

// Full-screen fade to/from black.
const curtain = Object.assign(document.createElement('div'), { className: 'curtain' });
document.body.append(curtain);
export function fade(dir, ms = 420) {
  curtain.style.transitionDuration = `${ms}ms`;
  return new Promise((resolve) => { curtain.classList.toggle('on', dir === 'out'); setTimeout(resolve, ms); });
}

// Cinematic: full-screen animated pixel panel (a horizontal strip of frames), dialogue on top.
// def = { src, frames, fps, w, h }   fx = "shake" | "flash"
export async function cinematic(def, name, lines, fx) {
  if (!def) return say(name, lines);
  const wrap = document.createElement('div'); wrap.className = 'cine' + (fx ? ` fx-${fx}` : '');
  const pane = document.createElement('div'); pane.className = 'cine-frame';
  wrap.append(pane); document.body.append(wrap);
  const fit = () => {
    const scale = Math.max(1, Math.floor(Math.min(innerWidth / def.w, (innerHeight * 0.72) / def.h)));
    Object.assign(pane.style, { width: `${def.w * scale}px`, height: `${def.h * scale}px`, backgroundImage: `url(${def.src})`, backgroundSize: `${def.w * def.frames * scale}px ${def.h * scale}px` });
    return scale;
  };
  let scale = fit(), f = 0;
  const tick = setInterval(() => { f = (f + 1) % def.frames; pane.style.backgroundPosition = `-${f * def.w * scale}px 0`; }, 1000 / (def.fps || 6));
  const onResize = () => { scale = fit(); }; addEventListener('resize', onResize);
  requestAnimationFrame(() => wrap.classList.add('on'));
  await new Promise((r) => setTimeout(r, 350));
  await say(name, lines);
  wrap.classList.remove('on');
  await new Promise((r) => setTimeout(r, 300));
  clearInterval(tick); removeEventListener('resize', onResize); wrap.remove();
}

// Tangkap Kata: words fall for g.seconds; the player and a CPU rival race to catch good words (+1) and dodge bad ones (-1).
// g = { title, seconds, good: [...], bad: [...], player: {name, img}, rival: {name, img, speed, mistake} }  resolves true if the player wins.
function catchWords(g) {
  return new Promise((resolve) => {
    const box = open(`<h2>${esc(g.title)}</h2><canvas class="catch" width="480" height="270"></canvas>
      <div class="catch-pad"><button class="btn" data-d="-1">◀</button><span class="status">← → or A / D to move</span><button class="btn" data-d="1">▶</button></div>`, true);
    const cv = box.querySelector('canvas'), ctx = cv.getContext('2d'); ctx.imageSmoothingEnabled = false;
    const status = box.querySelector('.status');
    const load = (src) => { const i = new Image(); i.src = src; return i; };
    const me = { x: 160, dir: 0, score: 0, img: load(g.player.img), speed: 190, name: g.player.name };
    g._plays = (g._plays || 0) + 1; const lv = g._plays - 1; // Nana gets better every rematch
    const cpu = { x: 320, score: 0, img: load(g.rival.img), speed: (g.rival.speed || 140) + lv * 25, name: g.rival.name, target: null };
    const mistake = Math.max(0.03, (g.rival.mistake ?? 0.2) - lv * 0.05), fall = 1 + lv * 0.15, rate = Math.max(0.45, 0.75 - lv * 0.08);
    const GROUND = 250, CH = 40, CW = 32;
    let words = [], t = 0, spawn = 0, last = performance.now(), done = false;
    const keys = (e, v) => {
      const k = e.key.toLowerCase();
      if (k === 'arrowleft' || k === 'a') { me.dir = v ? -1 : me.dir === -1 ? 0 : me.dir; e.preventDefault(); e.stopImmediatePropagation(); }
      if (k === 'arrowright' || k === 'd') { me.dir = v ? 1 : me.dir === 1 ? 0 : me.dir; e.preventDefault(); e.stopImmediatePropagation(); }
    };
    const kd = (e) => keys(e, true), ku = (e) => keys(e, false);
    window.addEventListener('keydown', kd, true); window.addEventListener('keyup', ku, true);
    box.querySelectorAll('.catch-pad .btn').forEach((b) => {
      const d = +b.dataset.d;
      b.addEventListener('pointerdown', (e) => { e.preventDefault(); me.dir = d; });
      ['pointerup', 'pointerleave'].forEach((ev) => b.addEventListener(ev, () => { if (me.dir === d) me.dir = 0; }));
    });
    window.__catch = { me, cpu, get words() { return words; } }; // test/demo hook
    const pick = () => {
      const live = words.filter((w) => !w.gone && w.y < GROUND - CH);
      const pool = Math.random() < mistake ? live : live.filter((w) => w.good);
      cpu.target = pool.sort((a, b) => Math.abs(a.x - cpu.x) - Math.abs(b.x - cpu.x))[0] || null;
    };
    const frame = (now) => {
      if (done) return;
      const dt = Math.min(0.05, (now - last) / 1000); last = now; t += dt; spawn -= dt;
      if (spawn <= 0) {
        spawn = rate + Math.random() * 0.4;
        const good = Math.random() < 0.55, list = good ? g.good : g.bad, text = list[Math.floor(Math.random() * list.length)];
        ctx.font = 'bold 12px Courier New'; const w = ctx.measureText(text).width + 12;
        words.push({ text, good, w, x: 10 + w / 2 + Math.random() * (480 - w - 20), y: -10, v: (55 + Math.random() * 35) * fall });
      }
      me.x = Math.max(16, Math.min(464, me.x + me.dir * me.speed * dt));
      if (!cpu.target || cpu.target.gone || cpu.target.y > GROUND) pick();
      if (cpu.target) { const d = cpu.target.x - cpu.x; cpu.x += Math.sign(d) * Math.min(Math.abs(d), cpu.speed * dt); }
      for (const w of words) {
        if (w.gone) continue;
        w.y += w.v * dt;
        if (w.y > GROUND + 10) { w.gone = true; continue; }
        if (w.y > GROUND - CH - 4) for (const p of [me, cpu]) {
          if (!w.gone && Math.abs(p.x - w.x) < w.w / 2 + CW / 2 - 4) { w.gone = true; p.score += w.good ? 1 : -1; w.by = p; if (p === me) sfx(w.good ? 'good' : 'bad'); }
        }
      }
      words = words.filter((w) => !w.gone || (w.by && (w.fx = (w.fx || 0) + dt) < 0.5));
      // draw
      ctx.fillStyle = '#9fd3ff'; ctx.fillRect(0, 0, 480, 270); ctx.fillStyle = '#62a852'; ctx.fillRect(0, GROUND, 480, 20);
      ctx.font = 'bold 12px Courier New'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      for (const w of words) {
        if (w.by) { ctx.fillStyle = w.good ? '#2e9e5a' : '#c0392b'; ctx.fillText(w.good ? '+1' : '-1', w.by.x, GROUND - CH - 12 - w.fx * 30); continue; }
        ctx.fillStyle = '#fffaf0'; ctx.strokeStyle = '#28201e'; ctx.lineWidth = 2;
        ctx.fillRect(w.x - w.w / 2, w.y - 10, w.w, 20); ctx.strokeRect(w.x - w.w / 2, w.y - 10, w.w, 20);
        ctx.fillStyle = '#28201e'; ctx.fillText(w.text, w.x, w.y);
      }
      for (const p of [cpu, me]) if (p.img.complete) ctx.drawImage(p.img, 0, 0, 16, 20, Math.round(p.x - CW / 2), GROUND - CH, CW, CH);
      ctx.textAlign = 'left'; ctx.fillStyle = '#28201e'; ctx.font = 'bold 14px Courier New';
      ctx.fillText(`${me.name} ${me.score}`, 8, 14); ctx.textAlign = 'right'; ctx.fillText(`${cpu.name} ${cpu.score}`, 472, 14);
      ctx.textAlign = 'center'; ctx.fillText(`${Math.max(0, Math.ceil(g.seconds - t))}s · Round ${g._plays}`, 240, 14);
      if (t >= g.seconds) return end();
      requestAnimationFrame(frame);
    };
    const end = () => {
      done = true; window.removeEventListener('keydown', kd, true); window.removeEventListener('keyup', ku, true);
      const win = me.score > cpu.score; g._rec = g._rec || [0, 0]; g._rec[win ? 0 : 1] += 1; sfx(win ? 'win' : 'bad');
      status.innerHTML = `<strong>${esc(me.name)} ${me.score} : ${cpu.score} ${esc(cpu.name)}</strong> · ${win ? 'You win!' : `${esc(cpu.name)} wins!`} · Record ${g._rec[0]}–${g._rec[1]}`;
      const b = document.createElement('button'); b.className = 'btn primary'; b.textContent = 'Continue';
      b.onclick = () => { close(); resolve(win); }; status.after(b); b.focus();
    };
    let count = 3; status.textContent = lv ? `Round ${g._plays}: ${g.rival.name} got faster! Ready... 3` : 'Ready... 3';
    const cd = setInterval(() => { count -= 1; if (count > 0) status.textContent = `Ready... ${count}`; else { clearInterval(cd); status.textContent = '← → or A / D to move'; last = performance.now(); requestAnimationFrame(frame); } }, 700);
  });
}

// ---------- Ustaz Airil boss fight ----------
// Side-view arena. Each round: the question shows at the top, jumbled answers float around;
// jump into the right one. Wrong answer or a rotan hit = lose a heart. Between questions
// Ustaz swings the rotan and you dodge. Lose all hearts: resolve(false), resume at that question.
function bossFight(g) {
  return new Promise((resolve) => {
    const W = 480, H = 270, GROUND = 240;
    const box = open(`<h2>${esc(g.title)}</h2><canvas class="catch boss" width="${W}" height="${H}"></canvas>
      <div class="catch-pad"><button class="btn" data-d="-1">◀</button><button class="btn" data-j="1">▲</button><span class="status">← → move · ↑ / W / Space jump</span><button class="btn" data-d="1">▶</button></div>`, true);
    const cv = box.querySelector('canvas'), ctx = cv.getContext('2d'); ctx.imageSmoothingEnabled = false;
    const status = box.querySelector('.status');
    const load = (src) => { const i = new Image(); i.src = src; return i; };
    const imgMe = load(g.player.img), imgU = load(g.boss.img);
    const Q = g.questions; let qi = g._at || 0;
    const allChoices = [...new Set(Q.flatMap((q) => q.choices))];
    const me = { x: 80, y: GROUND, vy: 0, dir: 0, hearts: g.hearts || 5, inv: 0 };
    const ustaz = { x: 440, t: 0 };
    let phase = 'intro', pt = 0, bubbles = [], canes = [], flash = '', flashT = 0, last = performance.now(), done = false, jumpReq = false;
    const keys = (e, v) => {
      const k = e.key.toLowerCase();
      if (k === 'arrowleft' || k === 'a') { me.dir = v ? -1 : me.dir === -1 ? 0 : me.dir; }
      else if (k === 'arrowright' || k === 'd') { me.dir = v ? 1 : me.dir === 1 ? 0 : me.dir; }
      else if (k === 'arrowup' || k === 'w' || k === ' ') { if (v) jumpReq = true; }
      else return;
      e.preventDefault(); e.stopImmediatePropagation();
    };
    const kd = (e) => keys(e, true), ku = (e) => keys(e, false);
    window.addEventListener('keydown', kd, true); window.addEventListener('keyup', ku, true);
    box.querySelectorAll('.catch-pad [data-d]').forEach((b) => {
      const d = +b.dataset.d;
      b.addEventListener('pointerdown', (e) => { e.preventDefault(); me.dir = d; });
      ['pointerup', 'pointerleave'].forEach((ev) => b.addEventListener(ev, () => { if (me.dir === d) me.dir = 0; }));
    });
    box.querySelector('[data-j]').addEventListener('pointerdown', (e) => { e.preventDefault(); jumpReq = true; });
    window.__boss = { jump: () => { jumpReq = true; }, me, get bubbles() { return bubbles; }, get phase() { return phase; }, get qi() { return qi; } }; // test hook
    const shuffle = (a) => a.map((v) => [Math.random(), v]).sort((x, y) => x[0] - y[0]).map((x) => x[1]);
    const startQuestion = () => {
      const q = Q[qi]; const right = q.choices[q.answer];
      const extra = shuffle(allChoices.filter((c) => !q.choices.includes(c))).slice(0, 2 + Math.min(3, qi));
      const texts = shuffle([...q.choices, ...extra]);
      ctx.font = 'bold 11px Courier New';
      bubbles = texts.map((text, i) => {
        const w = Math.min(150, ctx.measureText(text).width + 14);
        return { text, right: text === right, w, x: 60 + Math.random() * (W - 200), y: 112 + (i % 4) * 22 + Math.random() * 8,
          vx: (Math.random() < 0.5 ? -1 : 1) * (25 + qi * 6 + Math.random() * 20), vy: (Math.random() - 0.5) * (20 + qi * 4), ph: Math.random() * 6 };
      });
      phase = 'question'; pt = 0;
    };
    const startDodge = () => { phase = 'dodge'; pt = 0; canes = []; bubbles = []; };
    const hurt = (why) => {
      if (me.inv > 0) return; me.hearts -= 1; me.inv = 1.2; flash = why; flashT = 1.2; sfx('bad');
      if (me.hearts <= 0) end(false);
    };
    const wrap = (text, w) => { // up to 2 lines inside a bubble
      const words = text.split(' '); const lines = ['']; for (const wd of words) { const t = (lines[lines.length - 1] + ' ' + wd).trim(); if (ctx.measureText(t).width > w - 10 && lines[lines.length - 1]) lines.push(wd); else lines[lines.length - 1] = t; } return lines.slice(0, 2);
    };
    const frame = (now) => {
      if (done) return;
      const dt = Math.min(0.05, (now - last) / 1000); last = now; pt += dt; ustaz.t += dt; me.inv = Math.max(0, me.inv - dt); flashT -= dt;
      // player physics
      me.x = Math.max(12, Math.min(W - 80, me.x + me.dir * 170 * dt));
      if (jumpReq && me.y >= GROUND) { me.vy = -390; sfx('door'); } jumpReq = false;
      me.vy += 900 * dt; me.y = Math.min(GROUND, me.y + me.vy * dt); if (me.y >= GROUND) me.vy = 0;
      const pb = { x: me.x - 12, y: me.y - 36, w: 24, h: 36 };
      if (phase === 'intro' && pt > 1.2) startQuestion();
      if (phase === 'question') {
        for (const b of bubbles) {
          if (b.gone) continue;
          b.x += b.vx * dt; b.y += b.vy * dt + Math.sin(ustaz.t * 2 + b.ph) * 12 * dt;
          const RX = W - 84; if (b.x < b.w / 2 || b.x > RX - b.w / 2) b.vx *= -1; if (b.y < 108 || b.y > GROUND - 42) b.vy *= -1;
          b.x = Math.max(b.w / 2, Math.min(RX - b.w / 2, b.x)); b.y = Math.max(108, Math.min(GROUND - 42, b.y));
          if (pb.x < b.x + b.w / 2 && pb.x + pb.w > b.x - b.w / 2 && pb.y < b.y + 14 && pb.y + pb.h > b.y - 14) {
            if (b.right) {
              sfx('good'); flash = Q[qi].explain || 'Correct!'; flashT = 1.6; qi += 1; g._at = qi;
              if (qi >= Q.length) return end(true);
              startDodge(); break;
            } else if (me.inv <= 0) { b.gone = true; hurt('Wrong answer!'); }
          }
        }
      }
      if (phase === 'dodge') {
        const len = 4 + Math.min(4, qi * 0.4);
        if (pt < len && Math.random() < dt * (1.6 + qi * 0.35)) {
          const swing = Math.random() < 0.35;
          canes.push(swing ? { kind: 'swing', x: W - 60, y: GROUND - 10, vx: -(220 + qi * 15) } : { kind: 'drop', x: 20 + Math.random() * (W - 100), y: 50, vy: 160 + qi * 18, warn: 0.45 });
          if (swing) sfx('alert');
        }
        for (const c of canes) {
          if (c.kind === 'drop') { if (c.warn > 0) { c.warn -= dt; continue; } c.y += c.vy * dt; }
          else c.x += c.vx * dt;
          const cb = c.kind === 'drop' ? { x: c.x - 3, y: c.y - 18, w: 6, h: 36 } : { x: c.x - 26, y: c.y - 3, w: 52, h: 6 };
          if (!c.hit && pb.x < cb.x + cb.w && pb.x + pb.w > cb.x && pb.y < cb.y + cb.h && pb.y + pb.h > cb.y) { c.hit = true; hurt('Ouch! The rotan!'); }
        }
        canes = canes.filter((c) => c.y < H + 30 && c.x > -60);
        if (pt >= len && !canes.length) startQuestion();
      }
      // ---- draw ----
      ctx.fillStyle = '#efe3c4'; ctx.fillRect(0, 0, W, H);
      ctx.fillStyle = '#d9c79f'; for (let x = 0; x < W; x += 48) ctx.fillRect(x, 0, 2, GROUND); // masjid wall panels
      ctx.fillStyle = '#2f6b4f'; ctx.fillRect(0, GROUND, W, H - GROUND); ctx.fillStyle = '#3d8a66'; for (let x = 0; x < W; x += 16) ctx.fillRect(x, GROUND, 8, 4);
      // ustaz on the right, bobbing; rotan raised during dodge
      const ux = ustaz.x, uy = GROUND - 40 + Math.sin(ustaz.t * 3) * 2;
      if (imgU.complete) { ctx.save(); ctx.scale(-1, 1); ctx.drawImage(imgU, 0, 0, 16, 20, -(ux + 32), uy - 40, 64, 80); ctx.restore(); }
      if (phase === 'dodge') { ctx.save(); ctx.translate(ux - 20, uy - 4); ctx.rotate(Math.PI + Math.sin(ustaz.t * 10) * 0.8); ctx.fillStyle = '#8a5a2b'; ctx.fillRect(0, -2, 34, 4); ctx.restore(); }
      for (const c of canes) {
        ctx.fillStyle = '#8a5a2b';
        if (c.kind === 'drop') { if (c.warn > 0) { ctx.fillStyle = 'rgba(192,57,43,.5)'; ctx.fillRect(c.x - 8, GROUND - 4, 16, 4); continue; } ctx.fillRect(c.x - 3, c.y - 18, 6, 36); }
        else ctx.fillRect(c.x - 26, c.y - 3, 52, 6);
      }
      ctx.font = 'bold 11px Courier New'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      for (const b of bubbles) {
        if (b.gone) continue;
        const lines = wrap(b.text, b.w), h = 14 + lines.length * 12;
        ctx.fillStyle = '#fffaf0'; ctx.strokeStyle = '#28201e'; ctx.lineWidth = 2; ctx.fillRect(b.x - b.w / 2, b.y - h / 2, b.w, h); ctx.strokeRect(b.x - b.w / 2, b.y - h / 2, b.w, h);
        ctx.fillStyle = '#28201e'; lines.forEach((l, i) => ctx.fillText(l, b.x, b.y - (lines.length - 1) * 6 + i * 12));
      }
      if (!(me.inv > 0 && Math.floor(me.inv * 10) % 2) && imgMe.complete) {
        if (me.dir < 0) { ctx.save(); ctx.scale(-1, 1); ctx.drawImage(imgMe, 0, 0, 16, 20, -(me.x + 16), me.y - 40, 32, 40); ctx.restore(); }
        else ctx.drawImage(imgMe, 0, 0, 16, 20, me.x - 16, me.y - 40, 32, 40);
      }
      // top bar: question / phase
      ctx.fillStyle = 'rgba(20,16,14,.85)'; ctx.fillRect(0, 0, W, 50);
      ctx.fillStyle = '#f4d35e'; ctx.font = 'bold 12px Courier New'; ctx.textAlign = 'left';
      ctx.fillText(`${Math.min(qi + 1, Q.length)}/${Q.length}`, 8, 12);
      ctx.fillStyle = '#ff6b6b'; ctx.textAlign = 'right'; ctx.fillText('♥'.repeat(Math.max(0, me.hearts)), W - 8, 12);
      ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.font = 'bold 12px Courier New';
      const head = phase === 'dodge' ? 'Dodge the rotan!' : phase === 'intro' ? 'Get ready...' : Q[qi].q;
      const hl = (() => { const ws = head.split(' '), out = ['']; for (const wd of ws) { const t = (out[out.length - 1] + ' ' + wd).trim(); if (ctx.measureText(t).width > W - 120 && out[out.length - 1]) out.push(wd); else out[out.length - 1] = t; } return out.slice(0, 2); })();
      hl.forEach((l, i) => ctx.fillText(l, W / 2, 20 + i * 15 + (hl.length === 1 ? 7 : 0)));
      if (flashT > 0) { ctx.fillStyle = flash.startsWith('Ouch') || flash.startsWith('Wrong') ? '#c0392b' : '#2e9e5a'; ctx.font = 'bold 14px Courier New'; ctx.fillText(flash, W / 2, 66); }
      requestAnimationFrame(frame);
    };
    const end = (win) => {
      done = true; window.removeEventListener('keydown', kd, true); window.removeEventListener('keyup', ku, true);
      if (win) g._at = 0; sfx(win ? 'win' : 'bad');
      status.innerHTML = win ? '<strong>You answered every question!</strong>' : `<strong>Out of hearts!</strong> ${esc(g.wrong || '')}`;
      const b = document.createElement('button'); b.className = 'btn primary'; b.textContent = 'Continue';
      b.onclick = () => { close(); resolve(win); }; status.after(b); b.focus();
    };
    requestAnimationFrame((n) => { last = n; requestAnimationFrame(frame); });
  });
}
