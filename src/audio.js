// All sound is generated live with WebAudio: no audio files.
// - voice(name, ch): Sims-style babble, one blip per syllable, pitch per character
// - sfx(name): item / clue / alert / good / bad / win / step
// - music(): a gentle looping kampung tune (pentatonic), starts after the first key or tap
let ctx = null, master = null, musicGain = null, muted = localStorage.getItem('cm26.muted') === '1', musicOn = false;
const ac = () => {
  if (!ctx) {
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    master = ctx.createGain(); master.gain.value = muted ? 0 : 0.6; master.connect(ctx.destination);
    musicGain = ctx.createGain(); musicGain.gain.value = 0.16; musicGain.connect(master);
  }
  if (ctx.state === 'suspended') ctx.resume();
  return ctx;
};
function tone(freq, dur, { type = 'square', vol = 0.15, when = 0, slide = 0, dest } = {}) {
  const c = ac(), t = c.currentTime + when, o = c.createOscillator(), g = c.createGain();
  o.type = type; o.frequency.setValueAtTime(freq, t); if (slide) o.frequency.linearRampToValueAtTime(freq + slide, t + dur);
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  o.connect(g); g.connect(dest || master); o.start(t); o.stop(t + dur + 0.02);
}
// Each speaker gets a stable base pitch + wave from their name.
const VOICES = { Ibu: [330, 'triangle'], Nana: [520, 'triangle'], Danial: [440, 'square'], 'Mak Cik Kiah': [360, 'triangle'], 'Uncle Sharvin': [200, 'square'],
  'Pak Mat': [170, 'sawtooth'], 'Tok Wan': [150, 'triangle'], 'Ustaz Airil': [190, 'square'], Amir: [400, 'square'], Hafiz: [380, 'triangle'], Villager: [240, 'sawtooth'] };
function voiceOf(name) {
  if (VOICES[name]) return VOICES[name];
  let h = 0; for (const ch of name || '') h = (h * 31 + ch.charCodeAt(0)) % 997;
  return [220 + (h % 260), h % 2 ? 'square' : 'triangle'];
}
let syl = 0;
export function voice(name, ch) {
  if (muted || !/[a-z0-9]/i.test(ch)) return;
  if ((syl = (syl + 1) % 3) !== 0) return; // one blip every ~3 letters = babble rhythm
  const [base, type] = voiceOf(name), steps = [0, 2, 4, 7, 9, 12, -3];
  const f = base * Math.pow(2, steps[(ch.charCodeAt(0) * 7) % steps.length] / 12);
  tone(f, 0.07, { type, vol: name ? 0.07 : 0.035, slide: (ch.charCodeAt(0) % 3 - 1) * 30 });
}
export function sfx(name) {
  if (muted) return;
  const S = {
    item: () => [523, 659, 784].forEach((f, i) => tone(f, 0.12, { when: i * 0.07, type: 'square', vol: 0.12 })),
    clue: () => [659, 784, 988, 1319].forEach((f, i) => tone(f, 0.16, { when: i * 0.08, type: 'triangle', vol: 0.18 })),
    alert: () => { tone(880, 0.08, { vol: 0.12 }); tone(1175, 0.12, { when: 0.09, vol: 0.12 }); },
    good: () => tone(784, 0.12, { type: 'triangle', vol: 0.18, slide: 200 }),
    bad: () => tone(196, 0.2, { type: 'sawtooth', vol: 0.12, slide: -60 }),
    win: () => [523, 659, 784, 1047, 784, 1047].forEach((f, i) => tone(f, 0.18, { when: i * 0.11, type: 'square', vol: 0.12 })),
    door: () => tone(300, 0.15, { type: 'triangle', vol: 0.12, slide: -120 }),
  };
  S[name]?.();
}
// Kampung tune: pentatonic melody over a soft bass, ~16s loop, scheduled bar by bar.
const MEL = [0, 2, 4, 7, 4, 2, 4, -1, 7, 9, 7, 4, 2, 4, 0, -1, 4, 7, 9, 12, 9, 7, 4, -1, 2, 4, 2, 0, -3, 0, -1, -1];
const BASS = [0, 0, -5, -5, -3, -3, -5, -5];
export function music() {
  if (musicOn) return; musicOn = true; ac();
  const beat = 0.28; let step = 0;
  const tick = () => {
    if (!muted) {
      const n = MEL[step % MEL.length];
      if (n >= 0) tone(392 * Math.pow(2, n / 12), beat * 0.9, { type: 'triangle', vol: 0.5, dest: musicGain });
      if (step % 4 === 0) tone(98 * Math.pow(2, BASS[(step / 4) % BASS.length] / 12), beat * 3.5, { type: 'sine', vol: 0.9, dest: musicGain });
    }
    step += 1;
  };
  setInterval(tick, beat * 1000);
}
export function toggleMute() {
  muted = !muted; localStorage.setItem('cm26.muted', muted ? '1' : '0');
  if (master) master.gain.value = muted ? 0 : 0.6;
  return muted;
}
export const isMuted = () => muted;
// Browsers only allow sound after a user gesture.
const unlock = () => { ac(); music(); window.removeEventListener('keydown', unlock); window.removeEventListener('pointerdown', unlock); };
window.addEventListener('keydown', unlock); window.addEventListener('pointerdown', unlock);
