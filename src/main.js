import Phaser from 'phaser';
import content from '../content/act1.json';
import { isOpen } from './ui.js';
import { lessons } from './ui.js';
import { state, run, has, snapshot, writeSave, readSave, applySave } from './script.js';
import { sfx, toggleMute, isMuted } from './audio.js';
import './style.css';

const T = 32; // on-screen tile size (art is 16px, drawn at 2x)

// Tile legend shared by every map. art = image in public/assets, under = drawn beneath it, solid = blocks walking.
const TILES = {
  '.': { art: 'grass' },
  '=': { art: 'path' },
  '#': { art: 'tree', under: 'grass', solid: true, depth: true },
  '~': { art: 'water', solid: true },
  f: { art: 'flower' },
  ',': { art: 'floor' },
  W: { art: 'wall', solid: true },
  c: { art: 'carpet' },
  M: { art: 'mihrab', solid: true },
  x: { art: 'fence', under: 'grass', solid: true, depth: true },
  w: { art: 'window', solid: true },
  k: { art: 'paving' },
  v: { art: 'veg', solid: true },
  z: { art: 'sand' },
  ' ': { solid: true },
};
const ART = ['player', 'elder', 'girl', 'man', 'grass', 'path', 'tree', 'house', 'masjid', 'water', 'flower', 'floor', 'wall', 'carpet', 'mihrab'];
// Everything a map names (buildings, props, NPC sprites) is loaded automatically: drop the PNG in public/assets and use its name.
const maps = Object.values(content.maps);
for (const m of maps) for (const o of [...(m.buildings || []), ...(m.props || [])]) if (o.art && !ART.includes(o.art)) ART.push(o.art);
ART.push('fence', 'window', 'paving', 'veg', 'sand');
const CHARS = [...new Set(['player', content.player.sprite || 'player', 'elder', 'girl', 'man', ...maps.flatMap((m) => (m.npcs || []).map((n) => n.sprite || 'man'))])];
const SIZES = content.sprites || {};
const sizeOf = (k) => SIZES[k] || { w: 16, h: 16 };
const totalStars = content.totalStars ?? Object.keys(content.minigames).length;

class World extends Phaser.Scene {
  constructor() { super('world'); }

  init(data) {
    this.content = content;
    this.totalStars = totalStars;
    const d = data?.map ? data : bootData;
    this.mapId = d?.map || content.start.map;
    this.spawn = d?.at || content.start.at;
    this.map = content.maps[this.mapId];
  }

  preload() {
    this.load.on('loaderror', () => {});
    for (const k of ART) if (!this.textures.exists(k)) this.load.image(k, `assets/${k}.png`);
    for (const k of CHARS) if (!this.textures.exists(`${k}-walk`)) this.load.spritesheet(`${k}-walk`, `assets/${k}-walk.png`, { frameWidth: sizeOf(k).w, frameHeight: sizeOf(k).h });
  }

  create() {
    const m = this.map, rows = m.layout, H = rows.length, W = rows[0].length;
    this.W = W; this.H = H;
    const tex = (k) => k && this.textures.exists(k);
    for (const k of CHARS) {
      if (!tex(`${k}-walk`) || this.anims.exists(`${k}-down`)) continue;
      ['down', 'up', 'side'].forEach((dir, i) => this.anims.create({ key: `${k}-${dir}`, frames: this.anims.generateFrameNumbers(`${k}-walk`, { frames: [i * 3 + 1, i * 3, i * 3 + 2, i * 3] }), frameRate: 8, repeat: -1 }));
    }
    const walls = this.physics.add.staticGroup();
    this.cameras.main.setBackgroundColor(m.background || '#0b0c10');

    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const t = TILES[rows[y][x]] || TILES['.'], px = x * T + T / 2, py = y * T + T / 2;
      if (tex(t.under)) this.add.image(px, py, t.under).setDisplaySize(T, T);
      if (tex(t.art)) this.add.image(px, py, t.art).setDisplaySize(T, T).setDepth(t.depth ? py + T / 2 : 0);
      if (t.solid) walls.add(this.add.zone(px, py, T, T));
    }

