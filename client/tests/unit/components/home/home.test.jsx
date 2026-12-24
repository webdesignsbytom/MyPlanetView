import React from 'react';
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

// The home page's top since 24 Dec 2026 (the user's pick from the hero lab, design 32)
describe('HomeHero', () => {
  it('says what the site is: the h1 in capitals with its last part under it, the swash and the tag line', () => {
    const { container } = renderPage(<HomeHero />);
    const h1 = container.querySelector('h1');
    expect(h1.id).toBe('home-heading');
    expect(h1.textContent).toBe('Your travel Photo Album on your own world map');
    expect([...h1.children].map((part) => part.textContent)).toEqual(['Your travel Photo Album', 'on your own world map']);
    expect(container.querySelector('[data-home-tagline]').textContent).toBe('Picture your travel.');
    expect(homeHero.tagline).toBe('Picture your travel.');
    // On the navy leather in both modes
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

  it('starts a map, or opens yours signed in, and shows how it works', () => {
    const { container, unmount } = renderPage(<HomeHero />);
    const links = () => [...container.querySelectorAll('a')].map((link) => [link.textContent, link.getAttribute('href'), link.className.split(' ')[0]]);
    expect(links()).toEqual([
      ['Start Your Free Map', SIGN_UP_PAGE_URL, 'btn-atlas'],
      ['See how it works', ABOUT_PAGE_URL, 'btn-paper'],
    ]);
    // Both with the plane arrow after their words (24 Dec 2026, the user's wish)
    for (const link of container.querySelectorAll('a')) expect(link.lastElementChild.getAttribute('data-plane-arrow')).toBe('right');
    unmount();
    const again = renderPage(<HomeHero />, { auth: signedIn() });
    expect(again.container.querySelector('.btn-atlas').textContent).toBe('Open Your Travel Map');
    expect(again.container.querySelector('.btn-atlas').getAttribute('href')).toBe(MAP_PAGE_URL);
  });

  it('lays your world map and three travel photos on prints, decorative, the map fetched first', () => {
    const { container } = renderPage(<HomeHero />);
    const collage = container.querySelector('[data-home-collage]');
    expect(collage.getAttribute('aria-hidden')).toBe('true');
    expect([...collage.querySelectorAll('[data-home-photo]')].map((print) => print.getAttribute('data-home-photo'))).toEqual(['world', '392', '604', '764']);
    for (const img of collage.querySelectorAll('img')) expect(img.getAttribute('alt')).toBe('');
    const map = collage.querySelector('[data-home-photo="world"] img');
    expect(map.getAttribute('fetchpriority')).toBe('high');
    expect(collage.querySelector('[data-home-photo="world"] source').getAttribute('type')).toBe('image/avif');
    expect(collage.querySelector('[data-home-photo="392"] img').getAttribute('src')).toMatch(/392\.jpg/);
  });

  it('stamps the photos with four postmarks and five city stamps, each of a place in or by them', () => {
    const { container } = renderPage(<HomeHero />);
    const stamps = [...container.querySelectorAll('[data-home-stamp]')].map((stamp) => stamp.getAttribute('data-home-stamp'));
    expect(stamps).toEqual(['wish', 'name', 'tokyo', 'chiang-mai', 'picture', 'stories', 'cusco', 'hakone', 'kyoto']);
    const text = container.querySelector('[data-home-collage]').textContent;
    for (const city of ['TOKYO', 'KYOTO', 'CUSCO', 'CHIANG MAI', 'HAKONE']) expect(text).toContain(city);
    // 24 Dec 2026, the user's wishes: Hakone's green, Chiang Mai's yellow, the site's name's
    // postmark green; the greens the site's one green, as every other green stamp's (the user: "we
    // have been using the same colour throughout")
    const stamp = (id) => container.querySelector(`[data-home-stamp="${id}"]`);
    expect(stamp('hakone').querySelector('[class*="fill-poster-green"]')).not.toBeNull();
    expect(stamp('chiang-mai').querySelector('[class*="fill-poster-gold-bright"]')).not.toBeNull();
    expect(stamp('name').getAttribute('class').split(' ')).toContain('text-poster-green');
    expect(container.querySelector('[data-home-collage] [class*="sage"]')).toBeNull();
    // Each stamp's words on an arc of its own: no two share an id
    const ids = [...container.querySelectorAll('[data-home-collage] [id]')].map((node) => node.id);
    expect(new Set(ids).size).toBe(ids.length);
  });

  it('draws the faint world behind it all, from its top edge', () => {
    const { container } = renderPage(<HomeHero />);
    const worlds = [...container.querySelectorAll('.home-world')];
    expect(worlds.map((world) => world.className)).toEqual(['home-world home-world-land', 'home-world home-world-edges']);
    for (const world of worlds) expect(world.getAttribute('aria-hidden')).toBe('true');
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
