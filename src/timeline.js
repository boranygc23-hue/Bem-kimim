// Tüm süreler tek yerden: görüntü, ses ve altyazı buradan beslenir.
function buildTimeline(ep) {
  const HOOK = 4, BEAT = 4.5, COUNT = 5, REVEAL = 4, OUTRO = 4;
  const shots = [], cues = []; let t = 0;
  const cue = (c, d, big) => { cues.push({ start: t, end: t + d, tr: c.tr, en: c.en, big }); t += d; };
  const shot = (o, f) => { const start = t; f(); shots.push({ ...o, start, end: t }); };
  shot({ type: 'hook', scene: 'hook' }, () => cue(ep.hook, HOOK));
  ep.clues.forEach((c, i) => shot({ type: 'clue', scene: c.scene, clue: i + 1 }, () => c.beats.forEach(b => cue(b, BEAT))));
  shot({ type: 'countdown' }, () => cue(ep.ask, COUNT, true));
  shot({ type: 'reveal', scene: ep.reveal.scene }, () => {
    cue({ tr: ep.reveal.name, en: `${ep.reveal.nameEn} · ${ep.reveal.years}` }, REVEAL, true);
    cue(ep.outro, OUTRO);
  });
  return { shots, cues, duration: t };
}
if (typeof module !== 'undefined') module.exports = { buildTimeline };
