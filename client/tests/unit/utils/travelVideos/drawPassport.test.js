import { beforeEach, describe, expect, it, vi } from 'vitest';
import { passportPainter } from '@/utils/travelVideos/drawPassport';
import { passportPlan } from '@/utils/travelVideos/videoRules';
import { VIDEO_LAYOUT } from '@/utils/travelVideos/videoDrawing';
import { FakePath2D, fakeContext, textsDrawn, wordsInBands } from '../shareCard/fakeCanvas';

// The passport flicked through on the share cards' ticket (24 Dec 2026, the user's wish: "ship
// them to the live side replacing the old ones"), Navy, Cream or Admit one, its landmark stamps
// the site's round rubber stamps

let contexts;
// The pictures this pretend browser loads (jsdom loads none): their addresses
let picturesLoaded;
class FakeImage {
  constructor() {
    this.width = 64;
    this.height = 64;
  }
  set src(url) {
    this.url = url;
    picturesLoaded.push(url);
    setTimeout(() => this.onload?.(), 0);
  }
  get src() {
    return this.url;
  }
}

beforeEach(() => {
  contexts = [];
  picturesLoaded = [];
  vi.stubGlobal('Path2D', FakePath2D);
  vi.stubGlobal('Image', FakeImage);
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
    const ctx = fakeContext(this);
    contexts.push(ctx);
    return ctx;
  });
});

const stamp = (landmarkId, name, extra = {}) => ({ landmarkId, name, stampedOn: '2023-09-22', isUnesco: false, ticked: false, photo: null, ...extra });
const passport = () => ({
  map: { name: 'Charlie & Alex’s travels', plan: { id: 'FREE', name: 'Economy' } },
  totals: { countries: 2, landmarks: 6, unesco: 1 },
  pages: [
    { countryCode: 'JO', status: 'VISITED', enteredOn: '2023-09-22', stamps: [stamp('petra', 'Petra', { isUnesco: true, photo: { id: 'x', url: 'https://secret/photo.jpg' } })] },
    {
      countryCode: 'GB',
      status: 'LIVED',
      enteredOn: '1990-01-14',
      stamps: [stamp('a', 'Big Ben'), stamp('b', 'Stonehenge', { ticked: true }), stamp('c', 'Bath'), stamp('d', 'Durham'), stamp('e', 'York')],
    },
  ],
});
const map = { name: 'Charlie & Alex’s travels', splitUk: false };

const frameAt = (painter, t) => {
  const ctx = fakeContext();
  painter.draw(ctx, t);
  return ctx;
};
const isTicket = (ctx) => ctx?.canvas?.height === VIDEO_LAYOUT.height;
const contextOf = (canvas) => contexts.find((x) => x.canvas === canvas);
// The tickets a moment shows, and the stamps put down on them (a stamp is drawn once on a sheet of its own)
const ticketsIn = (ctx) => ctx.calls.filter((c) => c.name === 'drawImage').map((c) => contextOf(c.args[0])).filter(isTicket);
const stampsIn = (ctx) => ctx.calls.filter((c) => c.name === 'drawImage' && !isTicket(contextOf(c.args[0])));
// A stamp's words go round its rings a letter at a time
const lettersOn = (call) => textsDrawn(contextOf(call.args[0])).join('');
const inBands = (ctx) => wordsInBands(ctx, VIDEO_LAYOUT).filter((line) => !line.startsWith('MYPLANETVIEW.ME'));