    // Buildings: whole sprites, solid footprint, optional door that leads to another map.
    this.exits = [...(m.exits || [])];
    for (const b of m.buildings || []) {
      if (tex(b.art)) this.add.image((b.x + b.w / 2) * T, (b.y + b.h / 2) * T, b.art).setDisplaySize(b.w * T, b.h * T).setDepth(b.solid === false ? 1 : (b.y + b.h) * T);
      if (b.solid !== false) for (let y = b.y; y < b.y + b.h; y++) for (let x = b.x; x < b.x + b.w; x++) walls.add(this.add.zone(x * T + T / 2, y * T + T / 2, T, T));
      if (b.door) this.exits.push({ x: b.door.x, y: b.door.y, w: b.door.w || 1, h: 1, to: b.door.to, at: b.door.at });
    }

    // Props: decorations and things to inspect. { x, y, art, w, h, solid, name, talk: [script] }. Only the bottom row blocks walking.
    this.props = (m.props || []).map((o) => {
      const w = o.w || 1, h = o.h || 1, cx = (o.x + w / 2) * T, by = (o.y + h) * T;
      const img = tex(o.art) ? this.add.image(cx, by, o.art).setOrigin(0.5, 1).setDisplaySize(w * T, h * T).setDepth(by - 2) : null;
      if (o.solid !== false) for (let x = o.x; x < o.x + w; x++) walls.add(this.add.zone(x * T + T / 2, by - T / 2, T, T * 0.6));
      return { ...o, sprite: { x: cx, y: by - T / 2, visible: !!o.talk }, img };
    });

    // NPCs on this map
    this.npcs = (m.npcs || []).map((n) => {
      const [nx, ny] = state.npcPos[n.id] || [n.x, n.y];
      const px = nx * T + T / 2, py = ny * T + T / 2;
      const key = n.sprite || 'man';
      const sprite = tex(`${key}-walk`) ? this.add.sprite(px, py, `${key}-walk`, 0) : tex(key) ? this.add.image(px, py, key).setDisplaySize(T, T) : this.add.rectangle(px, py, T * 0.7, T * 0.85, 0xffffff);
      sprite.charKey = key;
      const head = sprite.anims ? this.fitChar(sprite, key) : T * 0.5; const lo = head + 6, mo = head + 20;
      sprite.setDepth(py + T / 2);
      const zone = this.add.zone(px, py, T * 0.8, T * 0.8); walls.add(zone);
      const label = this.add.text(px, py - lo, n.name, { fontFamily: 'Courier New', fontSize: '11px', color: '#fff', stroke: '#000', strokeThickness: 3 }).setOrigin(0.5).setDepth(9000);
      const markText = this.add.text(px, py - mo, '!', { fontFamily: 'Courier New', fontSize: '16px', color: '#f4d35e', stroke: '#000', strokeThickness: 3, fontStyle: 'bold' }).setOrigin(0.5).setDepth(9000);
      markText.bob = this.tweens.add({ targets: markText, y: markText.y - 4, yoyo: true, repeat: -1, duration: 500 });
      const hidden = state.hidden.has(n.id) || (n.if && !has(n.if, totalStars));
      if (hidden) { sprite.setVisible(false); label.setVisible(false); markText.setVisible(false); zone.body.enable = false; }
      return { ...n, sprite, zone, label, markText, lo, mo };
    });
    this.refreshMarks();

    // Player
    const [sx, sy] = this.spawn;
    const pk = content.player.sprite || 'player';
    this.player = this.physics.add.sprite(sx * T + T / 2, sy * T + T / 2, tex(`${pk}-walk`) ? `${pk}-walk` : 'player', 0);
    this.player.charKey = pk; this.facing = 'down';
    this.playerHead = this.fitChar(this.player, pk);
    { const { w, h } = sizeOf(pk); if (w === 16 && h === 16) this.player.body.setSize(10, 7).setOffset(3, 9); else this.player.body.setSize(10, 6).setOffset((w - 10) / 2, h - 7); }
    this.player.body.setCollideWorldBounds(true);
    this.physics.add.collider(this.player, walls);
    this.physics.world.setBounds(0, 0, W * T, H * T);
    // Open edges: walking off a side with a neighbour (map.edges.left/right/up/down) moves into that map.
    const e = m.edges || {};
    this.physics.world.setBoundsCollision(!e.left, !e.right, !e.up, !e.down);

