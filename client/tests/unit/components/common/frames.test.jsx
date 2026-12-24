import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { render } from '@testing-library/react';
import AppPageShell from '@/components/common/AppPageShell';
import PublicPageLayout from '@/components/common/PublicPageLayout';
import BrandWordmark from '@/components/common/BrandWordmark';
import { LOADING_STAMPS, PASSPORT_STAMPS, drawStamp, INK } from '@/components/common/passportStampArt';
import { renderPage } from '../../pages/renderPage';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { LOCAL_NAMES } from '@/utils/map/countryLocalNames';
import { stampOwnName } from '@/utils/passport/stampOwnName';

// The nav and footer have their own tests: here they're stand-ins
vi.mock('@/components/nav/Navbar', () => ({ default: ({ variant }) => <nav data-test-nav={variant}>Nav</nav> }));
vi.mock('@/components/footer/FooterComponent', () => ({ default: () => <footer data-test-footer>Footer</footer> }));

// The signed-in pages' page, in the atlas look since 3 Dec 2026 (the user's wish: every page but
// the map)
describe('AppPageShell', () => {
  it('is an atlas page: the bar, one main #main-content as a column as wide as asked, the footer', () => {
    renderPage(
      <AppPageShell width='max-w-3xl' mainProps={{ 'aria-labelledby': 'heading', 'aria-busy': 'true' }}>
        <h1 id='heading'>Account</h1>
      </AppPageShell>,
    );
    const mains = document.querySelectorAll('main');
    expect(mains.length).toBe(1);
    expect(mains[0].id).toBe('main-content');
    expect(mains[0].getAttribute('tabindex')).toBe('-1');
    expect(mains[0].getAttribute('aria-labelledby')).toBe('heading');
    expect(mains[0].getAttribute('aria-busy')).toBe('true');
    expect(mains[0].className).toContain('max-w-3xl');
    expect(mains[0].className).not.toContain('max-w-6xl');
    const page = mains[0].closest('[data-site-page]');
    expect(page.className).toContain('atlas-paperwork');
    expect(page.querySelector('[data-site-bar]')).toBeTruthy();
    expect(document.querySelector('[data-test-nav]')).toBeNull();
    expect(page.lastElementChild.hasAttribute('data-test-footer')).toBe(true);
  });
});

// The public pages' and the trip page's page, in the atlas look since 3 Dec 2026 (the user's wish)
describe('PublicPageLayout', () => {
  it('is an atlas page: the site’s bar, one main as a column of cards, then the footer', () => {
    renderPage(
      <PublicPageLayout mainProps={{ 'aria-labelledby': 'h' }}>
        <h1 id='h'>About</h1>
      </PublicPageLayout>,
    );
    expect(document.querySelectorAll('main').length).toBe(1);
    const main = document.getElementById('main-content');
    expect(main.getAttribute('tabindex')).toBe('-1');
    expect(main.getAttribute('aria-labelledby')).toBe('h');
    expect(main.className).toContain('max-w-6xl');
    const page = main.closest('[data-site-page]');
    expect(page.className).toContain('atlas-paperwork');
    expect(page.querySelector('[data-site-bar]')).toBeTruthy();
    expect(document.querySelector('[data-test-nav]')).toBeNull();
    expect(page.lastElementChild.hasAttribute('data-test-footer')).toBe(true);
  });

  it('can leave the footer out', () => {
    renderPage(
      <PublicPageLayout footer={false}>
        <h1>About</h1>
      </PublicPageLayout>,
    );
    expect(document.querySelector('[data-test-footer]')).toBeNull();
  });

  // The FAQ's (17 Dec 2026): as wide as the bucket list's page
  it('takes its column’s width', () => {
    renderPage(
      <PublicPageLayout width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'h' }}>
        <h1 id='h'>FAQ</h1>
      </PublicPageLayout>,
    );
    const main = document.getElementById('main-content');
    expect(main.className).toContain('max-w-[104rem]');
    expect(main.className).not.toContain('max-w-6xl');
  });
});

describe('BrandWordmark', () => {
  it('is a decorative picture with AVIF and WebP at the size asked for', () => {
    const { container, rerender } = render(<BrandWordmark />);
    const img = container.querySelector('img');
    expect(img.getAttribute('alt')).toBe('');
    expect(container.querySelector('picture').className).toContain('w-28');
    const types = [...container.querySelectorAll('source')].map((s) => s.getAttribute('type'));
    expect(types).toEqual(['image/avif', 'image/webp']);
    expect(container.querySelector('source').getAttribute('sizes')).toBe('7rem');
    rerender(<BrandWordmark size='lg' />);
    expect(container.querySelector('picture').className).toContain('w-48');
    expect(container.querySelector('source').getAttribute('sizes')).toBe('12rem');
  });
});

