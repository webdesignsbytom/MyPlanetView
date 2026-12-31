import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HouseImportFill from '@/components/plans/HouseImportFill';
import HouseCardTile from '@/components/plans/HouseCardTile';
import { HOUSE_CARDS, houseCardWords } from '@/utils/plans/houseCards';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));

const WORDS = houseCardWords('import', { audience: 'owner' });
const IMPORT = { cardKey: 'import', to: '/import', label: WORDS.label, hook: WORDS.hook, info: WORDS.info, cta: WORDS.cta, ...HOUSE_CARDS.import.importSteps };

// jsdom lays nothing out: the box is given its size, and what overflows is said by the test
// (`overflowing(el)` for a face too short for its words; `hookWide(hook)` while the hook's longest
// word is wider than its room, which its face is then too; `button` the button's width, or a function
// of it, a face's own `width` its room)
function measure({ width, height, overflowing = () => false, hookWide = () => false, button = 100 }) {
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function rect() {
    const size = this.hasAttribute('data-fill-cta') ? { width: typeof button === 'function' ? button(this) : button, height: 36 } : { width, height };
    return { ...size, top: 0, left: 0, right: size.width, bottom: size.height, x: 0, y: 0 };
  });
  vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockImplementation(function clientWidth() {
    return this.hasAttribute('data-fill-face') ? width : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'scrollWidth', 'get').mockImplementation(function scrollWidth() {
    const hook = this.hasAttribute('data-fill-hook') ? this : this.hasAttribute('data-fill-face') ? this.querySelector('[data-fill-hook]') : null;
    return hook && hookWide(hook) ? 999 : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'scrollHeight', 'get').mockImplementation(function scrollHeight() {
    return this.hasAttribute('data-fill-face') && overflowing(this) ? 999 : 0;
  });
}

const show = (props = {}) =>
  render(
    <MemoryRouter>
      <HouseImportFill {...IMPORT} {...props} />
    </MemoryRouter>,
  );
const ad = (container) => container.querySelector('a[data-house-card="import"]');
const settled = (container, layout) => waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe(layout));
const cardNumbers = (link) => [...link.querySelectorAll('[data-import-card]')].map((card) => card.getAttribute('data-import-card'));

afterEach(() => {
  vi.restoreAllMocks();
});

