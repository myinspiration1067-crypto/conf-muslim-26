import Phaser from 'phaser';
import content from '../content/act1.json';
import { say, minigame, askElder, isOpen } from './ui.js';
import './style.css';

const T = 32;            // tile size in px
const W = 30, H = 20;    // map size in tiles

// Legend: # tree, . grass, = path, H house, ~ water, f flowers. Solid: # H ~
function buildMap() {
  const m = Array.from({ length: H }, (_, y) => Array.from({ length: W }, (_, x) => (x === 0 || y === 0 || x === W - 1 || y === H - 1 ? '#' : '.')));
  const rect = (x0, y0, x1, y1, c) => { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) m[y][x] = c; };
  rect(1, 8, W - 2, 8, '=');       // main road
  rect(15, 1, 15, H - 2, '=');     // cross road
  rect(3, 1, 8, 2, 'H');           // masjid / house 1
  rect(19, 9, 24, 10, 'H');        // house 2
  rect(5, 16, 10, 17, 'H');        // house 3
  rect(20, 3, 26, 5, '~');         // pond
  for (const [x, y] of [[2, 11], [3, 12], [11, 4], [26, 14], [27, 15], [12, 13], [18, 16]]) m[y][x] = 'f';
  for (const [x, y] of [[11, 11], [25, 17], [2, 5], [27, 10]]) m[y][x] = '#';
  return m;
}
const MAP = buildMap();
const SOLID = new Set(['#', 'H', '~']);
const COLORS = { '.': 0x5aa469, '=': 0xc9a66b, '#': 0x2d6a4f, H: 0x8d5a3b, '~': 0x3a86c8, f: 0x5aa469 };

// Optional art: drop PNGs in public/assets with these names and they replace the placeholders.
const ART = ['player', 'npc', 'grass', 'path', 'tree', 'house', 'water', 'flower'];
const TILE_ART = { '.': 'grass', '=': 'path', '#': 'tree', H: 'house', '~': 'water', f: 'flower' };

const state = { done: new Set(), busy: false };
const games = content.minigames;
const total = content.npcs.filter((n) => n.minigame).length;

function hud() {
  document.getElementById('hud-title').textContent = `${content.title} · ${content.act}`;
  document.getElementById('hud-stars').textContent = `★ ${state.done.size}/${total}`;
}

class World extends Phaser.Scene {
  constructor() { super('world'); }

  preload() {
    this.load.on('loaderror', () => {}); // missing art is fine, placeholders are drawn instead
    for (const k of ART) this.load.image(k, `assets/${k}.png`);
  }

  create() {
    const has = (k) => this.textures.exists(k);
    const walls = this.physics.add.staticGroup();

    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const c = MAP[y][x], px = x * T + T / 2, py = y * T + T / 2;
      const art = TILE_ART[c];
      if (art && has(art)) this.add.image(px, py, art).setDisplaySize(T, T);
      else {
        this.add.rectangle(px, py, T, T, COLORS[c]);
        if (c === '#') this.add.circle(px, py, T * 0.42, 0x1b4332);
        if (c === 'f') this.add.circle(px, py, 4, 0xffd6e0);
        if (c === 'H') this.add.rectangle(px, py, T - 2, T - 2, 0xa0522d).setStrokeStyle(2, 0x5c3317);
        if (c === '~') this.add.rectangle(px, py + 6, T * 0.6, 2, 0x9ad1f5);
      }
      if (SOLID.has(c)) walls.add(this.add.zone(px, py, T, T));
    }

    // NPCs
    this.npcs = content.npcs.map((n) => {
      const px = n.x * T + T / 2, py = n.y * T + T / 2;
      const body = has('npc') ? this.add.image(px, py, 'npc').setDisplaySize(T, T).setTint(Phaser.Display.Color.HexStringToColor(n.color || '#ffffff').color)
        : this.add.rectangle(px, py, T * 0.7, T * 0.85, Phaser.Display.Color.HexStringToColor(n.color || '#ffffff').color).setStrokeStyle(2, 0x000000);
      walls.add(this.add.zone(px, py, T * 0.8, T * 0.8));
      this.add.text(px, py - T * 0.75, n.name.replace('PLACEHOLDER ', ''), { fontFamily: 'Courier New', fontSize: '11px', color: '#fff', stroke: '#000', strokeThickness: 3 }).setOrigin(0.5);
      const mark = this.add.text(px, py - T * 1.2, n.minigame || n.role === 'elder' ? '!' : '', { fontFamily: 'Courier New', fontSize: '16px', color: '#f4d35e', stroke: '#000', strokeThickness: 3, fontStyle: 'bold' }).setOrigin(0.5);
      this.tweens.add({ targets: mark, y: mark.y - 4, yoyo: true, repeat: -1, duration: 500 });
      return { ...n, px, py, body, mark };
    });

