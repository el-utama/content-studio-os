"""Generate deterministic GSAP seeks for HyperFrames."""
import json
from .timeline import Segment


def animation_js(segments: list[Segment]) -> str:
    data = [{"i": s.index, "start": s.start, "end": s.end, "cues": s.cues}
            for s in segments]
    return """const segments = %s;
const tl = gsap.timeline({paused: true});
for (const scene of segments) {
  const selector = '#scene-' + scene.i;
  tl.set(selector, {visibility: 'visible'}, scene.start);
  const words = document.querySelectorAll(selector + ' .headline-word');
  const stagger = Math.min(0.045, 0.65 / Math.max(words.length, 1));
  words.forEach((word, n) => {
    if (scene.cues.length) {
      tl.set(word, {opacity: 1, y: 0}, scene.start);
      const text = word.querySelector('text');
      const original = text.getAttribute('fill');
      const accent = scene.i %% 4 === 3 ? '#FF9C70' : '#A53A21';
      const highlight = original === accent ? (scene.i %% 4 === 3 ? '#F3EFE6' : '#191916') : accent;
      const [a, b] = scene.cues[n];
      tl.to(text, {fill: highlight, duration: 0.01}, scene.start + a);
      tl.to(text, {fill: original, duration: 0.01}, scene.start + b);
    } else {
      tl.fromTo(word, {opacity: 0, y: 24},
        {opacity: 1, y: 0, duration: 0.32, ease: 'power2.out'}, scene.start + 0.08 + n * stagger);
    }
  });
  tl.fromTo(selector + ' .scene-body', {opacity: 0},
    {opacity: 1, duration: 0.35}, scene.start + 0.8);
  tl.fromTo(selector + ' .scene-illustration', {opacity: 0, y: 30},
    {opacity: 1, y: 0, duration: 0.55, ease: 'power2.out'}, scene.start + 0.95);
  const art = document.querySelector(selector + ' .scene-illustration');
  const strokes = art.querySelectorAll('.art-strokes path, .art-strokes rect, .art-strokes circle');
  strokes.forEach((shape, n) => {
    const length = shape.getTotalLength() + 1;
    const span = scene.end - scene.start;
    const offset = Math.min(1.1 + n * 0.06, span - 0.55);
    tl.fromTo(shape, {strokeDasharray: length, strokeDashoffset: length},
      {strokeDashoffset: 0, duration: 0.5, ease: 'power1.out'}, scene.start + offset);
  });
  if (scene.i < segments.length - 1) {
    tl.set(selector, {visibility: 'hidden'}, scene.end);
  }
}
tl.to({}, {duration: segments[segments.length - 1].end}, 0);
window.__timelines = window.__timelines || {};
window.__timelines.root = tl;
""" % json.dumps(data, separators=(",", ":"))