// 31 Dec 2026, the user's wish: each set of adverts in its own look, this one the import page's
describe('HouseImportFill', () => {
  it('fills an upright box as a column: the page’s title, its three step cards, what it promises and the button', async () => {
    measure({ width: 560, height: 760 });
    const { container } = show();
    await settled(container, 'column');
    const link = ad(container);
    expect(link.getAttribute('href')).toBe('/import');
    expect(link.getAttribute('aria-label')).toBe(WORDS.label);
    expect(link.getAttribute('data-house-look')).toBe('import');
    expect(link.className).toContain('size-full');
    expect(link.className).toContain('atlas-band');
    expect(link.style.getPropertyValue('--fill-s')).toBe('1');
    expect(link.querySelector('[data-fill-kicker]').textContent).toBe('My Planet View · Import');
    expect(link.querySelector('[data-fill-hook]').textContent).toBe('Already on Polarsteps?');
    expect(link.querySelector('[data-gold-swash]')).not.toBeNull();
    expect(link.querySelector('[data-fill-info]').textContent).toBe('Bring your trips over, with their photos and stories.');
    expect(cardNumbers(link)).toEqual(['1', '2', '3']);
    expect([...link.querySelectorAll('[data-import-step]')].map((el) => el.textContent)).toEqual(['Step 1', 'Step 2', 'Step 3']);
    expect([...link.querySelectorAll('[data-import-title]')].map((el) => el.textContent)).toEqual(['Your Polarsteps download', 'What to bring', 'On your map']);
    expect([...link.querySelectorAll('[data-import-ticks] > span')].map((el) => el.textContent)).toEqual(['Your trips', 'Their photos', 'Each step’s story']);
    expect(link.querySelector('[data-import-note]').textContent).toBe('It’s read on your device. Polarsteps keeps everything it has.');
    expect(link.querySelector('[data-fill-cta]').textContent).toBe('Bring them over');
    expect(link.querySelector('[data-fill-cta] svg')).not.toBeNull();
    expect(link.getAttribute('data-fill-level')).toBe('0');
    // The cards in the cream set, on the navy ground in both modes
    expect(link.querySelector('[data-import-card]').className).toContain('atlas-tokens-cream');
  });

  it('fills a wide box as a row: the words and button left, the step cards stacked beside them', async () => {
    measure({ width: 980, height: 560 });
    const { container } = show();
    await settled(container, 'row');
    const link = ad(container);
    const [words, cards] = link.querySelectorAll('[data-fill-face]');
    expect(words.getAttribute('data-fill-face')).toBe('words');
    expect(words.querySelector('[data-fill-cta]')).not.toBeNull();
    expect(cards.getAttribute('data-fill-face')).toBe('cards');
    expect(cardNumbers(cards)).toEqual(['1', '2', '3']);
    // The page's name at the left, its line after it
    expect(link.querySelector('[data-fill-kicker]').className).toContain('justify-start');
  });

  it('fills a phone on its side as a strip: the words, what comes over on its own card, the button', async () => {
    measure({ width: 860, height: 300 });
    const { container } = show();
    await settled(container, 'strip');
    const link = ad(container);
    expect(cardNumbers(link)).toEqual(['alone']);
    expect(link.querySelector('[data-import-title]').textContent).toBe('What comes over');
    expect(link.querySelector('[data-import-step]')).toBeNull();
    expect(link.querySelectorAll('[data-import-ticks] > span')).toHaveLength(3);
    expect(link.querySelector('[data-import-note]')).toBeNull();
    expect(link.querySelector('[data-fill-face="stub"] [data-fill-cta]')).not.toBeNull();
  });

  it('fills one list item as a slim one: what comes over ticked, the words, the button', async () => {
    measure({ width: 1198, height: 90 });
    const { container } = show();
    await settled(container, 'slim');
    const link = ad(container);
    expect(cardNumbers(link)).toEqual(['ticks']);
    expect(link.querySelectorAll('[data-import-ticks] > span')).toHaveLength(3);
    expect(link.querySelector('[data-gold-swash]')).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('leaves the least needed parts out first while the words don’t fit: the promise, the page’s name, then the first and last steps', async () => {
    // Too tall while it has the promise, the page's name or more than one card
    measure({ width: 560, height: 760, overflowing: (face) => Boolean(face.querySelector('[data-import-note], [data-fill-kicker], [data-import-card="1"]')) });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe('3'));
    const link = ad(container);
    expect(link.querySelector('[data-import-note]')).toBeNull();
    expect(link.querySelector('[data-fill-kicker]')).toBeNull();
    // What comes over stays, on its own card under its own title
    expect(cardNumbers(link)).toEqual(['alone']);
    expect(link.querySelector('[data-import-title]').textContent).toBe('What comes over');
    expect(link.querySelector('[data-gold-swash]')).not.toBeNull();
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
  });

  it('keeps the hook, what it is and the button where no card fits (a phone’s album card)', async () => {
    measure({ width: 180, height: 280, overflowing: (face) => Boolean(face.querySelector('[data-import-card]')) });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe('5'));
    const link = ad(container);
    expect(link.querySelector('[data-import-card]')).toBeNull();
    expect(link.querySelector('[data-gold-swash]')).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('never leaves out the hook or the button, however short the box', async () => {
    measure({ width: 180, height: 280, overflowing: () => true });
    const { container } = show();
    await waitFor(() => expect(ad(container).querySelector('[data-fill-hook]').getAttribute('data-hook-step')).toBe('4'));
    const link = ad(container);
    expect(link.getAttribute('data-fill-level')).toBe('6');
    expect(link.querySelector('[data-fill-info]')).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('draws the hook a size smaller while its longest word is wider than its room', async () => {
    measure({ width: 180, height: 280, hookWide: (hook) => Number(hook.getAttribute('data-hook-step') ?? 0) < 2 });
    const { container } = show();
    await waitFor(() => expect(ad(container).querySelector('[data-fill-hook]').getAttribute('data-hook-step')).toBe('2'));
    const hook = ad(container).querySelector('[data-fill-hook]');
    expect(hook.style.getPropertyValue('--hook-k')).toBe('0.74');
    // Nothing left out for it
    expect(ad(container).getAttribute('data-fill-level')).toBe('0');
  });

  it('in a strip, leaves the card out before drawing a long hook smaller, as the card’s room is the words’', async () => {
    measure({ width: 640, height: 220, hookWide: (hook) => Boolean(hook.closest('a').querySelector('[data-fill-picture]')) });
    const { container } = show();
    await waitFor(() => expect(ad(container).querySelector('[data-import-card]')).toBeNull());
    expect(ad(container).querySelector('[data-fill-hook]').hasAttribute('data-hook-step')).toBe(false);
  });

  it('takes the tight fit when the button is wider than its room, tighter still if it still is', async () => {
    measure({ width: 150, height: 280, button: (cta) => (cta.closest('a').hasAttribute('data-fill-tight') ? 140 : 170) });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-tight')).toBe('1'));
    vi.restoreAllMocks();
    measure({ width: 150, height: 280, button: 170 });
    const tighter = show();
    await waitFor(() => expect(ad(tighter.container).getAttribute('data-fill-tight')).toBe('2'));
    // Never past the tightest
    expect(ad(tighter.container).getAttribute('data-fill-level')).toBe('0');
  });

  it('is one link: pressed, it tells analytics only which card, and calls onOpen', async () => {
    measure({ width: 560, height: 760 });
    const onOpen = vi.fn();
    const { container } = show({ onOpen });
    await settled(container, 'column');
    expect(container.querySelectorAll('a')).toHaveLength(1);
    fireEvent.click(ad(container));
    expect(trackHouseCardChosen).toHaveBeenCalledWith('import');
    expect(onOpen).toHaveBeenCalled();
  });

  it('is what HouseCardTile draws for the import card filling a box; not filling, the navy banner', async () => {
    measure({ width: 560, height: 760 });
    const filled = render(
      <MemoryRouter>
        <HouseCardTile cardKey='import' href='/import?map=demo' fill />
      </MemoryRouter>,
    );
    await waitFor(() => expect(ad(filled.container).getAttribute('data-house-look')).toBe('import'));
    expect(ad(filled.container).getAttribute('href')).toBe('/import?map=demo');
    const banner = render(
      <MemoryRouter>
        <HouseCardTile cardKey='import' href='/import' />
      </MemoryRouter>,
    );
    expect(ad(banner.container).hasAttribute('data-house-look')).toBe(false);
    expect(ad(banner.container).querySelector('[data-house-picture]')).not.toBeNull();
  });
});
