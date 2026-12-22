import { beforeEach, describe, expect, it, vi } from 'vitest';
import { BOOK, coverLook, inkOf, passportPainter } from '@/utils/travelVideos/drawPassport';
import { passportPlan } from '@/utils/travelVideos/videoRules';
import { VIDEO_LAYOUT } from '@/utils/travelVideos/videoDrawing';
import { TRAVEL_VIDEO_COLOURS as V } from '@/utils/constants/brandColours';
import { CompanyName, DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';
import { fakeContext, linesDrawn, textsDrawn, wordsInBands } from '../shareCard/fakeCanvas';
import { COVER_COLOURS, stampLook } from '@/utils/passport/passportBook';
import { STAMP_GEOMETRY } from '@/utils/passport/stampShapes';

let contexts;
beforeEach(() => {
  contexts = [];
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
    const ctx = fakeContext(this);
    contexts.push(ctx);
    return ctx;
  });
});

const stamp = (landmarkId, name, extra = {}) => ({ landmarkId, name, stampedOn: '2023-09-22', isUnesco: false, ticked: false, photo: null, ...extra });
const passport = (map = {}) => ({
  map: { name: 'Charlie & Alex’s travels', plan: { id: 'FREE', name: 'Economy' }, passportColour: null, passportLettering: null, ...map },
  totals: { countries: 2, landmarks: 6, unesco: 1 },
  pages: [
    { countryCode: 'JO', status: 'VISITED', enteredOn: '2023-09-22', stamps: [stamp('petra', 'Petra', { photo: { id: 'x', url: 'https://secret/photo.jpg' } })] },
    {
      countryCode: 'GB',
      status: 'LIVED',
      enteredOn: '1990-01-14',
      stamps: [stamp('a', 'Big Ben'), stamp('b', 'Stonehenge', { ticked: true }), stamp('c', 'Bath'), stamp('d', 'Durham'), stamp('e', 'York')],
    },
  ],
});

