// The postcards' ticket styles (utils/postcards/ticketPostcard.js), drawn through drawPostcard
// and on their own, against a stand-in canvas
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { drawPostcard } from '@/utils/postcards/drawPostcard';
import { drawTicketBack, drawTicketFront, ticketLookOf } from '@/utils/postcards/ticketPostcard';
import { POSTCARD_TICKET_STYLES, isTicketStyle } from '@/utils/postcards/postcardRules';
import { TICKET_PARTS } from '@/utils/shareCard/ticketCards';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';
import { FakePath2D, fakeContext, textsDrawn } from '../shareCard/fakeCanvas';

const img = (w, h, name) => ({ naturalWidth: w, naturalHeight: h, name });
const OUTLINE = { paths: ['M0 0 L10 0 L10 10 Z'], viewBox: '0 0 10 10' };
const ART = {
  kind: 'LANDMARK',
  placeName: 'France',
  subtitle: 'Eiffel Tower',
  cover: { url: '/c.webp', isPoster: false },
  poster: { url: '/p.webp', ratio: 2 / 3 },
  outline: OUTLINE,
  stampModel: { id: 'eiffel-tower', url: '/m.webp', aspect: 0.6 },
  credit: 'Photo: A. B., CC BY-SA 4.0',
};
const IMAGES = { cover: img(1200, 800, 'cover'), poster: img(800, 1200, 'poster'), stampModel: img(192, 320, 'model') };
const CARD = { kind: 'LANDMARK', countryCode: 'FR', style: 'ticket-navy', message: 'Bonjour Gran!', toName: 'Gran', fromName: 'Charlie', sentAt: '2026-11-26T10:00:00.000Z' };

// Every canvas made while drawing (the sides', the stamp's sheet), in order
let contexts = [];
beforeEach(() => {
  contexts = [];
  vi.stubGlobal('Path2D', FakePath2D);
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
    const ctx = fakeContext(this);
    contexts.push(ctx);
    return ctx;
  });
});
afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

const front = (card = CARD, art = ART, images = IMAGES) => {
  const ctx = fakeContext();
  drawTicketFront(ctx, card, art, images);
  return ctx;
};
const back = (card = CARD, art = ART, images = IMAGES) => {
  const ctx = fakeContext();
  drawTicketBack(ctx, card, art, images);
  return ctx;
};
const pictures = (ctx) => ctx.calls.filter((c) => c.name === 'drawImage').map((c) => c.args[0]?.name);
const navyShape = TICKET_PARTS.lookOf('navy').shape;
const outlineFills = (ctx) => ctx.calls.filter((c) => c.name === 'fill' && c.args[0] instanceof FakePath2D && c.fillStyle === navyShape.fill).length;

describe('the ticket styles', () => {
  it('are the three ticket looks, navy for a style that isn’t one', () => {
    expect(Object.keys(POSTCARD_TICKET_STYLES).map(ticketLookOf)).toEqual(['navy', 'cream', 'window']);
    expect(ticketLookOf('classic')).toBe('navy');
    expect(isTicketStyle('ticket-cream')).toBe(true);
    expect(isTicketStyle('night')).toBe(false);
    expect(isTicketStyle(undefined)).toBe(false);
  });

  it('are what drawPostcard draws a ticket card in, its stamp on a sheet of its own', async () => {
    await drawPostcard(CARD, ART, IMAGES);
    // The front, the back, and the stamp's sheet (no big letters' mask)
    expect(contexts).toHaveLength(3);
    const [frontCtx, backCtx, sheet] = contexts;
    expect(textsDrawn(frontCtx)).toEqual(expect.arrayContaining(['GREETINGS FROM', 'France', 'Eiffel Tower', '26 NOV 2026', DISPLAY_BUSINESS_URL.toUpperCase()]));
    expect(textsDrawn(frontCtx)).not.toContain('POST CARD');
    expect(textsDrawn(backCtx)).toEqual(expect.arrayContaining(['POST CARD', 'Bonjour Gran!', 'Gran', 'Charlie', 'TO']));
    expect(textsDrawn(sheet)).toContain('FRANCE');
  });
});

