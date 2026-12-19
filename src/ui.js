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
      clearInterval(timer);
      timer = setInterval(() => { n += 1; text.textContent = full.slice(0, n); if (n >= full.length) clearInterval(timer); }, 22);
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
          for (const x of [picked, b]) { x.classList.remove('primary'); x.classList.add('good'); x.disabled = true; }
          picked = null; matched += 1; status.textContent = '';
          if (matched === g.pairs.length) finish(box, g, resolve);
        } else { b.classList.remove('bad'); void b.offsetWidth; b.classList.add('bad'); status.textContent = 'Try another one.'; }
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
            b.classList.add('good'); grid.querySelectorAll('.btn').forEach((x) => (x.disabled = true));
            status.textContent = q.explain || 'Correct!';
            setTimeout(() => { qi += 1; if (qi >= g.questions.length) g._at = 0; qi < g.questions.length ? ask() : finish(box, g, resolve); }, 1400);
          } else {
            b.classList.remove('bad'); void b.offsetWidth; b.classList.add('bad'); status.textContent = g.wrong || 'Not quite, try again.';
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
