import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import CallToAction, { CTA_KICKER } from '@/components/common/CallToAction';

const show = (props = {}) =>
  render(
    <MemoryRouter>
      <CallToAction headingId='cta-heading' title='Start your map' text='Creating a map is free.' link={{ to: '/sign-up', label: 'Start your map' }} {...props} />
    </MemoryRouter>,
  );

// 20 Dec 2026, the user's wish: every page's banner back to the map is one ticket, the Pricing
// page's "photo on the right" in the style of About's "Choose your travel class", with a photo of a map
describe('CallToAction', () => {
  it('is a section named by its heading, with its kicker, its line and its link', () => {
    const { container } = show();
    const section = container.querySelector('section[data-call-to-action]');
    expect(section.getAttribute('aria-labelledby')).toBe('cta-heading');
    expect(container.querySelector('h2#cta-heading').textContent).toBe('Start your map');
    expect(container.querySelector('[data-cta-kicker]').textContent).toBe(CTA_KICKER);
    expect(container.querySelector('[data-cta-text]').textContent).toBe('Creating a map is free.');
    const link = container.querySelector('a');
    expect(link.getAttribute('href')).toBe('/sign-up');
    expect(link.textContent).toBe('Start your map');
    // The site's main button, its arrow decoration
    expect(link.className).toContain('btn-atlas');
    expect(link.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
  });

  it('takes a kicker of its own', () => {
    const { container } = show({ kicker: 'Plans and prices' });
    expect(container.querySelector('[data-cta-kicker]').textContent).toBe('Plans and prices');
  });

  it('is a ticket: a dashed line under the title across to the photo’s perforation, punched at both ends', () => {
    const { container } = show();
    const section = container.querySelector('section');
    expect(section.classList.contains('stub-ticket')).toBe(true);
    expect(section.className).toContain('overflow-hidden');
    const across = section.querySelector('[data-call-to-action-line="across"]');
    expect(across.getAttribute('aria-hidden')).toBe('true');
    expect(across.className).toContain('border-dashed');
    // After the title, before the words
    expect(across.previousElementSibling.querySelector('#cta-heading')).not.toBeNull();
    expect(across.nextElementSibling.querySelector('[data-cta-text]')).not.toBeNull();
    const down = section.querySelector('[data-call-to-action-line="down"]');
    expect(down.getAttribute('aria-hidden')).toBe('true');
    expect(down.className).toContain('lg:border-l-2');
    // On a phone the photo comes first, across the top
    expect(down.className).toContain('order-first');
    expect(down.querySelectorAll('.atlas-navy')).toHaveLength(2);
    expect(section.querySelector('[data-barcode]').getAttribute('aria-hidden')).toBe('true');
  });

  // 21 Dec 2026, the user's report: "these images are supposed to have the dashed line going over them"
  it('draws its dashed line again over the photo, under the punched notches', () => {
    const { container } = show();
    const section = container.querySelector('section');
    const line = section.lastElementChild;
    expect(line.matches('span[data-ticket-line].stub-ticket-line')).toBe(true);
    expect(line.getAttribute('aria-hidden')).toBe('true');
    // After the photo's part, so painted over it
    expect(line.previousElementSibling.matches('[data-call-to-action-line="down"]')).toBe(true);
    for (const notch of section.querySelectorAll('[data-call-to-action-line="down"] .atlas-navy')) expect(notch.className).toContain('z-[2]');
  });

  it('has the site’s own world map on its right unless given another photo, only decoration', () => {
    const { container } = show();
    const photo = container.querySelector('[data-call-to-action-photo]');
    expect(photo.dataset.callToActionPhoto).toBe('world-map');
    expect(photo.closest('[aria-hidden="true"]')).not.toBeNull();
    expect(photo.querySelector('source').getAttribute('srcset')).toMatch(/world-map-960\.avif 960w, .*world-map-1600\.avif 1600w$/);
    const img = photo.querySelector('img');
    expect(img.getAttribute('src')).toMatch(/world-map-1600\.webp$/);
    expect(img.getAttribute('alt')).toBe('');
    expect(img.getAttribute('loading')).toBe('lazy');
    // A part narrower than the map keeps its middle, Europe and Africa
    expect(img.style.objectPosition).toBe('50% 50%');
  });

  it('shows the photo it’s given', () => {
    const picture = { key: 'bay', avif: 'bay-640.avif 640w', webp: 'bay-640.webp 640w', src: 'bay-640.webp' };
    const { container } = show({ picture });
    const photo = container.querySelector('[data-call-to-action-photo="bay"]');
    expect(photo.querySelector('img').getAttribute('src')).toBe('bay-640.webp');
    expect(photo.querySelector('img').style.objectPosition).toBe('');
  });

  // 24 Dec 2026, the user's wish for the home page's "Your map is free": no empty space below the buttons
  it('can crop its photo to the words’ height, and keeps the photo’s own height otherwise', () => {
    const picture = { key: 'bay', avif: 'bay-640.avif 640w', webp: 'bay-640.webp 640w', src: 'bay-640.webp' };
    const fits = show({ picture, photoFitsWords: true }).container.querySelector('[data-call-to-action-photo="bay"]');
    expect(fits.getAttribute('data-photo-fits')).toBe('true');
    expect(fits.getAttribute('class')).toContain('lg:relative');
    expect(fits.querySelector('img').getAttribute('class')).toContain('lg:absolute lg:inset-0');
    const own = show({ picture }).container.querySelector('[data-call-to-action-photo="bay"]');
    expect(own.hasAttribute('data-photo-fits')).toBe(false);
    expect(own.querySelector('img').getAttribute('class')).not.toContain('lg:absolute');
  });

  // 26 Dec 2026, the user's wish on the home page's "Your map is free": its celebration "bigger so
  // we have less empty black space"
  it('from lg, zooms its cropped photo in on the part it’s told matters, whenever that part changes size', () => {
    const picture = { key: 'bay', avif: 'bay-640.avif 640w', webp: 'bay-640.webp 640w', src: 'bay-640.webp' };
    const photoFocus = { aspect: 1.5, x: 0.3, y: 0.3, width: 0.5, height: 0.4 };
    const observed = [];
    let wide = true;
    const realMatchMedia = window.matchMedia;
    vi.stubGlobal(
      'ResizeObserver',
      class {
        constructor(draw) {
          this.draw = draw;
        }
        observe(el) {
          observed.push([el, this.draw]);
          this.draw();
        }
        disconnect() {}
      },
    );
    window.matchMedia = () => ({
      get matches() {
        return wide;
      },
    });
    try {
      const part = show({ picture, photoFitsWords: true, photoFocus }).container.querySelector('[data-call-to-action-photo="bay"]');
      const img = part.querySelector('img');
      // Drawn over its own part only, clipped there
      expect(part.getAttribute('class')).toContain('lg:overflow-hidden');
      const [[el, draw]] = observed;
      expect(el).toBe(part);
      Object.defineProperties(part, { clientWidth: { value: 600, configurable: true }, clientHeight: { value: 400, configurable: true } });
      draw();
      expect([img.style.width, img.style.height, img.style.left, img.style.top, img.style.maxWidth]).toEqual(['960px', '640px', '-228px', '-120px', 'none']);
      expect(img.hasAttribute('data-photo-focused')).toBe(true);
      // Below lg, the photo as before
      wide = false;
      draw();
      expect([img.style.width, img.style.left, img.style.maxWidth]).toEqual(['', '', '']);
      expect(img.hasAttribute('data-photo-focused')).toBe(false);
      // Only for a photo cropped to the words
      show({ picture, photoFocus });
      expect(observed).toHaveLength(1);
    } finally {
      vi.unstubAllGlobals();
      window.matchMedia = realMatchMedia;
    }
  });

  it('takes a quieter second button beside the first', () => {
    const { container } = show({ secondLink: { to: '/pricing', label: 'Compare the plans' } });
    const links = [...container.querySelectorAll('a')];
    expect(links.map((a) => [a.textContent, a.getAttribute('href')])).toEqual([
      ['Start your map', '/sign-up'],
      ['Compare the plans', '/pricing'],
    ]);
    expect(links[0].className).toContain('btn-atlas');
    expect(links[1].className).toContain('btn-paper');
    // The two share one cell
    expect(links[0].parentElement).toBe(links[1].parentElement);
    expect(links[0].parentElement.hasAttribute('data-cta-buttons')).toBe(true);
  });

  // 25 Dec 2026, the user: "i need these buttons to fit on one line, start by moving the barcode
  // into the top part", then "the buttons might have to be in two rows"
  it('puts its barcode at the top beside the title, and keeps each button’s words to one line', () => {
    const { container } = show({ secondLink: { to: '/pricing', label: 'Compare plans' } });
    const barcode = container.querySelector('[data-barcode]');
    // In the top part with the kicker and title, at its right, none on a phone
    expect(barcode.parentElement.contains(container.querySelector('#cta-heading'))).toBe(true);
    expect(barcode.previousElementSibling.contains(container.querySelector('[data-cta-kicker]'))).toBe(true);
    expect(barcode.parentElement.className.split(' ')).toEqual(expect.arrayContaining(['grid-cols-[minmax(0,1fr)_auto]', 'items-start']));
    expect(barcode.className.split(' ')).toEqual(expect.arrayContaining(['hidden', 'sm:block']));
    // Nothing beside the buttons now
    const buttons = container.querySelector('[data-cta-buttons]');
    expect(buttons.parentElement.querySelector('[data-barcode]')).toBeNull();
    // Side by side where two fit, else stacked; the words on one line from sm
    expect(buttons.className.split(' ')).toEqual(expect.arrayContaining(['sm:w-full', 'sm:grid-cols-[repeat(auto-fit,minmax(15.25rem,max-content))]']));
    for (const link of buttons.querySelectorAll('a')) expect(link.className).toContain('sm:whitespace-nowrap');
  });

  it('starts both buttons’ words at one point, their arrows at the right, with one padding', () => {
    const { container } = show({ secondLink: { to: '/pricing', label: 'Compare plans' } });
    for (const link of container.querySelectorAll('a')) {
      expect(link.className).toContain('justify-between');
      expect(link.className).toContain('[--btn-pad-x:1.75rem]');
      expect(link.lastElementChild.tagName.toLowerCase()).toBe('svg');
    }
  });

  it('names a link by where it goes when told', () => {
    const { container } = show({ link: { to: '/map', label: 'Open your map', description: 'your map' } });
    expect(container.querySelector('a').getAttribute('aria-label')).toBe('Go to your map');
  });

  it('marks itself by the name it’s given (About’s banner to the plans)', () => {
    const { container } = show({ name: 'about-plans' });
    const section = container.querySelector('section');
    expect(section.hasAttribute('data-about-plans')).toBe(true);
    expect(section.hasAttribute('data-call-to-action')).toBe(false);
    expect(section.querySelector('[data-about-plans-line="across"]')).not.toBeNull();
    expect(section.querySelector('[data-about-plans-photo]')).not.toBeNull();
  });
});
