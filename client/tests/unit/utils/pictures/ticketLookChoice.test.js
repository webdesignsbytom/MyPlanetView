// The ticket each picture is drawn on, remembered on the device (utils/pictures/ticketLookChoice.js)
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { DEFAULT_TICKET_LOOK, TICKET_LOOKS, TICKET_LOOK_KEY, isTicketLook, keepTicketLook, keptTicketLook } from '@/utils/pictures/ticketLookChoice';

beforeEach(() => window.localStorage.removeItem(TICKET_LOOK_KEY));

describe('the ticket looks', () => {
  it('are Navy, Cream and Admit one, Navy first', () => {
    expect(TICKET_LOOKS.map((look) => [look.id, look.label])).toEqual([
      ['navy', 'Navy'],
      ['cream', 'Cream'],
      ['window', 'Admit one'],
    ]);
    expect(DEFAULT_TICKET_LOOK).toBe('navy');
    expect(isTicketLook('cream')).toBe(true);
    expect(isTicketLook('gold')).toBe(false);
  });

  it('keeps each picture’s own, Navy until one is chosen', () => {
    expect(keptTicketLook('poster')).toBe('navy');
    keepTicketLook('poster', 'window');
    keepTicketLook('stories', 'cream');
    expect(keptTicketLook('poster')).toBe('window');
    expect(keptTicketLook('stories')).toBe('cream');
    expect(keptTicketLook('compare')).toBe('navy');
  });

  it('ignores a look that isn’t one, and anything stored that isn’t a look', () => {
    keepTicketLook('poster', 'gold');
    expect(window.localStorage.getItem(TICKET_LOOK_KEY)).toBeNull();
    window.localStorage.setItem(TICKET_LOOK_KEY, JSON.stringify({ poster: 'gold' }));
    expect(keptTicketLook('poster')).toBe('navy');
    window.localStorage.setItem(TICKET_LOOK_KEY, 'not json');
    expect(keptTicketLook('poster')).toBe('navy');
  });

  it('chooses for this picture only when storage is off', () => {
    const set = vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => {
      throw new Error('off');
    });
    expect(() => keepTicketLook('poster', 'cream')).not.toThrow();
    set.mockRestore();
  });
});
