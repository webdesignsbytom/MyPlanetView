// The site's other pictures on the share cards' tickets (utils/pictures/ticketPictures.js, 24 Dec
// 2026, the user's wish: "ship them to the live side replacing the old ones"), drawn against a
// stand-in canvas
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { drawTicketCompare, ticketDesktopWallpaperCanvas, ticketMapOf, ticketMapPictureCanvas, ticketPhoneWallpaperCanvas, ticketPosterCanvas } from '@/utils/pictures/ticketPictures';
import { COMPARE_COLOURS } from '@/utils/constants/brandColours';
import { mapStyleById } from '@/utils/shareCard/ticketCards';
import { FakePath2D, fakeContext, textsDrawn } from '../shareCard/fakeCanvas';

let contexts;
beforeEach(() => {
  contexts = [];
  vi.stubGlobal('Path2D', FakePath2D);
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
    const ctx = fakeContext(this);
    contexts.push(ctx);
    return ctx;
  });
  vi.spyOn(HTMLCanvasElement.prototype, 'toBlob').mockImplementation((callback, type) => callback(new Blob(['png'], { type })));
});

const POSTER = { title: 'Our travels', subtitle: '3 countries', stats: { countries: 3, continents: 2, countriesInWorld: 228 }, highlight: ['FR', 'JP', 'GB'], splitUk: false };
const MAP = ticketMapOf(POSTER);
const texts = (canvas) => textsDrawn(contexts.find((ctx) => ctx.canvas === canvas));
const callsOf = (canvas) => contexts.find((ctx) => ctx.canvas === canvas).calls;

describe('the map a poster shows', () => {
  it('is the Map Poster’s: the title typed in, its numbers, its places and the UK split or not', () => {
    expect(ticketMapOf(POSTER, 'A new name')).toEqual({
      name: 'A new name',
      stats: POSTER.stats,
      visits: [{ countryCode: 'FR' }, { countryCode: 'JP' }, { countryCode: 'GB' }],
      splitUk: false,
    });
    expect(ticketMapOf({ highlight: [] }, 'x')).toEqual({ name: 'x', stats: null, visits: [], splitUk: false });
  });
});

describe('the poster', () => {
  it('draws at the size asked, its title, numbers line and every country’s name on the stub', async () => {
    const canvas = await ticketPosterCanvas('navy', MAP, { width: 2828, height: 2000, subtitle: POSTER.subtitle });
    expect([canvas.width, canvas.height]).toEqual([2828, 2000]);
    // Laid out at 1,414 × 1,000 and scaled up to fill it
    expect(callsOf(canvas).find((c) => c.name === 'scale').args).toEqual([2, 2]);
    const words = texts(canvas);
    expect(words).toContain('Our travels');
    expect(words).toContain('3 countries');
    expect(words).toEqual(expect.arrayContaining(['France', 'Japan', 'United Kingdom']));
  });

  it('shows the numbers instead of the names when asked, and says Admit one on its ticket', async () => {
    const canvas = await ticketPosterCanvas('window', MAP, { width: 1414, names: false });
    const words = texts(canvas);
    expect(words).not.toContain('France');
    expect(words).toContain('ADMIT ONE');
    expect(words).toContain('CONTINENTS');
  });

  it('keeps a tall sheet’s ticket in its middle, the paper right across it', async () => {
    const canvas = await ticketPosterCanvas('cream', MAP, { width: 1000, height: 2000 });
    const calls = callsOf(canvas);
    const scale = 1000 / 1414;
    expect(calls.find((c) => c.name === 'scale').args[0]).toBeCloseTo(scale, 5);
    // The paper first, as tall as the sheet in the layout's units, then the move to the middle
    const paper = calls.find((c) => c.name === 'fillRect');
    expect(paper.args[3]).toBeCloseTo(2000 / scale, 3);
    const down = (2000 / scale - 1000) / 2;
    expect(calls.some((c) => c.name === 'translate' && Math.abs(c.args[0]) < 1e-6 && Math.abs(c.args[1] - down) < 1e-3)).toBe(true);
  });

  it('draws its world in a map style’s colours when one is chosen', async () => {
    const style = mapStyleById('blue-classic');
    const canvas = await ticketPosterCanvas('navy', MAP, { width: 1414, mapStyle: style });
    expect(callsOf(canvas).some((c) => c.name === 'fill' && c.fillStyle === style.land)).toBe(true);
  });
});

describe('the wallpapers', () => {
  it('draws a phone’s at its pixels, naming every country', async () => {
    const canvas = await ticketPhoneWallpaperCanvas('navy', MAP, { width: 1290, height: 2796 });
    expect([canvas.width, canvas.height]).toEqual([1290, 2796]);
    expect(texts(canvas)).toEqual(expect.arrayContaining(['France', 'Japan', 'United Kingdom', 'Our travels']));
  });

  it('draws a computer’s at a 4K screen’s pixels, laid out at half that', async () => {
    const canvas = await ticketDesktopWallpaperCanvas('cream', MAP, { width: 3840, height: 2160 });
    expect([canvas.width, canvas.height]).toEqual([3840, 2160]);
    expect(callsOf(canvas).find((c) => c.name === 'scale').args).toEqual([2, 2]);
  });

  it('is what the Map Poster draws for a wallpaper size, the poster for a paper one', async () => {
    const phone = await ticketMapPictureCanvas({ look: 'navy', map: MAP, wallpaper: 'phone', width: 645, height: 1398 });
    expect(texts(phone)).toContain('The countries'.toUpperCase());
    const desktop = await ticketMapPictureCanvas({ look: 'navy', map: MAP, wallpaper: 'desktop', width: 1920, height: 1080 });
    expect(texts(desktop)).not.toContain('France');
    const poster = await ticketMapPictureCanvas({ look: 'navy', map: MAP, width: 1414, height: 1000, names: true });
    expect(texts(poster)).toContain('France');
  });
});

describe('the compare map', () => {
  it('colours both people’s places gold, one’s own blue and the other’s green, the maps named on the key', async () => {
    const blob = await drawTicketCompare('window', { both: ['FR'], onlyA: ['JP'], onlyB: ['BR'], nameA: 'Our map', nameB: 'Jo’s map' });
    expect(blob.type).toBe('image/png');
    const [ctx] = contexts;
    expect([ctx.canvas.width, ctx.canvas.height]).toEqual([1600, 800]);
    expect(textsDrawn(ctx)).toEqual(expect.arrayContaining(['OUR MAPS TOGETHER', 'ADMIT TWO', 'BOTH OF YOU', 'ONLY OUR MAP', 'ONLY JO’S MAP']));
    const fills = new Set(ctx.calls.filter((c) => c.name === 'fill').map((c) => c.fillStyle));
    for (const colour of Object.values(COMPARE_COLOURS)) expect(fills.has(colour), colour).toBe(true);
  });
});
