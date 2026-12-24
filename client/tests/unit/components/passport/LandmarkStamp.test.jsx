import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import LandmarkStamp from '@/components/passport/LandmarkStamp';
import { STAMP_SHAPES, stampLook } from '@/utils/passport/passportBook';
import { STAMP_GEOMETRY } from '@/utils/passport/stampShapes';

const idWithShape = (shape) => {
  for (let i = 0; i < 500; i++) if (stampLook(`lm-${i}`).shape === shape) return `lm-${i}`;
  throw new Error(`No id found for ${shape}`);
};

const stampOf = (over = {}) => ({
  landmarkId: idWithShape('circle'),
  name: 'Eiffel Tower',
  stampedOn: '2019-04-12',
  isUnesco: false,
  photo: { id: 'p1', thumbUrl: 'https://photos.test/eiffel-thumb.jpg' },
  ...over,
});

const draw = (stamp, countryCode) => render(<LandmarkStamp stamp={stamp} countryCode={countryCode} />).container.querySelector('svg');

describe('LandmarkStamp', () => {
  it('is decorative, in the shape, tilt and ink its landmark’s id gives', () => {
    const stamp = stampOf();
    const { tilt, ink } = stampLook(stamp.landmarkId);
    const svg = draw(stamp);
    expect(svg.getAttribute('aria-hidden')).toBe('true');
    expect(svg.getAttribute('viewBox')).toBe('0 0 200 200');
    expect(svg.getAttribute('class')).toContain(ink);
    expect(svg.style.transform).toBe(`rotate(${tilt}deg)`);
  });

  it.each(STAMP_SHAPES)('draws the %s shape’s borders and photo frame', (shape) => {
    const g = STAMP_GEOMETRY[shape];
    const svg = draw(stampOf({ landmarkId: idWithShape(shape) }));
    expect(svg.getAttribute('viewBox')).toBe(`0 0 ${g.width} ${g.height}`);
    const borders = svg.querySelector('g[fill="none"]').children;
    expect([...borders].map((el) => [el.tagName, el.getAttribute('stroke-width')])).toEqual([
      [g.outer.tag, '5'],
      [g.inner.tag, '1.5'],
    ]);
  });

  it('sets the name on its curve, in capitals, and the date as a rubber stamp prints it', () => {
    const svg = draw(stampOf());
    const [name, date] = svg.querySelectorAll('textPath');
    expect(name.textContent).toBe('EIFFEL TOWER');
    expect(date.textContent).toBe('12 APR 2019');
    // Each runs along its own path in the stamp's defs
    const namePath = svg.querySelector(`path[id="${name.getAttribute('href').slice(1)}"]`);
    expect(namePath.getAttribute('d')).toBe(STAMP_GEOMETRY.circle.name.d);
  });

  // 16 Dec 2026, the user's wish: "a little of the countries alphabet characters" on the stamps
  it('puts the country’s own name after the date, tagged with its language', () => {
    const svg = draw(stampOf(), 'JP');
    const date = svg.querySelectorAll('textPath')[1];
    expect(date.textContent).toBe('12 APR 2019 • 日本');
    const own = date.querySelector('[data-own-name]');
    expect(own.getAttribute('lang')).toBe('ja');
    expect(own.getAttribute('font-size')).toBe('1em');
  });

  it('sets Arabic bigger and unspaced, and Greek in capitals', () => {
    const egypt = draw(stampOf(), 'EG').querySelector('[data-own-name]');
    expect(egypt.textContent).toBe('مصر');
    expect(egypt.getAttribute('font-size')).toBe('1.35em');
    expect(egypt.getAttribute('letter-spacing')).toBe('0');
    expect(draw(stampOf(), 'GR').querySelector('[data-own-name]').textContent).toBe('ΕΛΛΑΔΑ');
  });

  it('has the date alone where the country’s own name is its English one, none is given, or it can’t fit', () => {
    for (const code of ['FR', undefined]) {
      const svg = draw(stampOf(), code);
      expect(svg.querySelectorAll('textPath')[1].textContent).toBe('12 APR 2019');
      expect(svg.querySelector('[data-own-name]')).toBeNull();
    }
    // The UAE's whole name is too long for a round stamp's curve: the date keeps its size
    const uae = draw(stampOf(), 'AE');
    expect(uae.querySelector('[data-own-name]')).toBeNull();
    expect(uae.querySelectorAll('textPath')[1].parentElement.getAttribute('font-size')).toBe('11');
  });

  it('sets the own name alone where the stamp has no date', () => {
    const svg = draw(stampOf({ stampedOn: null }), 'JP');
    expect([...svg.querySelectorAll('textPath')].map((t) => t.textContent)).toEqual(['EIFFEL TOWER', '日本']);
  });

  it('leaves the date out when the stamp has none', () => {
    const svg = draw(stampOf({ stampedOn: null }));
    expect(svg.querySelectorAll('textPath').length).toBe(1);
  });

  it('cuts a name too long for the curve with an ellipsis', () => {
    const svg = draw(stampOf({ name: 'The Historic Centre of a Very Long Named Old Town by the Great River' }));
    expect(svg.querySelector('textPath').textContent.endsWith('…')).toBe(true);
  });

  it('puts the photo in the frame, clipped to its shape', () => {
    const svg = draw(stampOf());
    const image = svg.querySelector('image');
    expect(image.getAttribute('href')).toBe('https://photos.test/eiffel-thumb.jpg');
    const clipId = image.getAttribute('clip-path').match(/^url\(#(.+)\)$/)[1];
    expect(svg.querySelector(`clipPath[id="${clipId}"]`)).not.toBeNull();
    // A round frame: the picture fills the square round it
    expect(['x', 'y', 'width', 'height'].map((a) => image.getAttribute(a))).toEqual(['56', '56', '88', '88']);
  });

  it('fills a rectangular frame’s own box', () => {
    const svg = draw(stampOf({ landmarkId: idWithShape('rectangle') }));
    const image = svg.querySelector('image');
    expect(['x', 'y', 'width', 'height'].map((a) => image.getAttribute(a))).toEqual(['70', '50', '80', '62']);
  });

  it('fills an oval frame’s box', () => {
    const svg = draw(stampOf({ landmarkId: idWithShape('oval') }));
    const image = svg.querySelector('image');
    expect(['x', 'y', 'width', 'height'].map((a) => image.getAttribute(a))).toEqual(['78', '52', '84', '60']);
  });

  // 17 Dec 2026: the diamond, hexagon and octagon frame their photos in their own shape
  it.each([
    ['diamond', ['84', '29', '72', '58']],
    ['hexagon', ['76', '53', '88', '54']],
    ['octagon', ['56', '56', '88', '88']],
  ])('fills a %s frame’s box, clipped to the frame', (shape, box) => {
    const svg = draw(stampOf({ landmarkId: idWithShape(shape) }));
    const image = svg.querySelector('image');
    expect(['x', 'y', 'width', 'height'].map((a) => image.getAttribute(a))).toEqual(box);
    const clipId = image.getAttribute('clip-path').match(/^url\(#(.+)\)$/)[1];
    expect(svg.querySelector(`clipPath[id="${clipId}"] polygon`).getAttribute('points')).toBe(STAMP_GEOMETRY[shape].photo.points);
  });

  it('says “Been here” in the middle of a polygon frame', () => {
    const svg = draw(stampOf({ photo: null, ticked: true, landmarkId: idWithShape('hexagon') }));
    const words = svg.querySelectorAll('[data-stamp-been-here] text');
    expect(Number(words[0].getAttribute('x'))).toBe(120);
    expect(Number(words[0].getAttribute('y'))).toBe(78);
  });

  it('draws an empty frame when the photo has no thumbnail', () => {
    const svg = draw(stampOf({ photo: { id: 'p1', thumbUrl: null } }));
    expect(svg.querySelector('image')).toBeNull();
    expect(svg.querySelector('[data-stamp-been-here]')).toBeNull();
  });

  // 23 Nov 2026: a landmark ticked "been here" with no photo is a stamp too
  it('says “Been here” in the frame of a ticked landmark with no photo, in the middle of its box', () => {
    const svg = draw(stampOf({ photo: null, ticked: true, landmarkId: idWithShape('rectangle') }));
    expect(svg.querySelector('image')).toBeNull();
    const words = svg.querySelector('[data-stamp-been-here]');
    expect([...words.querySelectorAll('text')].map((t) => t.textContent)).toEqual(['BEEN', 'HERE']);
    const frame = STAMP_GEOMETRY.rectangle.photo;
    expect(Number(words.querySelector('text').getAttribute('x'))).toBe(frame.x + frame.width / 2);
  });

  it('carries the temple only for a UNESCO World Heritage Site, at each of its shape’s marks', () => {
    expect(draw(stampOf()).querySelectorAll('g[transform^="translate"]').length).toBe(0);
    const rectangle = draw(stampOf({ landmarkId: idWithShape('rectangle'), isUnesco: true }));
    expect(rectangle.querySelectorAll('g[transform^="translate"]').length).toBe(2);
    const circle = draw(stampOf({ isUnesco: true }));
    expect(circle.querySelector('g[transform^="translate"]').getAttribute('transform')).toBe('translate(93 146)');
  });

  // 24 Dec 2026, the user's word: "with the damaged/worn effect, never effect the name of the
  // places or the dates on the stamps"
  it('marks the landmark’s name and the date’s line to be kept whole when printed worn', () => {
    for (const shape of STAMP_SHAPES) {
      const stamp = { landmarkId: idWithShape(shape), name: 'Eiffel Tower', stampedOn: '2019-04-12', isUnesco: false, photo: null };
      const { container, unmount } = render(<LandmarkStamp stamp={stamp} countryCode='JP' />);
      const kept = [...container.querySelectorAll('[data-stamp-keep]')].map((text) => [text.textContent, text.getAttribute('data-stamp-keep')]);
      expect(kept, shape).toEqual([
        ['EIFFEL TOWER', 'place'],
        ['12 APR 2019 • 日本', 'date'],
      ]);
      unmount();
    }
  });

  // 24 Dec 2026, the user's wish: "apply the stamp changes from the dev page site wide"
  it('prints worn through its own filter, never its photo, name or date; clean when asked', () => {
    const stamp = { landmarkId: idWithShape('circle'), name: 'Colosseum', stampedOn: '2019-06-02', isUnesco: true, photo: { thumbUrl: 'https://example.test/c.jpg' } };
    const { container, unmount } = render(<LandmarkStamp stamp={stamp} countryCode='IT' />);
    const wear = container.querySelector('[data-stamp-wear]');
    expect(wear.getAttribute('filter')).toBe(`url(#${container.querySelector('filter').id})`);
    // The rings, the photo's frame and the UNESCO temple worn
    expect(wear.querySelectorAll('[stroke]').length).toBeGreaterThan(0);
    expect(wear.querySelector('image, text')).toBeNull();
    expect(container.querySelector('image').closest('[data-stamp-wear]')).toBeNull();
    expect([...container.querySelectorAll('[data-stamp-keep]')].map((t) => t.closest('[data-stamp-wear]'))).toEqual([null, null]);
    unmount();
    expect(render(<LandmarkStamp stamp={stamp} worn={false} />).container.querySelector('[data-stamp-wear], filter')).toBeNull();
  });
});