describe('passportPainter', () => {
  it('opens on “My passport” over the world, then a ticket a page with its stamps, then the totals', async () => {
    const book = passport();
    const plan = passportPlan(book);
    const painter = await passportPainter({ map, passport: book, plan });

    const [cover] = ticketsIn(frameAt(painter, 0.2));
    expect(textsDrawn(cover)).toEqual(expect.arrayContaining(['CHARLIE & ALEX’S TRAVELS', 'My passport', '2 pages · 6 stamps']));

    const [jordan, britain] = plan.pages;
    const first = frameAt(painter, jordan.at + jordan.seconds * 0.7);
    expect(textsDrawn(ticketsIn(first)[0])).toEqual(expect.arrayContaining(['MY PASSPORT', 'Jordan', 'Entered 22 September 2023', 'PAGE 1 OF 2']));
    const petra = lettersOn(stampsIn(first)[0]);
    for (const words of ['PETRA', 'JORDAN · UNESCO', '22 SEP 2023']) expect(petra).toContain(words);

    const second = frameAt(painter, britain.at + britain.seconds * 0.75);
    expect(textsDrawn(ticketsIn(second)[0])).toEqual(expect.arrayContaining(['United Kingdom', 'Lived here since 1990', 'PAGE 2 OF 2']));
    // Four stamps a page: York is counted, not stamped
    const letters = stampsIn(second).map(lettersOn).join(' ');
    for (const name of ['BIG BEN', 'STONEHENGE', 'BATH', 'DURHAM']) expect(letters).toContain(name);
    expect(letters).not.toContain('YORK');

    // The last page, the end fading in over it
    const end = ticketsIn(frameAt(painter, plan.end.at + 0.5)).at(-1);
    expect(textsDrawn(end)).toEqual(expect.arrayContaining(['My passport', 'Thanks for watching']));
  });

  it('lands a page’s stamps one after another, each coming down from a little bigger', async () => {
    const book = passport();
    const plan = passportPlan(book);
    const painter = await passportPainter({ map, passport: book, plan });
    const britain = plan.pages[1];
    const [one, two, three] = britain.stamps;
    expect(stampsIn(frameAt(painter, one.at - 0.05))).toHaveLength(0);
    const landing = stampsIn(frameAt(painter, one.at + 0.1));
    expect(landing).toHaveLength(1);
    expect(landing[0].alpha).toBeLessThan(0.9);
    expect(stampsIn(frameAt(painter, (two.at + three.at) / 2))).toHaveLength(2);
  });

  it('fades one page into the next as it turns', async () => {
    const book = passport();
    const plan = passportPlan(book);
    const painter = await passportPainter({ map, passport: book, plan });
    const jordan = plan.pages[0];
    const ctx = frameAt(painter, jordan.turnAt + (jordan.at + jordan.seconds - jordan.turnAt) / 2);
    const [under, over] = ticketsIn(ctx);
    expect(textsDrawn(under)).toContain('Jordan');
    expect(textsDrawn(over)).toContain('United Kingdom');
    const turning = ctx.calls.filter((c) => c.name === 'drawImage').find((c) => contextOf(c.args[0]) === over);
    expect(turning.alpha).toBeGreaterThan(0);
    expect(turning.alpha).toBeLessThan(1);
  });

  it('draws each page once, however many frames show it', async () => {
    const book = passport();
    const plan = passportPlan(book);
    const painter = await passportPainter({ map, passport: book, plan });
    const britain = plan.pages[1];
    frameAt(painter, britain.at + 0.1);
    const made = contexts.length;
    for (const t of [0.3, 0.5, 0.7]) frameAt(painter, britain.at + britain.seconds * t);
    expect(contexts.length).toBe(made);
  });

  it('never loads or draws a photo: only the stamps’ icons', async () => {
    const book = passport();
    const plan = passportPlan(book);
    const painter = await passportPainter({ map, passport: book, plan });
    expect(picturesLoaded.some((url) => url.includes('secret'))).toBe(false);
    for (let t = 0; t < plan.seconds; t += 0.25) {
      for (const call of frameAt(painter, t).calls.filter((c) => c.name === 'drawImage')) expect(call.args[0]).toBeInstanceOf(HTMLCanvasElement);
    }
  });

  it('is drawn on the ticket chosen', async () => {
    const book = passport();
    const plan = passportPlan(book);
    const window = await passportPainter({ map, passport: book, plan, look: 'window' });
    expect(textsDrawn(ticketsIn(frameAt(window, 0.2))[0])).toContain('ADMIT ONE');
    const navy = await passportPainter({ map, passport: book, plan, look: 'navy' });
    expect(textsDrawn(ticketsIn(frameAt(navy, 0.2))[0])).not.toContain('ADMIT ONE');
  });

  it('keeps every word clear of the apps’ bands', async () => {
    const book = passport();
    const plan = passportPlan(book);
    const painter = await passportPainter({ map, passport: book, plan });
    for (let t = 0; t < plan.seconds; t += 0.5) for (const ticket of ticketsIn(frameAt(painter, t))) expect(inBands(ticket), `at ${t}`).toEqual([]);
  });

  it('shows a passport with no pages as its cover, then its end', async () => {
    const book = { ...passport(), pages: [], totals: {} };
    const plan = passportPlan(book);
    const painter = await passportPainter({ map, passport: book, plan });
    for (const t of [0.5, 3, plan.end.at - 0.1]) expect(textsDrawn(ticketsIn(frameAt(painter, t))[0])).toContain('0 pages · 0 stamps');
    expect(textsDrawn(ticketsIn(frameAt(painter, plan.end.at + 0.5)).at(-1))).toContain('Thanks for watching');
  });
});
