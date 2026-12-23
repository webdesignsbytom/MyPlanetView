import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import PricingPhotoBand from '@/components/pricing/PricingPhotoBand';
import PageHero, { HeroPrintsRow } from '@/components/common/PageHero';
import { challengesHeroPictures } from '@/utils/challenges/challengePictures';

// 20 Dec 2026, the user's wish: "a series of 3 images in the layout the same as" the challenges
// pages' top, between the gifts and what every plan includes
describe('PricingPhotoBand', () => {
  it('lays out three prints as the challenges pages’ top does, the middle one drawn last, under two postmarks', () => {
    const { container } = render(<PricingPhotoBand />);
    const band = container.querySelector('[data-pricing-band-prints]');
    expect(band.getAttribute('aria-hidden')).toBe('true');
    expect(band.className).toContain('aspect-[6/5]');
    expect(band.className).toContain('sm:aspect-[5/2]');
    expect(band.className).toContain('justify-self-center');
    // Back to front: the left, the right, then the middle one over them
    const drawn = [...band.querySelectorAll('[data-pricing-band-print]')];
    expect(drawn.map((print) => print.getAttribute('data-pricing-band-print'))).toEqual(['old-town-of-regensburg', 'k-gari-fraser-island', 'las-medulas']);
    expect(drawn[2].className).toContain('sm:left-[33%]');
    // Well down the page: fetched as they near the screen, and only pictures
    for (const img of band.querySelectorAll('img')) {
      expect(img.getAttribute('loading')).toBe('lazy');
      expect(img.getAttribute('alt')).toBe('');
    }
    const marks = [...band.querySelectorAll('[data-pricing-band-postmark]')];
    // Two postmarks ("see the world needs wavy lines", 20 Dec 2026, the user's wish)
    expect(marks.map((mark) => [mark.dataset.pricingBandPostmark, mark.textContent])).toEqual([
      ['world', 'SEE THEWORLD'],
      ['wish', 'WISH YOUWERE HERE'],
    ]);
    expect(marks[1].getAttribute('class')).toContain('postmark-red');
    for (const mark of marks) expect(mark.getAttribute('viewBox')).toBe('0 0 300 200');
    // and each print's country's stamp (22 Dec 2026, the user's wish: "a combination of these
    // country stamps and the little stamps"): Regensburg's Germany, Las Médulas' Spain and K'gari's
    // Australia, the last only where the prints are in a row
    const stamps = [...band.querySelectorAll('[data-pricing-band-stamp]')];
    expect(stamps.map((stamp) => stamp.dataset.pricingBandStamp)).toEqual(['DE', 'ES', 'AU']);
    for (const stamp of stamps) expect(stamp.getAttribute('class')).toContain('stamp-cream-in-dark');
    // Germany's a double rectangle, Spain's its hexagon, so the two differ, both bigger on a phone,
    // Germany's a little higher and further right (23 Dec 2026, the user's wish)
    const [germany, spain] = stamps;
    expect(germany.textContent).toContain('21 SEP 2019');
    expect(germany.querySelectorAll('rect')).toHaveLength(2);
    expect(spain.querySelectorAll('polygon')).toHaveLength(2);
    expect(germany.getAttribute('class').split(/\s+/)).toEqual(expect.arrayContaining(['left-[2%]', 'top-[44%]', 'w-[24%]']));
    expect(spain.getAttribute('class').split(/\s+/)).toEqual(expect.arrayContaining(['right-0', 'w-[30%]']));
    expect(stamps[2].getAttribute('class').split(/\s+/)).toEqual(expect.arrayContaining(['hidden', 'sm:block']));
  });

  it('is the very row a page’s top draws, so the two stay alike', () => {
    const pictures = challengesHeroPictures();
    const { container: row } = render(<HeroPrintsRow name='a' pictures={pictures} />);
    const { container: hero } = render(<PageHero name='a' headingId='t' kicker='K' title='T' pictures={pictures} />);
    const classes = (root) => [...root.querySelectorAll('[data-a-print]')].map((print) => print.className);
    expect(classes(row)).toEqual(classes(hero));
    expect(row.querySelector('[data-a-prints]').className).toBe(hero.querySelector('[data-a-prints]').className);
    // A page's top loads its prints at once
    expect(hero.querySelector('img').hasAttribute('loading')).toBe(false);
  });

  it('draws nothing with fewer than two pictures', () => {
    const { container } = render(<HeroPrintsRow name='a' pictures={challengesHeroPictures().slice(0, 1)} />);
    expect(container.innerHTML).toBe('');
  });
});
