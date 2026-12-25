// The postage stamp's redesign (25 Dec 2026, the user: the old ones were "ugly"): a printed field
// in an engraved frame, its value in a corner, the place's name along its foot; a place's most
// famous landmark model on a deep shade picked for it (the travel posters went: "replace all the
// stamps with posters like that"), or the book's drawing as a scene on its book's own field.
import React from 'react';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import PostageStamp from '@/components/scrapbook/art/PostageStamp';
import StampScene from '@/components/scrapbook/art/StampScene';
import { SCRAPBOOK_DESIGNS } from '@/utils/scrapbook/scrapbookDesigns';
import { STAMP_TEXTURES, stampModelFor, stampTextureFor, stampTintFor } from '@/utils/scrapbook/stampModel';
import { SCENE_CAPTIONS, SCENE_NAMES } from '@/utils/scrapbook/stampScenes';

const STYLES = readFileSync(path.resolve(import.meta.dirname, '../../../../../src/styles/scrapbook.css'), 'utf8');

describe('PostageStamp', () => {
  it('prints a place’s most famous model on its own deep shade, never a travel poster', () => {
    const { container } = render(<PostageStamp code='FR' place='France' />);
    const stamp = container.querySelector('[data-postage-stamp]');
    expect(stamp.getAttribute('data-postage-kind')).toBe('model');
    expect(stamp.getAttribute('data-postage-stamp')).toBe('Eiffel Tower');
    expect(stamp.hasAttribute('data-tinted')).toBe(true);
    expect(stamp.style.getPropertyValue('--stamp-field')).toBe(`var(--${stampTintFor('FR')})`);
    expect(stamp.querySelector('source')).toBeNull();
    expect(stamp.querySelectorAll('img')).toHaveLength(1);
    expect(stamp.querySelector('img.scrap-postage-model').getAttribute('src')).toBe(stampModelFor('FR').url);
    expect(stamp.querySelector('img').getAttribute('loading')).toBe('lazy');
    expect(stamp.querySelector('.scrap-postage-name').textContent).toBe('France');
  });

  it('prints the mountains on its shade for a place with no model', () => {
    const { container } = render(<PostageStamp code='ZZ' place='Nowhere' loading='eager' />);
    const stamp = container.querySelector('[data-postage-stamp]');
    expect(stamp.getAttribute('data-postage-stamp')).toBe('');
    expect(stamp.getAttribute('data-postage-kind')).toBe('drawn');
    expect(stamp.hasAttribute('data-tinted')).toBe(true);
    expect(stamp.querySelector('img')).toBeNull();
    expect(stamp.querySelector('[data-stamp-scene="mountains"]')).toBeTruthy();
  });

  it('keeps its tilt beside its shade, and loads its picture eagerly when asked', () => {
    const { container } = render(<PostageStamp code='JP' place='Japan' loading='eager' style={{ '--turn': '3deg' }} />);
    const stamp = container.querySelector('[data-postage-stamp]');
    expect(stamp.style.getPropertyValue('--turn')).toBe('3deg');
    expect(stamp.style.getPropertyValue('--stamp-field')).toBe(`var(--${stampTintFor('JP')})`);
    expect(stamp.querySelector('img').getAttribute('loading')).toBe('eager');
  });

  it('draws the book’s drawing with its value, on the book’s field (no shade of its own)', () => {
    const { container } = render(<PostageStamp doodle='balloon' code='JP' place='Japan' />);
    const stamp = container.querySelector('[data-postage-stamp]');
    expect(stamp.getAttribute('data-postage-kind')).toBe('drawn');
    expect(stamp.hasAttribute('data-tinted')).toBe(false);
    expect(stamp.style.getPropertyValue('--stamp-field')).toBe('');
    expect(stamp.querySelector('img')).toBeNull();
    expect(stamp.querySelector('[data-stamp-scene="balloon"]')).toBeTruthy();
    expect(stamp.querySelector('.scrap-postage-art').hasAttribute('data-scene')).toBe(true);
    expect(stamp.querySelector('.scrap-postage-value').textContent).toBe('25');
  });

  it('is a stamp, not a country’s: a stamp’s words along the book’s stamp’s foot, never the place', () => {
    const words = SCRAPBOOK_DESIGNS.map((design) => {
      const { container, unmount } = render(<PostageStamp doodle={design.postage} code='FR' place='France' />);
      const text = container.querySelector('.scrap-postage-name').textContent;
      unmount();
      return text;
    });
    expect(words).toEqual(SCRAPBOOK_DESIGNS.map((design) => SCENE_CAPTIONS[design.postage]));
    expect(words).not.toContain('France');
    expect(words).toEqual(expect.arrayContaining(['Postage', 'Air mail', 'Par avion']));
  });

  it('sets a long name a size smaller, so it fits whole', () => {
    const { container: long } = render(<PostageStamp code='ME' place='Montenegro' />);
    const { container: short } = render(<PostageStamp code='PE' place='Peru' />);
    expect(long.querySelector('.scrap-postage-name').hasAttribute('data-long')).toBe(true);
    expect(short.querySelector('.scrap-postage-name').hasAttribute('data-long')).toBe(false);
    expect(STYLES).toMatch(/\.scrap-postage-name\[data-long\] \{/);
  });

  it('prints a scene, not a line icon, for every book’s drawing; the mountains for any other name', () => {
    for (const design of SCRAPBOOK_DESIGNS) {
      const { container, unmount } = render(<StampScene name={design.postage} />);
      expect(container.querySelector('svg').getAttribute('data-stamp-scene'), design.id).toBe(design.postage);
      expect(container.querySelector('[data-doodle]')).toBeNull();
      unmount();
    }
    const { container } = render(<StampScene name='nothing' />);
    expect(container.querySelector('svg').getAttribute('data-stamp-scene')).toBe('mountains');
  });

  it('gives each stamp’s sky its own gradient, so two on a page never share one', () => {
    const { container } = render(
      <>
        <PostageStamp doodle='mountains' place='Italy' />
        <PostageStamp doodle='mountains' place='Italy' />
      </>
    );
    const ids = [...container.querySelectorAll('linearGradient')].map((gradient) => gradient.id);
    expect(ids).toHaveLength(2);
    expect(new Set(ids).size).toBe(2);
    const fills = [...container.querySelectorAll('[data-stamp-scene] > rect[fill]')].map((rect) => rect.getAttribute('fill'));
    expect(fills).toEqual(ids.map((id) => `url(#${id})`));
  });

  it('draws each of the decorative scenes as itself, with its own stamp words', () => {
    expect(SCENE_NAMES.length).toBeGreaterThanOrEqual(34);
    for (const name of SCENE_NAMES) {
      const { container, unmount } = render(<PostageStamp doodle={name} place='Italy' />);
      expect(container.querySelector('svg').getAttribute('data-stamp-scene'), name).toBe(name);
      expect(container.querySelector('svg').children.length, name).toBeGreaterThan(2);
      expect(container.querySelector('.scrap-postage-name').textContent, name).toBe(SCENE_CAPTIONS[name]);
      expect(SCENE_CAPTIONS[name], name).not.toBe('');
      unmount();
    }
  });

  it('gives every scene’s gradients and clips ids of their own, each one pointing inside its stamp', () => {
    for (const name of SCENE_NAMES) {
      const { container, unmount } = render(
        <>
          <PostageStamp doodle={name} place='Italy' />
          <PostageStamp doodle={name} place='Italy' />
        </>
      );
      const ids = [...container.querySelectorAll('[id]')].map((node) => node.id);
      expect(new Set(ids).size, name).toBe(ids.length);
      for (const svg of container.querySelectorAll('svg')) {
        const own = new Set([...svg.querySelectorAll('[id]')].map((node) => node.id));
        const refs = [...svg.innerHTML.matchAll(/url\(#([^)]+)\)/g)].map((match) => match[1]);
        for (const ref of refs) expect(own.has(ref), `${name}: ${ref}`).toBe(true);
      }
      unmount();
    }
  });

  it('never draws a line in red: every scene’s lines are its dark tone, its pale one or gold', () => {
    const allowed = new Set(['s-line-0', 's-line-hi', 's-line-gold']);
    for (const name of SCENE_NAMES) {
      const { container, unmount } = render(<StampScene name={name} />);
      for (const node of container.querySelectorAll('[class*="s-line"]')) {
        const classes = node.getAttribute('class').split(' ').filter((one) => one.startsWith('s-line'));
        for (const one of classes) expect(allowed.has(one), `${name}: ${one}`).toBe(true);
      }
      unmount();
    }
  });

  it('prints each stamp with a texture of its own, by its scene or its place', () => {
    const { container } = render(
      <>
        <PostageStamp code='FR' place='France' />
        <PostageStamp doodle='lighthouse' place='Italy' />
        <PostageStamp code='ZZ' place='Nowhere' />
      </>
    );
    const textures = [...container.querySelectorAll('.scrap-postage')].map((stamp) => stamp.getAttribute('data-texture'));
    expect(textures).toEqual([stampTextureFor('FR'), stampTextureFor('lighthouse'), stampTextureFor('ZZ')]);
    for (const texture of textures) expect(STAMP_TEXTURES).toContain(texture);
  });

  it('draws every texture but the default lines in the styles, over the print and over a scene', () => {
    for (const texture of STAMP_TEXTURES.filter((one) => one !== 'lines')) {
      expect(STYLES, texture).toContain(`.scrap-postage[data-texture='${texture}'] {`);
    }
    expect(STYLES).toMatch(/\.scrap-postage-print::before \{[^}]*mask: var\(--stamp-texture\)/);
    expect(STYLES).toMatch(/\.scrap-postage-art\[data-scene\]::after \{[^}]*mask: var\(--stamp-texture\)/);
  });

  it('gives every book’s paper a field of its own', () => {
    for (const design of SCRAPBOOK_DESIGNS) {
      expect(STYLES).toContain(`[data-paper='${design.paper}'] .scrap-postage:not([data-tinted]) {`);
    }
  });

  it('is perforated on all four edges: each hole centred on its tile, the tiles half a tile out', () => {
    const face = STYLES.slice(STYLES.indexOf('.scrap-postage-face {'));
    expect(face).toMatch(/radial-gradient\(circle, #0000/);
    expect(face).toMatch(/calc\(var\(--perf-gap\) \/ -2\) calc\(var\(--perf-gap\) \/ -2\)/);
  });
});
