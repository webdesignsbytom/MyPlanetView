import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import CallToAction from '@/components/common/CallToAction';

const show = (props = {}) =>
  render(
    <MemoryRouter>
      <CallToAction headingId='cta-heading' title='Start your map' text='Creating a map is free.' link={{ to: '/sign-up', label: 'Start your map' }} {...props} />
    </MemoryRouter>,
  );

describe('CallToAction', () => {
  it('is a section named by its heading, with its line and its link', () => {
    const { container } = show();
    const section = container.querySelector('section[data-call-to-action]');
    expect(section.getAttribute('aria-labelledby')).toBe('cta-heading');
    expect(container.querySelector('h2#cta-heading').textContent).toBe('Start your map');
    expect(container.querySelector('p').textContent).toBe('Creating a map is free.');
    const link = container.querySelector('a');
    expect(link.getAttribute('href')).toBe('/sign-up');
    expect(link.textContent).toBe('Start your map');
  });

  it('is one box: the card’s own, with no ruled box inside it', () => {
    const { container } = show();
    expect(container.querySelector('section').className).toContain('ticket-edge');
    expect(container.querySelector('[class*="border-double"]')).toBeNull();
  });

  it('takes a quieter second button beside the first', () => {
    const { container } = show({ secondLink: { to: '/pricing', label: 'Compare the plans' } });
    const links = [...container.querySelectorAll('a')];
    expect(links.map((a) => [a.textContent, a.getAttribute('href')])).toEqual([
      ['Start your map', '/sign-up'],
      ['Compare the plans', '/pricing'],
    ]);
    expect(links[0].className).toContain('btn-poster');
    expect(links[1].className).toContain('btn-paper');
    // The two share one cell of the section's grid
    expect(links[0].parentElement).toBe(links[1].parentElement);
  });

  it('has no box of its own where it sits on a card already', () => {
    const { container } = show({ framed: false });
    expect(container.querySelector('section').className).not.toContain('ticket-edge');
    expect(container.querySelector('[class*="border-double"]')).toBeNull();
  });

  // 17 Dec 2026, the FAQ's design: a photo fading in on its left, a compass rose on its right
  it('takes a photo out of its grid and an ornament beside its words, the buttons under them', () => {
    const picture = { key: 'lake', avif: 'lake-640.avif 640w, lake-1200.avif 1200w', webp: 'lake-640.webp 640w, lake-1200.webp 1200w', src: 'lake-1200.webp' };
    const { container } = show({ secondLink: { to: '/pricing', label: 'Compare the plans' }, picture, ornament: <svg data-test-ornament='' /> });
    const section = container.querySelector('section');
    const shown = section.querySelector('picture[data-call-to-action-picture]');
    expect(shown.getAttribute('aria-hidden')).toBe('true');
    // Placed out of the grid, so it takes none of its cells
    expect(shown.className).toContain('absolute');
    expect(shown.querySelector('source').getAttribute('srcset')).toBe(picture.avif);
    const img = shown.querySelector('img');
    expect(img.getAttribute('src')).toBe('lake-1200.webp');
    expect(img.getAttribute('alt')).toBe('');
    expect(img.getAttribute('loading')).toBe('lazy');
    expect(section.className).toContain('isolate');
    // The ornament beside the words from lg, the buttons under the words
    const ornament = section.querySelector('[data-test-ornament]').parentElement;
    expect(ornament.className).toContain('hidden lg:col-start-2');
    expect(section.querySelector('a').parentElement.className).toContain('lg:col-start-1');
  });

  // 19 Dec 2026, the Pricing page's design: the photo on the right, fading leftwards into the card
  it('puts its photo on the right from lg when asked, the words on its left; on the left by default', () => {
    const picture = { key: 'bay', avif: 'bay-640.avif 640w', webp: 'bay-640.webp 640w', src: 'bay-640.webp' };
    const right = show({ picture, pictureAt: 'right' });
    const shown = right.container.querySelector('picture[data-call-to-action-picture="right"]');
    expect(shown.className).toContain('lg:left-auto');
    expect(shown.className).toContain('to_left');
    expect(right.container.querySelector('section').className).toContain('lg:pr-[40%]');
    expect(right.container.querySelector('section').className).not.toContain('lg:pl-[40%]');
    right.unmount();
    const left = show({ picture });
    expect(left.container.querySelector('picture[data-call-to-action-picture="left"]').className).toContain('lg:right-auto');
    expect(left.container.querySelector('section').className).toContain('lg:pl-[40%]');
  });

  // 17 Dec 2026, About's design: the words and button in the middle, mountains on the left and a
  // plane on the right
  it('can keep its words and button in the middle, with art at its left and the ornament at its right', () => {
    const { container } = show({ centred: true, art: <svg data-test-art='' />, ornament: <svg data-test-ornament='' /> });
    const section = container.querySelector('section');
    expect(section.className).toContain('text-center');
    expect(section.className).not.toContain('lg:text-left');
    expect(section.className).toContain('lg:px-[22%]');
    const art = section.querySelector('[data-call-to-action-art]');
    expect(art.getAttribute('aria-hidden')).toBe('true');
    expect(art.className).toContain('absolute');
    expect(art.querySelector('[data-test-art]')).toBeTruthy();
    const ornament = section.querySelector('[data-test-ornament]').parentElement;
    expect(ornament.className).toContain('absolute');
    expect(ornament.className).not.toContain('lg:col-start-2');
    expect(section.querySelector('a').className).not.toMatch(/lg:justify-self|lg:col-start/);
  });

  it('has neither when given none, its button at the right from lg', () => {
    const { container } = show();
    expect(container.querySelector('picture')).toBeNull();
    expect(container.querySelector('section').className).not.toContain('isolate');
    expect(container.querySelector('a').className).toContain('lg:justify-self-end');
  });
});