    // Player
    const sx = 15 * T + T / 2, sy = 10 * T + T / 2;
    this.player = has('player') ? this.physics.add.image(sx, sy, 'player').setDisplaySize(T * 0.8, T * 0.8)
      : this.add.rectangle(sx, sy, T * 0.6, T * 0.75, 0xf4d35e).setStrokeStyle(2, 0x000000);
    if (!has('player')) this.physics.add.existing(this.player);
    this.player.body.setCollideWorldBounds(true);
    this.physics.add.collider(this.player, walls);
    this.physics.world.setBounds(0, 0, W * T, H * T);

    this.cameras.main.setBounds(0, 0, W * T, H * T).startFollow(this.player, true, 0.15, 0.15).setZoom(1.6);
    this.keys = this.input.keyboard.addKeys('W,A,S,D,UP,DOWN,LEFT,RIGHT,SPACE,E', false);
    this.touch = { up: false, down: false, left: false, right: false };
    this.bindDpad();
    window.addEventListener('keydown', (e) => {
      if ((e.key === ' ' || e.key === 'e' || e.key === 'E' || e.key === 'Enter') && !e.repeat && !isOpen()) { e.preventDefault(); this.interact(); }
    });

    hud();
    this.run(() => say(content.player.name, content.intro));
  }

  bindDpad() {
    const pad = document.getElementById('dpad');
    if (matchMedia('(pointer: coarse)').matches) pad.hidden = false;
    pad.querySelectorAll('button').forEach((b) => {
      const d = b.dataset.dir;
      if (d === 'talk') { b.onclick = () => this.interact(); return; }
      const set = (v) => (e) => { e.preventDefault(); this.touch[d] = v; };
      b.addEventListener('pointerdown', set(true)); b.addEventListener('pointerup', set(false)); b.addEventListener('pointerleave', set(false));
    });
  }

  // Run an overlay flow while freezing movement.
  async run(fn) {
    state.busy = true; this.player.body.setVelocity(0, 0);
    try { await fn(); } finally { state.busy = false; this.input.keyboard.resetKeys(); Object.keys(this.touch).forEach((k) => (this.touch[k] = false)); }
  }

  nearest() {
    let best = null, bd = T * 1.6;
    for (const n of this.npcs) { const d = Phaser.Math.Distance.Between(this.player.x, this.player.y, n.px, n.py); if (d < bd) { bd = d; best = n; } }
    return best;
  }

  interact() {
    if (state.busy || isOpen()) return;
    const n = this.nearest(); if (!n) return;
    this.run(async () => {
      if (n.role === 'elder') {
        if (state.done.size === total) { await say(n.name, content.ending); n.mark.setText(''); return; }
        await say(n.name, n.lines);
        await askElder(n.name);
        return;
      }
      if (n.minigame && !state.done.has(n.minigame)) {
        await say(n.name, n.lines);
        const won = await minigame(games[n.minigame]);
        if (won) {
          state.done.add(n.minigame); n.mark.setText(''); hud();
          await say(n.name, n.after || ['Well done!']);
          if (state.done.size === total) await say(content.player.name, ['I helped everyone! I should go back to Tok Wan.']);
        }
        return;
      }
      await say(n.name, n.after || n.lines);
    });
  }

  update() {
    if (state.busy) return;
    const k = this.keys, t = this.touch, v = 140;
    const dx = (k.LEFT.isDown || k.A.isDown || t.left ? -1 : 0) + (k.RIGHT.isDown || k.D.isDown || t.right ? 1 : 0);
    const dy = (k.UP.isDown || k.W.isDown || t.up ? -1 : 0) + (k.DOWN.isDown || k.S.isDown || t.down ? 1 : 0);
    this.player.body.setVelocity(dx * v, dy * v);
    if (dx && dy) this.player.body.velocity.normalize().scale(v);
  }
}

window.game = new Phaser.Game({
  type: Phaser.AUTO,
  parent: 'game',
  backgroundColor: '#0b0c10',
  pixelArt: true,
  scale: { mode: Phaser.Scale.RESIZE, width: window.innerWidth, height: window.innerHeight },
  physics: { default: 'arcade', arcade: { debug: false } },
  scene: World,
});