    // Zoom to fill the screen; small rooms are centred instead of stuck in a corner.
    const cam = this.cameras.main;
    const zoom = Math.max(1.6, Math.min(this.scale.width / (W * T), this.scale.height / (H * T)));
    const vw = this.scale.width / zoom, vh = this.scale.height / zoom;
    const bx = Math.min(0, (W * T - vw) / 2), by = Math.min(0, (H * T - vh) / 2);
    cam.setZoom(zoom).setBounds(bx, by, Math.max(W * T, vw), Math.max(H * T, vh));
    cam.startFollow(this.player, true, 0.15, 0.15);

    this.hint = this.add.text(0, 0, '▼', { fontFamily: 'Courier New', fontSize: '14px', color: '#fff', stroke: '#000', strokeThickness: 3 }).setOrigin(0.5).setDepth(9600).setVisible(false);
    this.tweens.add({ targets: this.hint, alpha: 0.4, yoyo: true, repeat: -1, duration: 450 });
    this.keys = this.input.keyboard.addKeys('W,A,S,D,UP,DOWN,LEFT,RIGHT', false);
    this.exitArmed = false;
    this.hud();
    this.game.events.emit('mapready');
    this.autosave();

    if (m.onEnter) run(this, m.onEnter);
    if (!World.started) { World.started = true; if (content.start.script) run(this, content.start.script); }
  }

  // Size a character so its feet sit at the bottom of its tile. Returns how high above y the head is.
  fitChar(s, key) {
    const { w, h } = sizeOf(key), k = T / 16; // same pixel scale as the tiles
    s.setDisplaySize(w * k, h * k);
    s.setOrigin(0.5, 1 - (T / 2) / s.displayHeight);
    return s.displayHeight - T / 2;
  }

  hud() {
    document.getElementById('hud-title').textContent = `${content.title} · ${this.map.name || ''}`;
    document.getElementById('hud-stars').textContent = `★ ${state.stars.size}/${totalStars}`;
    const obj = (content.objectives || []).find((o) => !has(o.until, totalStars));
    document.getElementById('hud-obj').textContent = obj ? `▸ ${obj.text}` : '';
  }

  // "!" over an NPC shows while their "mark" condition holds (e.g. "!star:wudu" = until that quest is done).
  refreshMarks() {
    for (const n of this.npcs || []) n.markText.setText(n.mark && n.sprite.visible && has(n.mark, totalStars) ? '!' : '');
  }
  afterScript() { this.refreshMarks(); this.hud(); this.autosave(); }
  autosave() { if (this.player) writeSave('auto', snapshot(this.mapId, this.tileOfPlayer())); }

  npcById(id) { return this.npcs.find((n) => n.id === id); }
  target(id) { return id === 'player' ? { sprite: this.player, isPlayer: true } : this.npcById(id); }

  changeMap(map, at) {
    return new Promise((resolve) => { this.game.events.once('mapready', resolve); this.scene.restart({ map, at }); });
  }

  async walk(id, [tx, ty], speed = 220) {
    const t = this.target(id); if (!t) return;
    const s = t.sprite;
    if (t.markText) { t.markText.bob?.stop(); t.markText.bob = null; }
    const go = (prop, to) => new Promise((resolve) => {
      const from = s[prop]; const dist = Math.abs(to - from) / T; if (!dist) return resolve();
      if (prop === 'x') s.setFlipX(to < from);
      this.animate(s, prop === 'x' ? 'side' : to < from ? 'up' : 'down');
      this.tweens.add({
        targets: s, [prop]: to, duration: dist * speed,
        onUpdate: () => { s.setDepth(s.y + T / 2); if (t.isPlayer) s.body.reset(s.x, s.y); else { t.label.setPosition(s.x, s.y - t.lo); t.markText.setPosition(s.x, s.y - t.mo); } },
        onComplete: resolve,
      });
    });
    s.scripted = true;
    await go('x', tx * T + T / 2); await go('y', ty * T + T / 2);
    s.scripted = false; this.stand(s);
    if (!t.isPlayer) {
      t.zone.setPosition(s.x, s.y); t.zone.body.updateFromGameObject(); state.npcPos[id] = [tx, ty];
      t.markText.setPosition(s.x, s.y - t.mo);
      t.markText.bob = this.tweens.add({ targets: t.markText, y: t.markText.y - 4, yoyo: true, repeat: -1, duration: 500 });
    }
  }

  animate(s, dir) { if (s.anims && this.anims.exists(`${s.charKey}-${dir}`)) { s.lastDir = dir; s.play(`${s.charKey}-${dir}`, true); } }
  stand(s) { if (s.anims) { s.stop(); s.setFrame({ down: 0, up: 3, side: 6 }[s.lastDir || 'down']); } }

  face(id, dir) { const s = this.target(id)?.sprite; if (!s) return; s.lastDir = dir === 'up' || dir === 'down' ? dir : 'side'; s.setFlipX(dir === 'left'); this.stand(s); }

  emote(id, icon) {
    const t = this.target(id); if (!t) return;
    const b = this.add.text(t.sprite.x, t.sprite.y - (t.isPlayer ? this.playerHead : t.lo ?? T) - 4, icon, { fontFamily: 'Courier New', fontSize: '18px', color: '#000', backgroundColor: '#fff', padding: { x: 5, y: 1 }, fontStyle: 'bold' })
      .setOrigin(0.5).setDepth(9500).setScale(0);
    this.tweens.add({ targets: b, scale: 1, y: b.y - 8, duration: 180, ease: 'Back.out' });
    return new Promise((r) => setTimeout(() => { b.destroy(); r(); }, 900));
  }

  pan(where) {
    const cam = this.cameras.main;
    return new Promise((resolve) => {
      if (where === 'player') { cam.pan(this.player.x, this.player.y, 500, 'Sine.easeInOut', false, (c, p) => { if (p === 1) { cam.startFollow(this.player, true, 0.15, 0.15); resolve(); } }); return; }
      cam.stopFollow(); cam.pan(where[0] * T + T / 2, where[1] * T + T / 2, 700, 'Sine.easeInOut', false, (c, p) => p === 1 && resolve());
    });
  }

  nearest() {
    let best = null, bd = T * 1.6;
    for (const n of [...this.npcs, ...this.props]) {
      if (!n.sprite.visible || (n.if && !has(n.if, totalStars))) continue;
      const d = Phaser.Math.Distance.Between(this.player.x, this.player.y, n.sprite.x, n.sprite.y);
      if (d < bd) { bd = d; best = n; }
    }
    return best;
  }

  interact() {
    if (state.busy || isOpen()) return;
    const n = this.nearest(); if (!n) return;
    if (!n.zone) { run(this, n.talk, { npc: n.id, name: n.name }); return; } // a prop
    const dx = n.sprite.x - this.player.x; if (Math.abs(dx) > 4) this.player.setFlipX(dx < 0);
    const ddx = this.player.x - n.sprite.x, ddy = this.player.y - n.sprite.y;
    n.sprite.lastDir = Math.abs(ddx) > Math.abs(ddy) ? 'side' : ddy < 0 ? 'up' : 'down'; n.sprite.setFlipX(ddx < 0); this.stand(n.sprite);
    run(this, n.talk || [{ say: ['...'] }], { npc: n.id });
  }

  tileOfPlayer() { return [Math.floor(this.player.x / T), Math.floor((this.player.y + 6) / T)]; }

  update() {
    if (state.busy) { this.hint?.setVisible(false); this.player.body.setVelocity(0, 0); if (!this.player.scripted) this.stand(this.player); return; }
    const k = this.keys, t = touch, v = 140;
    const dx = (k.LEFT.isDown || k.A.isDown || t.left ? -1 : 0) + (k.RIGHT.isDown || k.D.isDown || t.right ? 1 : 0);
    const dy = (k.UP.isDown || k.W.isDown || t.up ? -1 : 0) + (k.DOWN.isDown || k.S.isDown || t.down ? 1 : 0);
    this.player.body.setVelocity(dx * v, dy * v);
    if (dx && dy) this.player.body.velocity.normalize().scale(v);
    if (dx) this.player.setFlipX(dx < 0);
    if (dx || dy) this.animate(this.player, dx ? 'side' : dy < 0 ? 'up' : 'down'); else this.stand(this.player);
    this.player.setDepth(this.player.y + T / 2 - 1); // sort by feet, not the middle
    const near = this.nearest();
    this.hint.setVisible(!!near && !state.busy);
    if (near) this.hint.setPosition(near.sprite.x, near.sprite.y - (near.zone ? near.mo + 2 : T * ((near.h || 1) * 0.9 + 0.2)));

    // Edge transitions: keep the cross-axis position, arrive on the matching edge of the neighbour.
    const e = this.map.edges || {}, p = this.player;
    const dims = (id) => [content.maps[id].layout[0].length, content.maps[id].layout.length];
    const [tx, ty] = [Math.floor(p.x / T), Math.floor(p.y / T)];
    let edge = null;
    if (e.left && p.x < 4) edge = [e.left, (w, h) => [w - 1, Math.min(ty, h - 1)]];
    else if (e.right && p.x > this.W * T - 4) edge = [e.right, (w, h) => [0, Math.min(ty, h - 1)]];
    else if (e.up && p.y < 4) edge = [e.up, (w, h) => [Math.min(tx, w - 1), h - 1]];
    else if (e.down && p.y > this.H * T - 4) edge = [e.down, (w, h) => [Math.min(tx, w - 1), 0]];
    if (edge) { const [to, at] = edge; p.body.setVelocity(0, 0); run(this, [{ goto: to, at: at(...dims(to)), fast: true }]); return; }

    // Doors / exits: only fire after the player has stepped off every exit once (so you don't bounce back on arrival).
    const [px, py] = this.tileOfPlayer();
    const inside = (r) => px >= r.x && px < r.x + (r.w || 1) && py >= r.y && py < r.y + (r.h || 1);
    const exit = this.exits.find(inside);
    if (!exit) this.exitArmed = true;
    else if (this.exitArmed) { this.exitArmed = false; run(this, [{ goto: exit.to, at: exit.at }]); return; }

    // Trigger zones
    for (const ev of this.map.events || []) {
      const key = `ev:${this.mapId}:${ev.id}`;
      if (ev.once !== false && state.flags.has(key)) continue;
      if (ev.if && !has(ev.if, totalStars)) continue;
      if (inside(ev)) { state.flags.add(key); run(this, ev.script); return; }
    }
  }
}

