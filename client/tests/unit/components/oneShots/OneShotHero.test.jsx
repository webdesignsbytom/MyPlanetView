// The top of a Life's One Shots dialog (18 Dec 2026, the user's design): the photo across the
// dialog, its name, list and group and whether it's ticked over it, the credit over its foot
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import OneShotHero from '@/components/oneShots/OneShotHero';

const PHOTO = {
  avif: '/orangutan.avif',
  webp: '/orangutan.webp',
  width: 1200,
  height: 900,
  author: 'Eleifert',
  source: 'https://commons.wikimedia.org/wiki/File:Orangutan.jpg',
  licence: 'CC BY-SA 3.0',
  licenceUrl: 'https://creativecommons.org/licenses/by-sa/3.0/',
};

const hero = (props = {}) =>
  render(<OneShotHero titleId='t1' name='Orangutan' kicker='Wildlife · Asia' ticked={false} tickText='Seen' photo={PHOTO} {...props} />).container.querySelector(
    '[data-one-shot-hero]',
  );

describe('OneShotHero', () => {
  it('puts the name, its list and group and “Not yet seen” over the photo, the credit over its foot', () => {
    const box = hero();
    expect(box.className).toContain('aspect-[4/3]');
    const heading = within(box).getByRole('heading', { level: 2, name: 'Orangutan' });
    expect(heading.id).toBe('t1');
    expect(within(box).getByText('Wildlife · Asia').className).toContain('text-(--atlas-gold)');
    const state = box.querySelector('[data-one-shot-not-ticked]');
    expect(state.textContent).toBe('Not yet seen');
    // An empty ring before it, for the eye only
    expect(state.firstElementChild.getAttribute('aria-hidden')).toBe('true');
    expect(state.firstElementChild.className).toContain('rounded-full');
    expect(box.querySelector('[data-one-shot-tick]')).toBeNull();
    // The Commons photo, and its credit
    expect(box.querySelector('picture img').getAttribute('src')).toBe('/orangutan.webp');
    expect(box.textContent).toContain('Photo: Eleifert (opens in a new tab), CC BY-SA 3.0 (opens in a new tab)');
    expect(within(box).getByRole('link', { name: /^Eleifert ?\(opens in a new tab\)$/ }).getAttribute('href')).toBe(PHOTO.source);
    expect(within(box).getByRole('link', { name: /^CC BY-SA 3\.0 ?\(opens in a new tab\)$/ }).getAttribute('href')).toBe(PHOTO.licenceUrl);
  });

  it('says “Not yet done” where it’s given, a journey', () => {
    expect(hero({ notYetText: 'Not yet done' }).querySelector('[data-one-shot-not-ticked]').textContent).toBe('Not yet done');
  });

  // The user's wish: "this horizontal yellow line should be at the bottom of the image not with a gap"
  it('runs a gold line along the photo’s foot', () => {
    const rule = hero().querySelector('[data-one-shot-hero-rule]');
    expect(rule.className.split(' ')).toEqual(expect.arrayContaining(['atlas-rule', 'absolute', 'inset-x-0', 'bottom-0', 'h-px']));
    expect(rule.getAttribute('aria-hidden')).toBe('true');
  });

  // 22 Dec 2026, the user's pick from the design lab: "the seen stamp from 3"
  it('once ticked, stamps when and where in gold over the photo, the line written out for a screen reader', () => {
    const { container } = render(
      <OneShotHero titleId=':r1:' name='Orangutan' kicker='Wildlife · Asia' ticked tickText='Seen: June 2013, in Ireland' stamp={{ top: 'IRELAND', bottom: 'JUN 2013', word: 'Seen' }} photo={PHOTO} />,
    );
    const tick = container.querySelector('[data-one-shot-tick]');
    expect(tick.textContent).toBe('Seen: June 2013, in Ireland');
    expect(tick.className).toContain('sr-only');
    expect(container.querySelector('[data-one-shot-not-ticked]')).toBeNull();
    const stamp = container.querySelector('[data-one-shot-stamp]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.textContent).toBe('IRELANDJUN 2013SEEN');
    // Its word paths named from the title's id, with nothing a link can't hold
    expect(stamp.querySelector('path[id]').id).toBe('r1-stamp-top');
    expect(stamp.querySelector('textPath').getAttribute('href')).toBe('#r1-stamp-top');
    // Not over the photo's box (which clips), so it can hang off its foot
    expect(container.querySelector('[data-one-shot-hero]').contains(stamp)).toBe(false);
    // The credit clear of it
    expect(container.querySelector('[data-one-shot-hero] p.row-start-3').className).toContain('pr-28');
  });

  it('joins the photo bar under the photo, the stamp hanging over its end where there’s room', () => {
    const bar = <div data-test-bar='' />;
    const { container, rerender } = render(
      <OneShotHero titleId='t1' name='Orangutan' kicker='Wildlife · Asia' ticked tickText='Seen' stamp={{ top: '', bottom: '2013', word: 'Seen' }} photo={PHOTO} bar={bar} />,
    );
    const top = container.querySelector('[data-one-shot-top]');
    expect(top.lastElementChild.hasAttribute('data-test-bar')).toBe(true);
    expect(container.querySelector('[data-one-shot-stamp]').className.split(' ')).toEqual(expect.arrayContaining(['bottom-3', 'size-24', 'nophone:-bottom-12', 'nophone:size-32']));
    // No bar (the form open, or a visitor's tick with no photos): on the photo's corner
    rerender(<OneShotHero titleId='t1' name='Orangutan' kicker='Wildlife · Asia' ticked tickText='Seen' stamp={{ top: '', bottom: '2013', word: 'Seen' }} photo={PHOTO} />);
    expect(container.querySelector('[data-one-shot-stamp]').className).not.toContain('-bottom-12');
  });

  it('draws no stamp while not ticked', () => {
    expect(hero({ stamp: { top: 'IRELAND', bottom: '', word: 'Seen' } }).parentElement.querySelector('[data-one-shot-stamp]')).toBeNull();
  });

  it('shows the map’s own photo in the Commons photo’s place, with no credit', () => {
    const box = hero({ ticked: true, ownPhoto: { id: 'p1', displayUrl: '/d1.webp', thumbUrl: '/t1.webp' }, ownAlt: 'Photo 1 of 2: Orangutan', ownCount: 2 });
    expect(screen.getByRole('img', { name: 'Photo 1 of 2: Orangutan' }).getAttribute('src')).toBe('/d1.webp');
    expect(box.getAttribute('data-one-shot-own-photos')).toBe('2');
    expect(box.querySelector('picture')).toBeNull();
    expect(box.textContent).not.toContain('Photo:');
  });

  it('keeps the binoculars where there’s no photo yet, and no credit', () => {
    const box = hero({ photo: null });
    expect(box.querySelector('svg')).toBeTruthy();
    expect(box.textContent).not.toContain('Photo:');
  });
});
