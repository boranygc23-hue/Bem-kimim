// Tüm süreler tek yerden: görüntü, ses ve altyazı buradan beslenir.
function buildTimeline(ep) {
  const HOOK = 4, BEAT = 4.5, COUNT = 5, REVEAL = 4, OUTRO = 4;
  const shots = [], cues = [], visuals = []; let t = 0;
  const cue = (c, d, big) => { cues.push({ start: t, end: t + d, tr: c.tr, en: c.en, say: c.say, big });
    const vs = c.visuals || []; let a = t; // görseller sürenin payına göre dizilir
    const sum = vs.reduce((x, v) => x + (v.w || 1), 0); for (const v of vs) { const b = a + d * (v.w || 1) / sum; visuals.push({ ...v, start: a, end: b }); a = b; }
    t += d; };
  const shot = (o, f) => { const start = t; f(); shots.push({ ...o, start, end: t }); };
  shot({ type: 'hook' }, () => cue(ep.hook, HOOK));
  ep.clues.forEach((c, i) => shot({ type: 'clue', clue: i + 1 }, () => c.beats.forEach(b => cue(b, BEAT))));
  shot({ type: 'countdown' }, () => cue(ep.ask, COUNT, true));
  shot({ type: 'reveal' }, () => {
    cue({ tr: ep.reveal.name, en: `${ep.reveal.nameEn} · ${ep.reveal.years}`, say: ep.reveal.say, visuals: ep.reveal.visuals }, REVEAL, true);
    cue(ep.outro, OUTRO);
  });
  return { shots, cues, visuals, duration: t };
}
if (typeof module !== 'undefined') module.exports = { buildTimeline };
