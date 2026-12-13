// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { END, START, seasIn, withSeaSteps } from '../../../scripts/generate-sea-steps.mjs';

// 13 Dec 2026, the user's wish, after the map panels' scroll freeze: the animated sea changes a
// few times a second (keyframes written by scripts/generate-sea-steps.mjs) and stands still
// while a menu from the menu bar is open (data-sea-paused)
const indexCss = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/index.css'), 'utf8');

describe('the sea’s keyframes in index.css', () => {
  it('are the ones the script writes from the sea colours there', () => {
    expect(withSeaSteps(indexCss).css).toBe(indexCss);
  });

  it('take their steps from every style that sets all three sea colours, the World map’s first', () => {
    const seas = seasIn(indexCss);
    expect(seas[0]).toEqual({ sea: '#1d9dda', mid: '#0056b3', deep: '#042d58' });
    expect(seas.length).toBeGreaterThan(3);
    expect(withSeaSteps(indexCss).steps).toEqual({ rise: 36, deepen: 46, clear: 65 });
  });

  it('are written in the file’s own line endings', () => {
    const crlf = indexCss.replace(/\r?\n/g, '\r\n');
    const written = withSeaSteps(crlf).css;
    expect(written).toBe(crlf);
    expect(written.replace(/\r\n/g, '')).not.toContain('\n');
  });

  it('need the markers', () => {
    expect(() => withSeaSteps(indexCss.replace(START, ''))).toThrow(/markers/);
    expect(() => withSeaSteps(indexCss.replace(END, ''))).toThrow(/markers/);
  });
});

describe('the animate-ocean utility', () => {
  const utility = indexCss.slice(indexCss.indexOf('@utility animate-ocean {'), indexCss.indexOf(START));

  it('runs the two keyframes on its layers', () => {
    expect(utility).toContain('animation: ocean-mid 30s infinite;');
    expect(utility).toContain('animation: ocean-deep 30s infinite;');
  });

  it('holds both layers where they are while data-sea-paused is set', () => {
    expect(utility).toMatch(/&\[data-sea-paused\]::before,\s*&\[data-sea-paused\]::after \{\s*animation-play-state: paused;\s*\}/);
  });
});