// Input that must survive map changes lives outside the scene.
const touch = { up: false, down: false, left: false, right: false };
const live = () => window.game instanceof Phaser.Game;
const scene = () => (live() ? window.game.scene.getScene('world') : null);
window.addEventListener('keydown', (e) => {
  if ((e.key === ' ' || e.key === 'e' || e.key === 'E' || e.key === 'Enter') && !e.repeat && !isOpen()) { e.preventDefault(); scene()?.interact(); }
});
const pad = document.getElementById('dpad');
if (matchMedia('(pointer: coarse)').matches) pad.hidden = false;
pad.querySelectorAll('button').forEach((b) => {
  const d = b.dataset.dir;
  if (d === 'talk') { b.onclick = () => scene()?.interact(); return; }
  const set = (v) => (e) => { e.preventDefault(); touch[d] = v; };
  b.addEventListener('pointerdown', set(true)); b.addEventListener('pointerup', set(false)); b.addEventListener('pointerleave', set(false));
});

lessons.list = content.knowledge || [];
window.__state = state; // demo/test hook

// ---------- boot: title menu, acts, save slots ----------
let bootData = null;
const menuEl = document.getElementById('menu');
const slotLabel = (slot) => {
  const sv = readSave(slot); if (!sv) return 'Empty';
  const m = content.maps[sv.map]?.name || sv.map;
  return `Act ${sv.act} · ${m} · ★ ${sv.stars.length}/${totalStars} · ${new Date(sv.time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`;
};
function startGame(snap) {
  menuEl.hidden = true;
  if (snap) { applySave(snap); World.started = true; bootData = { map: snap.map, at: snap.at }; } else { bootData = null; }
  if (!live()) {
    window.game = new Phaser.Game({
      type: Phaser.AUTO, parent: 'game', backgroundColor: '#0b0c10', pixelArt: true,
      scale: { mode: Phaser.Scale.RESIZE, width: window.innerWidth, height: window.innerHeight },
      physics: { default: 'arcade', arcade: { debug: false } }, scene: World,
    });
  } else { scene()?.scene.restart(bootData); }
}
function menu(html, bind) { menuEl.innerHTML = `<div class="menu-box">${html}</div>`; menuEl.hidden = false; bind?.(menuEl); }
const acts = [['Act 1', 'Guard Your Tongue', true], ['Act 2', 'Coming soon', false], ['Act 3', 'Coming soon', false]];
function titleScreen() {
  const auto = readSave('auto');
  menu(`<h1>${content.title}</h1><p class="menu-sub">A kampung story about kind words</p>
    ${auto ? '<button class="btn primary" data-a="continue">Continue</button>' : ''}
    <button class="btn ${auto ? '' : 'primary'}" data-a="new">New Game</button>
    <button class="btn" data-a="load">Load Game</button>
    <button class="btn" data-a="sound">Sound: ${isMuted() ? 'Off' : 'On'}</button>
    <p class="menu-foot">Arrow keys / WASD to walk · Space / E to talk · Esc for menu</p>`, (el) => {
    el.querySelector('[data-a=continue]')?.addEventListener('click', () => startGame(readSave('auto')));
    el.querySelector('[data-a=new]').onclick = actSelect;
    el.querySelector('[data-a=load]').onclick = () => loadScreen(titleScreen);
    el.querySelector('[data-a=sound]').onclick = () => { toggleMute(); titleScreen(); };
  });
}
function actSelect() {
  menu(`<h2>Choose an act</h2>${acts.map(([a, n, ok], i) => `<button class="btn act ${ok ? '' : 'locked'}" data-i="${i}" ${ok ? '' : 'disabled'}><b>${a}</b> ${n} ${ok ? '' : '🔒'}</button>`).join('')}
    <button class="btn" data-a="back">Back</button>`, (el) => {
    el.querySelector('[data-i="0"]').onclick = () => { for (const k of ['flags', 'stars', 'hidden']) state[k] = new Set(); state.npcPos = {}; World.started = false; startGame(null); };
    el.querySelector('[data-a=back]').onclick = titleScreen;
  });
}
function loadScreen(back) {
  menu(`<h2>Load game</h2>${['auto', 1, 2, 3].map((sl) => `<button class="btn" data-s="${sl}" ${readSave(sl) ? '' : 'disabled'}><b>${sl === 'auto' ? 'Autosave' : `Slot ${sl}`}</b> ${slotLabel(sl)}</button>`).join('')}
    <button class="btn" data-a="back">Back</button>`, (el) => {
    el.querySelectorAll('[data-s]').forEach((b) => (b.onclick = () => startGame(readSave(b.dataset.s))));
    el.querySelector('[data-a=back]').onclick = back;
  });
}
function pauseMenu() {
  if (!live() || isOpen() || state.busy) return;
  const sc = scene(); sc.scene.pause();
  const resume = () => { menuEl.hidden = true; sc.scene.resume(); };
  menu(`<h2>Paused</h2><button class="btn primary" data-a="resume">Resume</button>
    ${[1, 2, 3].map((sl) => `<button class="btn" data-save="${sl}"><b>Save to slot ${sl}</b> ${slotLabel(sl)}</button>`).join('')}
    <button class="btn" data-a="load">Load game</button><button class="btn" data-a="sound">Sound: ${isMuted() ? 'Off' : 'On'}</button>
    <button class="btn" data-a="title">Title screen</button>`, (el) => {
    el.querySelector('[data-a=resume]').onclick = resume;
    el.querySelectorAll('[data-save]').forEach((b) => (b.onclick = () => { writeSave(b.dataset.save, snapshot(sc.mapId, sc.tileOfPlayer())); sfx('item'); sc.scene.resume(); pauseMenu(); }));
    el.querySelector('[data-a=load]').onclick = () => loadScreen(() => { sc.scene.resume(); pauseMenu(); });
    el.querySelector('[data-a=sound]').onclick = () => { toggleMute(); sc.scene.resume(); pauseMenu(); };
    el.querySelector('[data-a=title]').onclick = () => location.reload();
  });
}
window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') { if (!menuEl.hidden && live() && scene()?.scene.isPaused()) { menuEl.hidden = true; scene().scene.resume(); } else pauseMenu(); }
  if ((e.key === 'm' || e.key === 'M') && !isOpen()) { toggleMute(); document.getElementById('hud-sound').classList.toggle('off', isMuted()); }
});
document.getElementById('hud-menu').onclick = pauseMenu;
document.getElementById('hud-sound').onclick = () => { toggleMute(); document.getElementById('hud-sound').classList.toggle('off', isMuted()); };
document.getElementById('hud-sound').classList.toggle('off', isMuted());
titleScreen();
