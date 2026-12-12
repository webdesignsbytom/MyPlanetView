// A stand-in 2D canvas for the share card and poster tests (jsdom draws nothing): it keeps
// every call with the fill and stroke styles of the moment, measures text as half the font
// size per character, and draws a Path2D as the shape's own path text. It follows translate,
// rotate, scale, save and restore, so a line of words knows where it lands on the canvas
// (`at`, and `scale`, how much bigger its lettering is drawn: linesDrawn).
import { vi } from 'vitest';

export class FakePath2D {
  constructor(d) {
    this.d = d;
  }
}

const sizeOf = (font) => Number(/(\d+(?:\.\d+)?)px/.exec(font)?.[1] ?? 10);

export function fakeContext(canvas = null) {
  const calls = [];
  const ctx = {
    canvas,
    calls,
    font: '10px sans-serif',
    fillStyle: '',
    strokeStyle: '',
    lineWidth: 1,
    letterSpacing: '0px',
    textAlign: 'start',
    textBaseline: 'alphabetic',
    lineJoin: 'miter',
    lineCap: 'butt',
    globalAlpha: 1,
    shadowColor: '',
    shadowBlur: 0,
    imageSmoothingQuality: 'low',
    measureText: (text) => ({ width: String(text).length * sizeOf(ctx.font) * 0.5 }),
    getImageData: () => ({ data: [0, 0, 0, 255] }),
  };
  // The transform: [a, b, c, d, e, f], as the canvas keeps it, and the saved ones
  let m = [1, 0, 0, 1, 0, 0];
  const saved = [];
  const transforms = {
    save: () => saved.push([...m]),
    restore: () => {
      m = saved.pop() ?? [1, 0, 0, 1, 0, 0];
    },
    translate: (x, y) => {
      m = [m[0], m[1], m[2], m[3], m[4] + m[0] * x + m[2] * y, m[5] + m[1] * x + m[3] * y];
    },
    rotate: (t) => {
      const [cos, sin] = [Math.cos(t), Math.sin(t)];
      m = [m[0] * cos + m[2] * sin, m[1] * cos + m[3] * sin, m[2] * cos - m[0] * sin, m[3] * cos - m[1] * sin, m[4], m[5]];
    },
    scale: (sx, sy = sx) => {
      m = [m[0] * sx, m[1] * sx, m[2] * sy, m[3] * sy, m[4], m[5]];
    },
  };
  const record = (name) => (...args) => {
    const call = { name, args, fillStyle: ctx.fillStyle, strokeStyle: ctx.strokeStyle, font: ctx.font, alpha: ctx.globalAlpha };
    if (name === 'fillText') {
      const [, x, y] = args;
      call.at = [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]];
      call.scale = Math.hypot(m[2], m[3]);
    }
    calls.push(call);
    transforms[name]?.(...args);
  };
  for (const name of ['save', 'restore', 'beginPath', 'rect', 'clip', 'fillRect', 'strokeRect', 'translate', 'rotate', 'scale', 'fill', 'stroke', 'arc', 'fillText', 'strokeText', 'setLineDash', 'drawImage', 'moveTo', 'lineTo', 'closePath', 'quadraticCurveTo', 'ellipse']) {
    ctx[name] = vi.fn(record(name));
  }
  // A gradient records its stops (the postcard's shade)
  ctx.createRadialGradient = vi.fn((...args) => ({ kind: 'radial', args, stops: [], addColorStop(at, colour) { this.stops.push([at, colour]); } }));
  ctx.createLinearGradient = vi.fn((...args) => ({ kind: 'linear', args, stops: [], addColorStop(at, colour) { this.stops.push([at, colour]); } }));
  return ctx;
}

/** The texts drawn, in order. */
export const textsDrawn = (ctx) => ctx.calls.filter((c) => c.name === 'fillText').map((c) => c.args[0]);

/** The fill style each of a place's shapes was filled with. */
export const fillsOf = (ctx, paths) => {
  const wanted = new Set(paths);
  return ctx.calls.filter((c) => c.name === 'fill' && c.args[0] && wanted.has(c.args[0].d)).map((c) => c.fillStyle);
};

/** Each line of words drawn: its text, and its baseline and lettering size on the canvas (the font's px, as transformed). */
export const linesDrawn = (ctx) =>
  ctx.calls.filter((c) => c.name === 'fillText').map((c) => ({ text: c.args[0], y: c.at[1], size: sizeOf(c.font) * c.scale }));

/**
 * The lines of words that reach into a story's clear bands (cardLayout's `clearTop` and
 * `clearBottom`): a line's top taken as its baseline less its lettering's size, its foot as
 * the baseline plus a third of it (the descenders). -> the texts, none when all is clear
 */
export const wordsInBands = (ctx, layout) =>
  linesDrawn(ctx)
    .filter((line) => line.y - line.size < layout.clearTop || line.y + line.size / 3 > layout.height - layout.clearBottom)
    .map((line) => `${line.text} (${Math.round(line.y)})`);