describe('the front', () => {
  it('puts the photo on the ticket as a white-edged print', () => {
    const ctx = front();
    expect(pictures(ctx)).toEqual(['cover']);
    expect(ctx.calls.some((c) => c.name === 'fillRect' && c.fillStyle === TICKET_PARTS.INK.stampPaper)).toBe(true);
    // The place's outline on the stub only
    expect(outlineFills(ctx)).toBe(1);
  });

  it('puts a poster on it whole, at its own shape', () => {
    const ctx = front(CARD, { ...ART, cover: { url: '/p.webp', isPoster: true } }, { cover: img(800, 1200, 'poster') });
    const drawn = ctx.calls.find((c) => c.name === 'drawImage');
    const [, , , , , , , w, h] = drawn.args;
    expect(w / h).toBeCloseTo(2 / 3, 2);
  });

  it('keeps the print’s white edge thin: 8 pixels round the picture', () => {
    const ctx = front(CARD, { ...ART, cover: { url: '/p.webp', isPoster: true } }, { cover: img(800, 1200, 'poster') });
    const paper = ctx.calls.find((c) => c.name === 'fillRect' && c.fillStyle === TICKET_PARTS.INK.stampPaper);
    const drawn = ctx.calls.find((c) => c.name === 'drawImage');
    expect(paper.args[2] - drawn.args[7]).toBeCloseTo(16, 5);
    expect(paper.args[3] - drawn.args[8]).toBeCloseTo(16, 5);
  });

  it('draws the place’s outline on the ticket when there’s no picture', () => {
    const ctx = front(CARD, ART, {});
    expect(pictures(ctx)).toEqual([]);
    expect(outlineFills(ctx)).toBe(2);
  });

  it('writes the card’s own words, a long name on two lines, and no day on a card not sent yet', () => {
    const card = { ...CARD, frontLines: ['Hello from', 'Bosnia and Herzegovina', 'Sarajevo'], sentAt: undefined };
    const texts = textsDrawn(front(card, { ...ART, placeName: 'Bosnia and Herzegovina' }));
    expect(texts).toEqual(expect.arrayContaining(['HELLO FROM', 'Bosnia and', 'Herzegovina', 'Sarajevo']));
    expect(texts.some((t) => /\d{4}$/.test(t))).toBe(false);
  });

  it('says ADMIT ONE on the admit one ticket, front and back', () => {
    const card = { ...CARD, style: 'ticket-admit' };
    expect(textsDrawn(front(card))).toContain('ADMIT ONE');
    expect(textsDrawn(back(card))).toContain('ADMIT ONE · POST CARD');
  });
});

describe('the back', () => {
  it('writes the message and the names in the card’s hand', () => {
    const ctx = back({ ...CARD, messageFont: 'typed' });
    const message = ctx.calls.find((c) => c.name === 'fillText' && c.args[0] === 'Bonjour Gran!');
    const to = ctx.calls.find((c) => c.name === 'fillText' && c.args[0] === 'Gran');
    expect(message.font).toContain('Special Elite');
    expect(to.font).toContain('Special Elite');
  });

  it('credits a landmark’s photo beside the site, and names only the site without a credit', () => {
    expect(textsDrawn(back())).toContain(`${ART.credit}  ·  ${DISPLAY_BUSINESS_URL}`);
    expect(textsDrawn(back(CARD, { ...ART, credit: null }))).toContain(DISPLAY_BUSINESS_URL.toUpperCase());
  });

  it('stamps the landmark’s model on a sky, else the place’s poster, else its outline on navy', () => {
    back();
    expect(pictures(contexts.at(-1))).toEqual(['model']);
    expect(contexts.at(-1).calls.some((c) => c.name === 'fillRect' && c.fillStyle === TICKET_PARTS.INK.sky)).toBe(true);
    back(CARD, ART, { cover: IMAGES.cover, poster: IMAGES.poster });
    expect(pictures(contexts.at(-1))).toEqual(['poster']);
    back(CARD, ART, {});
    expect(pictures(contexts.at(-1))).toEqual([]);
    expect(contexts.at(-1).calls.some((c) => c.name === 'fillRect' && c.fillStyle === TICKET_PARTS.INK.navy)).toBe(true);
  });

  it('postmarks the day it was sent, none on a card not sent yet', () => {
    expect(textsDrawn(back())).toEqual(expect.arrayContaining(['26 NOV', '2026']));
    expect(textsDrawn(back({ ...CARD, sentAt: null }))).not.toContain('2026');
  });
});