describe('the cover and its inks', () => {
  it('takes the map’s chosen leather and lettering, else its plan’s', () => {
    expect(coverLook({ plan: { id: 'FREE' } })).toEqual({ colour: V.covers.BURGUNDY, foil: V.foils.GOLD });
    expect(coverLook({ plan: { id: 'REGULAR' } })).toEqual({ colour: V.covers.NAVY, foil: V.foils.SILVER });
    expect(coverLook({ plan: { id: 'PREMIUM' } })).toEqual({ colour: V.covers.BLACK, foil: V.foils.GOLD });
    expect(coverLook({ plan: { id: 'FREE' }, passportColour: 'TAN', passportLettering: 'SILVER' })).toEqual({ colour: V.covers.TAN, foil: V.foils.SILVER });
    expect(coverLook(null)).toEqual({ colour: V.covers.BURGUNDY, foil: V.foils.GOLD });
    // Pink (19 Dec 2026, the user's wish), the same leather as the page's --cover-pink
    expect(coverLook({ plan: { id: 'PREMIUM' }, passportColour: 'PINK' })).toEqual({ colour: V.covers.PINK, foil: V.foils.GOLD });
    expect(V.covers.PINK).toBe('#b3456f');
    // Purple and bronze lettering (21 Dec 2026, the user's wishes), the page's --cover-purple and --foil-bronze
    expect(coverLook({ plan: { id: 'FREE' }, passportColour: 'PURPLE', passportLettering: 'BRONZE' })).toEqual({ colour: V.covers.PURPLE, foil: V.foils.BRONZE });
    expect(V.covers.PURPLE).toBe('#522a72');
    expect(V.foils.BRONZE).toBe('#c8874f');
  });

  it('has the video’s leather for every cover colour the passport offers', () => {
    for (const colour of COVER_COLOURS) expect(V.covers[colour.id], colour.id).toMatch(/^#[0-9a-f]{6}$/);
  });

  it('prints a stamp in its own ink, red for one it doesn’t know, and never in brown', () => {
    expect(inkOf('text-colour7')).toBe(V.inks['text-colour7']);
    expect(inkOf('text-nope')).toBe(V.inks['text-colour6']);
    expect(Object.keys(V.inks).sort()).toEqual(['text-colour6', 'text-colour7', 'text-stamp-purple', 'text-status-good']);
  });
});

describe('passportPainter', () => {
  const frameAt = (painter, t) => {
    const ctx = fakeContext();
    painter.draw(ctx, t);
    return ctx;
  };

  it('opens on the cover, then each visa page with its stamps landing, then the totals', async () => {
    const book = passport();
    const plan = passportPlan(book);
    const painter = await passportPainter({ passport: book, plan });

    const cover = textsDrawn(frameAt(painter, 0.2));
    expect(cover).toEqual(expect.arrayContaining([CompanyName.toUpperCase(), 'PASSPORT', 'Charlie & Alex’s travels']));

    const [jordan, britain] = plan.pages;
    const firstPage = textsDrawn(frameAt(painter, jordan.at + jordan.seconds * 0.7));
    expect(firstPage).toEqual(expect.arrayContaining(['VISAS', 'JORDAN', '22 SEPT 2023', 'PETRA', '1']));
    // 16 Dec 2026: Jordan's own name under its name on the entry stamp, and after the day on Petra's
    expect(firstPage).toEqual(expect.arrayContaining(['الأردن', '22 SEPT 2023 • الأردن']));
    expect(firstPage.some((text) => text.includes('ADMITTED'))).toBe(true);

    const secondPage = textsDrawn(frameAt(painter, britain.at + britain.seconds * 0.75));
    expect(secondPage).toEqual(expect.arrayContaining(['UNITED KINGDOM', 'BIG BEN', 'STONEHENGE', 'BEEN HERE', 'DURHAM', 'and 1 more stamp', '2']));
    expect(secondPage.some((text) => text.includes('RESIDENT'))).toBe(true);
    expect(secondPage).not.toContain('YORK');
    // The UK's own name is its English one: nothing after the day
    expect(secondPage.some((text) => text.includes('•'))).toBe(false);

    // The end card, made once
    const endCard = contexts[1];
    expect(frameAt(painter, plan.end.at + 0.5).calls.find((c) => c.name === 'drawImage').args[0]).toBe(endCard.canvas);
    expect(textsDrawn(endCard)).toEqual(expect.arrayContaining(['MY PASSPORT', '2', 'COUNTRIES', '6', 'LANDMARKS STAMPED', '1 World Heritage Site', 'Map your own travels at']));
  });

  // 17 Dec 2026, the user's wish: the diamond, hexagon and octagon on the video's pages too
  it('draws a stamp in a new shape round its corners, with its words', async () => {
    const idOf = (shape) => {
      for (let i = 0; i < 500; i++) if (stampLook(`lm-${i}`).shape === shape) return `lm-${i}`;
      throw new Error(shape);
    };
    const book = passport();
    book.pages = [
      { countryCode: 'JP', status: 'VISITED', enteredOn: '2022-10-05', stamps: ['diamond', 'hexagon', 'octagon'].map((shape) => stamp(idOf(shape), shape)) },
    ];
    const plan = passportPlan(book);
    const painter = await passportPainter({ passport: book, plan });
    const japan = plan.pages[0];
    const ctx = frameAt(painter, japan.at + japan.seconds * 0.75);
    for (const shape of ['diamond', 'hexagon', 'octagon']) {
      const [first, ...rest] = STAMP_GEOMETRY[shape].outer.points.split(' ').map((pair) => pair.split(',').map(Number));
      const from = ctx.calls.findIndex((c) => c.name === 'moveTo' && c.args[0] === first[0] && c.args[1] === first[1]);
      expect(from).toBeGreaterThan(-1);
      expect(ctx.calls.slice(from + 1, from + 1 + rest.length).map((c) => [c.name, ...c.args])).toEqual(rest.map(([x, y]) => ['lineTo', x, y]));
    }
    expect(textsDrawn(ctx)).toEqual(expect.arrayContaining(['DIAMOND', 'HEXAGON', 'OCTAGON']));
  });

  it('lands a page’s stamps one after another', async () => {
    const book = passport();
    const plan = passportPlan(book);
    const painter = await passportPainter({ passport: book, plan });
    const britain = plan.pages[1];
    const early = textsDrawn(frameAt(painter, britain.entryAt + 0.25));
    expect(early).toContain('UNITED KINGDOM');
    expect(early).not.toContain('DURHAM');
  });

  it('turns the page round the spine, the next one under it', async () => {
    const book = passport();
    const plan = passportPlan(book);
    const painter = await passportPainter({ passport: book, plan });
    const jordan = plan.pages[0];
    const ctx = frameAt(painter, jordan.turnAt + (jordan.at + jordan.seconds - jordan.turnAt) / 2);
    // Page 2 under, its stamps still to land; page 1 over it with Jordan's
    const texts = textsDrawn(ctx);
    expect(texts.slice(0, 2)).toEqual(['2', 'VISAS']);
    expect(texts).toEqual(expect.arrayContaining(['JORDAN', 'PETRA', '1']));
    expect(texts).not.toContain('UNITED KINGDOM');
    const squeeze = ctx.calls.find((c) => c.name === 'scale' && c.args[1] === 1 && c.args[0] < 1);
    expect(squeeze).toBeTruthy();
  });

  it('never draws a photo: only its own canvases', async () => {
    const book = passport();
    const plan = passportPlan(book);
    const painter = await passportPainter({ passport: book, plan });
    for (let t = 0; t < plan.seconds; t += 0.25) {
      for (const call of frameAt(painter, t).calls.filter((c) => c.name === 'drawImage')) expect(call.args[0]).toBeInstanceOf(HTMLCanvasElement);
    }
  });

  it('puts the site’s address on the desk under the book, and every word clear of the apps’ bands', async () => {
    const book = passport();
    const plan = passportPlan(book);
    const painter = await passportPainter({ passport: book, plan });
    const desk = linesDrawn(contexts[0]);
    expect(desk.find((line) => line.text === DISPLAY_BUSINESS_URL).y).toBeGreaterThan(BOOK.y + BOOK.height);
    for (const card of contexts) expect(wordsInBands(card, VIDEO_LAYOUT)).toEqual([]);
    for (let t = 0; t < plan.seconds; t += 0.5) expect(wordsInBands(frameAt(painter, t), VIDEO_LAYOUT)).toEqual([]);
  });

  it('shows a passport with no pages as its cover and totals', async () => {
    const book = { ...passport(), pages: [], totals: {} };
    const plan = passportPlan(book);
    const painter = await passportPainter({ passport: book, plan });
    // The cover stays shut: there's no page to open onto
    for (const t of [0.5, 3, plan.end.at - 0.1]) expect(textsDrawn(frameAt(painter, t))).toContain('PASSPORT');
    expect(textsDrawn(contexts[1])).toEqual(expect.arrayContaining(['0', 'COUNTRIES', '0', 'LANDMARKS STAMPED']));
  });
});
