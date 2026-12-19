// Cutscene / event scripting. A script is an array of steps run in order.
// Steps (all optional fields shown):
//   { "say": ["line", ...], "who": "npcId" | "player" | "Any Name" }   dialogue (who defaults to the NPC you talked to)
//   { "minigame": "id" }                 play a minigame from content.minigames
//   { "star": "id" }                     complete a quest (adds a star)
//   { "set": "flag" } / { "unset": "flag" }
//   { "if": "flag", "then": [...], "else": [...] }   flags: any set flag, "allStars", "star:<id>"
//   { "goto": "mapId", "at": [x, y] }    change map (fades automatically)
//   { "move": "npcId" | "player", "to": [x, y], "speed": 220 }   walk (ms per tile), x first then y
//   { "minigame": "id", "then": [...], "else": [...] }   branch on pass / fail (quiz with leaveOnWrong fails on a wrong answer)
//   { "sfx": "item" | "clue" | "alert" | "good" | "bad" | "win" | "door" }
//   conditions: "flag", "!flag", "star:id", "allStars", "a&b", "a|b"
//   { "face": "npcId", "dir": "left" | "right" }
//   { "emote": "npcId" | "player", "icon": "!" }   pop-up bubble over a head
//   { "camera": [x, y] } / { "camera": "player" }   pan the camera
//   { "banner": "Title", "sub": "subtitle" }   big title card
//   { "fade": "out" | "in" }
//   { "wait": 500 }
//   { "hide": "npcId" } / { "show": "npcId" }
//   { "ask": true }                      open "ask the elder" (Nebius) for the current NPC
//   { "shake": 300 }                     camera shake
//   { "cinematic": "id", "say": [...], "who": "npcId", "fx": "shake" | "flash" }   full-screen animated pixel panel with dialogue
//   { "face": "npcId", "dir": "up" | "down" | "left" | "right" }
import { say, minigame, askElder, banner, fade, cinematic } from './ui.js';
import { sfx } from './audio.js';

export const state = { flags: new Set(), stars: new Set(), npcPos: {}, hidden: new Set(), busy: false };
let queue = Promise.resolve();

export function has(flag, total) {
  if (flag.includes('|')) return flag.split('|').some((f) => has(f, total));
  if (flag.includes('&')) return flag.split('&').every((f) => has(f, total));
  if (flag === 'allStars') return state.stars.size >= total;
  if (flag.startsWith('star:')) return state.stars.has(flag.slice(5));
  if (flag.startsWith('!')) return !has(flag.slice(1), total);
  return state.flags.has(flag);
}

// Queue a script; scripts never overlap.
export function run(scene, steps, ctx = {}) {
  queue = queue.then(() => exec(scene, steps, ctx)).catch((e) => { console.error('script error', e); });
  return queue;
}

async function exec(sceneRef, steps, ctx) {
  if (!steps?.length) return;
  state.busy = true;
  const S = () => sceneRef.game.scene.getScene('world'); // survives map changes
  try {
    for (const st of steps) await step(S, st, ctx);
  } finally {
    state.busy = false;
    S().afterScript?.();
  }
}

async function step(S, st, ctx) {
  const sc = S();
  const total = sc.totalStars;
  const nameOf = (id) => (id === 'player' ? sc.content.player.name : sc.npcById(id)?.name ?? (id === ctx.npc ? ctx.name : null) ?? id ?? '');

  if (st.cinematic) return cinematic(sc.content.cinematics[st.cinematic], nameOf(st.who ?? ctx.npc ?? ''), st.say || [], st.fx);
  if (st.say) return say(nameOf(st.who ?? ctx.npc ?? ''), st.say);
  if (st.minigame) {  // optional then/else branch on pass/fail
    const ok = await minigame(sc.content.minigames[st.minigame]);
    for (const s of (ok === false ? st.else : st.then) || []) await step(S, s, ctx);
    return;
  }
  if (st.sfx) { sfx(st.sfx); return; }
  if (st.star) { state.stars.add(st.star); sc.hud(); return; }
  if (st.set) { state.flags.add(st.set); return; }
  if (st.unset) { state.flags.delete(st.unset); return; }
  if (st.if) { const branch = has(st.if, total) ? st.then : st.else; for (const s of branch || []) await step(S, s, ctx); return; }
  if (st.goto) { await fade('out', st.fast ? 160 : undefined); await sc.changeMap(st.goto, st.at); await fade('in', st.fast ? 160 : undefined); return; }
  if (st.move) return sc.walk(st.move, st.to, st.speed);
  if (st.face) return sc.face(st.face, st.dir);
  if (st.emote) return sc.emote(st.emote, st.icon || '!');
  if (st.camera) return sc.pan(st.camera);
  if (st.banner) return banner(st.banner, st.sub);
  if (st.fade) return fade(st.fade);
  if (st.wait) return new Promise((r) => setTimeout(r, st.wait));
  if (st.hide) { state.hidden.add(st.hide); sc.npcById(st.hide)?.sprite.setVisible(false); sc.npcById(st.hide)?.label.setVisible(false); return; }
  if (st.show) { state.hidden.delete(st.show); sc.npcById(st.show)?.sprite.setVisible(true); sc.npcById(st.show)?.label.setVisible(true); return; }
  if (st.ask) return askElder(nameOf(ctx.npc));
  if (st.shake) { sc.cameras.main.shake(st.shake, 0.006); return new Promise((r) => setTimeout(r, st.shake)); }
  console.warn('unknown step', st);
}

// ---------- saves (browser localStorage) ----------
const KEY = (slot) => `cm26.save.${slot}`;
export function snapshot(mapId, at) {
  return { v: 1, act: 1, map: mapId, at, flags: [...state.flags], stars: [...state.stars], npcPos: state.npcPos, hidden: [...state.hidden], time: Date.now() };
}
export function writeSave(slot, snap) { localStorage.setItem(KEY(slot), JSON.stringify(snap)); }
export function readSave(slot) { try { return JSON.parse(localStorage.getItem(KEY(slot))); } catch { return null; } }
export function applySave(snap) {
  state.flags = new Set(snap.flags); state.stars = new Set(snap.stars); state.npcPos = snap.npcPos || {}; state.hidden = new Set(snap.hidden || []); state.busy = false;
}
