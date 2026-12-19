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
  return Promise.resolve(true);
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
    box.querySelector('.bye').onclick = () => { close(); resolve(); };
    box.querySelector('form').onsubmit = async (e) => {
      e.preventDefault();
      const question = input.value.trim(); if (!question) return;
      answer.textContent = `${name} is thinking…`;
      try {
        const r = await fetch('/api/ask', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question }) });
        const j = await r.json();
        answer.textContent = r.ok ? j.answer : `${name} can't hear you right now. Try again in a moment.`;
      } catch { answer.textContent = `${name} can't hear you right now. Try again in a moment.`; }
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
    const cpu = { x: 320, score: 0, img: load(g.rival.img), speed: g.rival.speed || 140, name: g.rival.name, target: null };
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
    const pick = () => {
      const live = words.filter((w) => !w.gone && w.y < GROUND - CH);
      const pool = Math.random() < (g.rival.mistake ?? 0.2) ? live : live.filter((w) => w.good);
      cpu.target = pool.sort((a, b) => Math.abs(a.x - cpu.x) - Math.abs(b.x - cpu.x))[0] || null;
    };
    const frame = (now) => {
      if (done) return;
      const dt = Math.min(0.05, (now - last) / 1000); last = now; t += dt; spawn -= dt;
      if (spawn <= 0) {
        spawn = 0.75 + Math.random() * 0.4;
        const good = Math.random() < 0.55, list = good ? g.good : g.bad, text = list[Math.floor(Math.random() * list.length)];
        ctx.font = 'bold 12px Courier New'; const w = ctx.measureText(text).width + 12;
        words.push({ text, good, w, x: 10 + w / 2 + Math.random() * (480 - w - 20), y: -10, v: 55 + Math.random() * 35 });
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
      ctx.textAlign = 'center'; ctx.fillText(`${Math.max(0, Math.ceil(g.seconds - t))}s`, 240, 14);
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
    let count = 3; status.textContent = 'Ready... 3';
    const cd = setInterval(() => { count -= 1; if (count > 0) status.textContent = `Ready... ${count}`; else { clearInterval(cd); status.textContent = '← → or A / D to move'; last = performance.now(); requestAnimationFrame(frame); } }, 700);
  });
}