describe('The stamp art', () => {
  it('places and inks each stamp, with a fade and ink of its own when asked', () => {
    const stamp = PASSPORT_STAMPS[0];
    const { container, rerender } = render(<svg>{drawStamp(stamp, 'arc')}</svg>);
    const g = container.querySelector('svg > g');
    expect(g.getAttribute('transform')).toBe(`translate(${stamp.x} ${stamp.y}) rotate(${stamp.rotate})`);
    expect(g.getAttribute('class')).toBe(INK[stamp.ink].fade);
    rerender(<svg>{drawStamp(stamp, 'arc', 'opacity-10', 'deep')}</svg>);
    const faded = container.querySelector('svg > g');
    expect(faded.getAttribute('class')).toBe('opacity-10');
    expect(faded.innerHTML).toContain('stroke-poster-red-deep');
  });

  it('draws every loading stamp’s shape, each country once, in the four inks in turn', () => {
    const countries = LOADING_STAMPS.map((s) => s.country).filter(Boolean);
    expect(new Set(countries).size).toBe(countries.length);
    const { container } = render(<svg>{LOADING_STAMPS.map((s, i) => <React.Fragment key={i}>{drawStamp({ x: 0, y: 0, rotate: 0, ...s }, 'arc')}</React.Fragment>)}</svg>);
    expect(container.querySelectorAll('svg > g').length).toBe(LOADING_STAMPS.length);
    expect(LOADING_STAMPS.every((s) => INK[s.loadingInk])).toBe(true);
    // San Francisco keeps its green
    expect(LOADING_STAMPS.find((s) => s.place === 'SAN FRANCISCO').loadingInk).toBe('green');
  });

  // 16 Dec 2026, the user's wish: "JAPAN • 日本" as Japan's real stamps have it. The loading
  // screen is in the site's first code, so its stamps carry their own names: this compares them
  it('gives every stamp its country, and the country’s own name wherever the passport’s stamps would', () => {
    const codes = LOADING_STAMPS.map((s) => s.code);
    expect(codes.every((code) => COUNTRY_BY_CODE[code])).toBe(true);
    expect(new Set(codes).size).toBe(codes.length);
    for (const s of LOADING_STAMPS) {
      const expected = stampOwnName(s.code, [s.country, s.place, s.word, ...(s.lines || [])]);
      if (!expected) {
        expect(s.own, s.place).toBeUndefined();
        continue;
      }
      // Its first own name as the list has it, or that name's first word where the whole is too long for a stamp
      const [lang, name] = LOCAL_NAMES[s.code][0];
      expect(s.own?.[0], s.place).toBe(lang);
      expect(name === s.own[1] || name.startsWith(`${s.own[1]} `), s.place).toBe(true);
    }
  });

  it('draws the own name after the country, tagged with its language, in the stamp’s capitals', () => {
    const tokyo = LOADING_STAMPS.find((s) => s.place === 'TOKYO');
    const { container, rerender } = render(<svg>{drawStamp(tokyo, 'arc')}</svg>);
    const own = container.querySelector('[data-own-name]');
    expect(own.parentElement.textContent).toBe('JAPAN • 日本');
    expect(own.getAttribute('lang')).toBe('ja');
    // Bold, as the device's own type draws it beside the bold travel face
    expect(own.getAttribute('font-weight')).toBe('bold');
    const athens = LOADING_STAMPS.find((s) => s.place === 'ATHENS');
    rerender(<svg>{drawStamp(athens, 'arc')}</svg>);
    expect(container.querySelector('[data-own-name]').textContent).toBe('ΕΛΛΑΔΑ');
  });

  it('puts the own name in the star’s place on a ring, and over the place on a square', () => {
    const amman = LOADING_STAMPS.find((s) => s.place === 'AMMAN');
    const { container, rerender } = render(<svg>{drawStamp(amman, 'arc')}</svg>);
    expect(container.querySelector('[data-own-name]').parentElement.textContent).toBe('الأردن');
    expect(container.querySelector('[data-own-name]').getAttribute('letter-spacing')).toBe('0');
    expect(container.querySelector('polygon')).toBeNull();
    const nairobi = LOADING_STAMPS.find((s) => s.place === 'NAIROBI');
    rerender(<svg>{drawStamp(nairobi, 'arc')}</svg>);
    expect(container.querySelector('[data-own-name]')).toBeNull();
    expect(container.querySelector('polygon')).not.toBeNull();
    const qatar = LOADING_STAMPS.find((s) => s.place === 'QATAR');
    rerender(<svg>{drawStamp(qatar, 'arc')}</svg>);
    // The kept words (names and dates), drawn after the worn part (24 Dec 2026)
    const [own, place] = container.querySelectorAll('[data-stamp-keep]');
    expect(own.textContent).toBe('قطر');
    expect(place.textContent).toBe('QATAR');
    expect(Number(own.getAttribute('y'))).toBeLessThan(Number(place.getAttribute('y')));
  });

  it('lets the words give way before the own name on a crowded line', () => {
    const zurich = LOADING_STAMPS.find((s) => s.place === 'ZURICH');
    const { container } = render(<svg>{drawStamp(zurich, 'arc')}</svg>);
    const own = container.querySelector('[data-own-name]');
    const line = own.parentElement;
    expect(line.textContent).toBe('SWITZERLAND • SCHWEIZ');
    expect(own.getAttribute('font-size')).toBe('12');
    expect(Number(own.getAttribute('font-size'))).toBeGreaterThan(Number(line.getAttribute('font-size')));
  });
});
