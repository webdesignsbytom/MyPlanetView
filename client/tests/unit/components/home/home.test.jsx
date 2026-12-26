import React from 'react';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it, vi } from 'vitest';
import HomeHero from '@/components/home/HomeHero';
import HomeView from '@/components/home/HomeView';
import { MAP_PAGE_URL, SIGN_UP_PAGE_URL, ABOUT_PAGE_URL } from '@/utils/constants/routes';
import { homeHero, homeHeroTickets } from '@/utils/data/homeData';
import { onlyMain, renderPage, signedIn } from '../../pages/renderPage';

// The community count (docs/API.md "Community counts") is asked for after the first render:
// none here, so the page tries no network
vi.mock('@/api/communityApi', () => ({ getCommunityCounts: () => Promise.resolve({ countriesColouredIn: null }) }));
// The founding members' offer over the plans (components/home/HomePlans.jsx), asked after the first
// render: none here
vi.mock('@/api/plansApi', () => ({ getFoundingOffer: () => Promise.resolve({ founding: null }) }));

// The home page's top since 24 Dec 2026 (the user's pick from the hero lab)
describe('HomeHero', () => {
  it('says what the site is: the h1 in capitals with its last part under it, the swash and the tag line', () => {
    const { container } = renderPage(<HomeHero />);
    const h1 = container.querySelector('h1');
    expect(h1.id).toBe('home-heading');
    expect(h1.textContent).toBe('Your travel photo album on your own world map');
    expect([...h1.children].map((part) => part.textContent)).toEqual(['Your travel photo album', 'on your own world map']);
    expect(container.querySelector('[data-home-tagline]').textContent).toBe('Picture your travel.');
    expect(homeHero.tagline).toBe('Picture your travel.');
    // On the navy in both modes
    expect(container.querySelector('[data-home-hero]').className).toMatch(/\batlas-band\b/);
  });

  it('puts what the site does on three navy tickets, each its word on the stub', () => {
    const { container } = renderPage(<HomeHero />);
    const tickets = [...container.querySelectorAll('[data-home-ticket]')];
    expect(tickets.map((ticket) => ticket.getAttribute('data-home-ticket'))).toEqual(['sort', 'share', 'free']);
    tickets.forEach((ticket, i) => {
      const { stub, line, small } = homeHeroTickets[i];
      expect(ticket.tagName).toBe('LI');
      const stubWord = ticket.firstElementChild;
      expect(stubWord.textContent).toBe(stub);
      expect(stubWord.getAttribute('aria-hidden')).toBe('true');
      expect(ticket.textContent).toBe(`${stub}${line}, ${small}`);
      // The site's navy, never a burgundy stub (24 Dec 2026, the user's word: "dont like the red")
      expect(ticket.className).toMatch(/from-\(--atlas-raised\)/);
      expect(ticket.innerHTML).not.toMatch(/atlas-red/);
    });
  });

  it("sets the tickets' words one size smaller on a phone, back to normal from a tablet up", () => {
    const { container } = renderPage(<HomeHero />);
    // 26 Dec 2026, the user's wish: all the tickets' text a size smaller on phones
    container.querySelectorAll('[data-home-ticket]').forEach((ticket) => {
      const stubWord = ticket.firstElementChild;
      const [line, small] = stubWord.nextElementSibling.children;
      expect(stubWord.className.split(' ')).toEqual(expect.arrayContaining(['text-sm', 'sm:text-lg']));
      expect(line.className.split(' ')).toEqual(expect.arrayContaining(['text-sm', 'sm:text-base']));
      expect(small.className.split(' ')).toEqual(expect.arrayContaining(['text-[0.625rem]', 'sm:text-2xs']));
    });
  });

  it('starts a map, or opens yours signed in, and shows how it works', () => {
    const { container, unmount } = renderPage(<HomeHero />);
    const links = () => [...container.querySelectorAll('a')].map((link) => [link.textContent, link.getAttribute('href'), link.className.split(' ')[0]]);
    expect(links()).toEqual([
      ['Start Your Free Map', SIGN_UP_PAGE_URL, 'btn-atlas'],
      ['See how it works', ABOUT_PAGE_URL, 'btn-paper'],
    ]);
    // Both with the plane arrow after their words (24 Dec 2026, the user's wish)
    for (const link of container.querySelectorAll('a')) expect(link.lastElementChild.getAttribute('data-plane-arrow')).toBe('right');
    // 25 Dec 2026, the user's wish: on a phone centred, their words starting at one place and their
    // planes in line: one padding for the two, the words at the start, the plane in its own column
    const group = container.querySelector('[data-home-buttons]');
    expect(group.className.split(' ')).toEqual(expect.arrayContaining(['w-full', 'max-w-md', 'justify-center', 'sm:grid-flow-col', 'sm:justify-start']));
    for (const link of container.querySelectorAll('a')) {
      expect(link.className.split(' ')).toEqual(expect.arrayContaining(['grid-cols-[minmax(0,1fr)_auto]', '[--btn-pad-x:1.75rem]', 'sm:grid-cols-none']));
      expect(link.firstElementChild.className).toBe('justify-self-start sm:justify-self-auto lg:justify-self-start xl:justify-self-auto');
    }
    // 25 Dec 2026, the user's report, "on this size screen there are no plane icons on hte buttons":
    // from lg to xl stacked again as on a phone (side by side they didn't fit beside the photo spread),
    // side by side from xl; and the plane never squeezed narrower than its own size
    expect(group.className.split(' ')).toEqual(expect.arrayContaining(['lg:grid-flow-row', 'xl:grid-flow-col']));
    for (const link of container.querySelectorAll('a')) {
      expect(link.className.split(' ')).toEqual(
        expect.arrayContaining(['lg:grid-cols-[minmax(0,1fr)_auto]', 'lg:[--btn-pad-x:1.75rem]', 'xl:grid-cols-none', 'xl:[--btn-pad-x:initial]']),
      );
      expect(link.lastElementChild.getAttribute('class')).toContain('min-w-[1.3em]');
    }
    unmount();
    const again = renderPage(<HomeHero />, { auth: signedIn() });
    expect(again.container.querySelector('.btn-atlas').textContent).toBe('Open Your Travel Map');
    expect(again.container.querySelector('.btn-atlas').getAttribute('href')).toBe(MAP_PAGE_URL);
  });

  it('lays your world map and three travel photos on prints, decorative, the map fetched first', () => {
    const { container } = renderPage(<HomeHero />);
    const spread = container.querySelector('[data-home-spread]');
    expect(spread.getAttribute('aria-hidden')).toBe('true');
    expect([...spread.querySelectorAll('[data-home-photo]')].map((print) => print.getAttribute('data-home-photo'))).toEqual(['world', '392', '604', '764']);
    for (const img of spread.querySelectorAll('img')) expect(img.getAttribute('alt')).toBe('');
    const map = spread.querySelector('[data-home-photo="world"] img');
    expect(map.getAttribute('fetchpriority')).toBe('high');
    expect(spread.querySelector('[data-home-photo="world"] source').getAttribute('type')).toBe('image/avif');
    expect(spread.querySelector('[data-home-photo="392"] img').getAttribute('src')).toMatch(/392\.jpg/);
  });

  it('stamps the photos with four postmarks and five city stamps, each of a place in or by them', () => {
    const { container } = renderPage(<HomeHero />);
    const stamps = [...container.querySelectorAll('[data-home-stamp]')].map((stamp) => stamp.getAttribute('data-home-stamp'));
    expect(stamps).toEqual(['wish', 'name', 'tokyo', 'chiang-mai', 'picture', 'stories', 'cusco', 'hakone', 'kyoto']);
    const text = container.querySelector('[data-home-spread]').textContent;
    for (const city of ['TOKYO', 'KYOTO', 'CUSCO', 'CHIANG MAI', 'HAKONE']) expect(text).toContain(city);
    // 24 Dec 2026, the user's wishes: Hakone's green, Chiang Mai's yellow, the site's name's
    // postmark green; the greens the site's one green, as every other green stamp's (the user: "we
    // have been using the same colour throughout")
    const stamp = (id) => container.querySelector(`[data-home-stamp="${id}"]`);
    expect(stamp('hakone').querySelector('[class*="fill-poster-green"]')).not.toBeNull();
    expect(stamp('chiang-mai').querySelector('[class*="fill-poster-gold-bright"]')).not.toBeNull();
    expect(stamp('name').getAttribute('class').split(' ')).toContain('text-poster-green');
    expect(container.querySelector('[data-home-spread] [class*="sage"]')).toBeNull();
    // Each stamp's words on an arc of its own: no two share an id
    const ids = [...container.querySelectorAll('[data-home-spread] [id]')].map((node) => node.id);
    expect(new Set(ids).size).toBe(ids.length);
  });

  // 25 Dec 2026, the user's pick of Claude's ideas: "A photo beside the title", on a phone, where
  // the photo spread is below the first screen
  it('puts two travel prints beside the title on phones and tablets, each with its city’s stamp', () => {
    const { container } = renderPage(<HomeHero />);
    const prints = [...container.querySelectorAll('[data-home-title-print]')];
    // 25 Dec 2026, the user: "i want the two images you just mocked up", "replace the two images you
    // just added with these two" and "replace the first image with this one": Bangkok at Chinese New
    // Year, then the Iguaçu Falls over its lower corner
    expect(prints.map((print) => print.getAttribute('data-home-title-print'))).toEqual(['bangkok', '076']);
    const classes = (el) => el.getAttribute('class').split(' ');
    for (const print of prints) {
      expect(print.getAttribute('aria-hidden')).toBe('true');
      // None on desktops nor on a screen under 360px
      expect(classes(print)).toEqual(expect.arrayContaining(['absolute', 'lg:hidden', 'max-[22.5rem]:hidden']));
      // Not one of the photo spread's, nor counted with its prints and stamps
      expect(print.closest('[data-home-spread]')).toBeNull();
      expect(print.querySelector('[data-home-photo], [data-home-stamp]')).toBeNull();
      const img = print.querySelector('img');
      expect(img.getAttribute('src')).toMatch(new RegExp(`${print.getAttribute('data-home-title-print')}\\.jpg`));
      expect(img.getAttribute('alt')).toBe('');
      expect(img.getAttribute('loading')).toBe('lazy');
    }
    // Just past the title's set lines (the user: "its covering the text and missing from some
    // sizes where its needed. i think we need it on tablets as well"), as the mock-up placed them
    expect(classes(prints[0])).toEqual(expect.arrayContaining(['left-[15.5rem]', 'top-12', 'w-44', 'rotate-6', 'sm:left-[28rem]', 'sm:top-10', 'sm:w-60']));
    expect(classes(prints[1])).toEqual(expect.arrayContaining(['left-[18rem]', 'top-[8.5rem]', 'w-44', '-rotate-5', 'sm:left-[33rem]', 'sm:w-60']));
    // The falls not on a phone under 390px, where they would be all but off the screen; Bangkok's
    // stamp shows only there, where the falls don't cover it
    expect(classes(prints[1])).toContain('max-[24.375rem]:hidden');
    const stamp = (name) => container.querySelector(`[data-home-title-stamp="${name}"]`);
    expect(prints[0].contains(stamp('bangkok'))).toBe(true);
    expect(classes(stamp('bangkok'))).toContain('min-[24.375rem]:hidden');
    // None on the falls (the user: "remove the stamp over the image")
    expect(prints[1].querySelector('[data-home-title-stamp]')).toBeNull();
    expect(container.querySelectorAll('[data-home-title-stamp]')).toHaveLength(1);
    expect(stamp('bangkok').textContent).toContain('BANGKOK');
    expect(stamp('bangkok').textContent).toContain('THAILAND');
    // A plain city stamp: not the loading screen's, which names its airport
    expect(stamp('bangkok').textContent).not.toMatch(/AIRPORT/);
    expect(stamp('bangkok').querySelector('[class*="fill-poster-orange"]')).not.toBeNull();
    // The title's lines: a word a line on a phone, "Your travel" over "Photo album" on a tablet
    const words = container.querySelector('[data-home-title-words]');
    expect(words.className.split(' ')).toContain('max-sm:w-min');
    expect(words.querySelector('br').getAttribute('class')).toBe('lg:hidden');
  });

  it('draws the faint world behind it all, from its top edge', () => {
    const { container } = renderPage(<HomeHero />);
    const worlds = [...container.querySelectorAll('.home-world')];
    // A few countries coloured in between the land and the edges (25 Dec 2026, the user's wish:
    // "try colouring in a few countries"), in six groups of the map's visited colours (none in
    // lavender since the Dominican Republic went to Italy's coral)
    expect(worlds.map((world) => world.className)).toEqual([
      'home-world home-world-land',
      ...[1, 2, 3, 4, 5, 7].map((group) => `home-world home-world-visit home-world-visit-${group}`),
      'home-world home-world-edges',
    ]);
    for (const world of worlds) expect(world.getAttribute('aria-hidden')).toBe('true');
    // 25 Dec 2026, the user: "The map just gets bunched up at the top of the page. I want it to
    // come down further": bigger on tablets and phones, its middle kept (styles/home.css)
    const css = readFileSync(resolve(import.meta.dirname, '../../../../src/styles/home.css'), 'utf8').replace(/\s+/g, ' ');
    expect(css).toContain('@media (width < 64rem) { [data-home-page] .home-world { inset: 0 auto auto 50%; width: 160%; translate: -50% 0; } }');
    expect(css).toContain('@media (width < 40rem) { [data-home-page] .home-world { width: 250%; } }');
    expect(css).not.toContain('home-world-visit-6');
    for (const group of [1, 2, 3, 4, 5, 7]) {
      expect(css).toContain(`[data-home-page] .home-world-visit-${group} { mask-image: url('../assets/home/world-visit-${group}.svg'); background-color: var(--map-visit-${group}); }`);
    }
    expect(css).toContain('[data-home-page] .home-world-visit { opacity: 0.45; }');
  });
});

describe('HomeView', () => {
  // Everything in the one main: the top, then the sections, then the footer outside it
  it('puts the top first in the one main, then the sections, the footer outside', () => {
    const { container } = renderPage(<HomeView />);
    const { main } = onlyMain(container);
    const hero = main.querySelector('[data-home-hero]');
    expect(main.firstElementChild).toBe(hero);
    expect(hero.nextElementSibling).toBe(main.querySelector('[data-home-sections]'));
    expect(main.contains(container.querySelector('footer'))).toBe(false);
    expect(container.querySelector('[data-home-page]')).toBeTruthy();
    // No globe, no picture behind the words (until 24 Dec 2026)
    expect(container.querySelector('canvas')).toBeNull();
    expect(container.querySelector('[data-hero-picture]')).toBeNull();
    expect(container.querySelector('dialog')).toBeNull();
  });
});
