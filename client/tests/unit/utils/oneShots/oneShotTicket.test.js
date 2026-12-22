// A tick of Life's One Shots written out as a ticket (22 Dec 2026, the user's pick: "Stamped ticket")
import { describe, expect, it } from 'vitest';
import { STAMP_PLACE_MAX, oneShotTicket } from '@/utils/oneShots/oneShotTicket';

describe('oneShotTicket', () => {
  it('splits a day into the route’s big and small lines, and stamps it short', () => {
    const ticket = oneShotTicket({ seenOn: '2016-09-13', datePrecision: 'DAY', countryCode: 'TZ' });
    expect(ticket.day).toEqual({ big: '13 Sept', small: '2016' });
    expect(ticket.place).toEqual({ code: 'TZ', name: 'Tanzania' });
    expect(ticket.stamp).toEqual({ top: 'TANZANIA', bottom: '13 SEP 2016' });
    expect(ticket.number).toBe('TZ·2016');
  });

  it('a month over its year, a year alone', () => {
    expect(oneShotTicket({ seenOn: '2019-06-01', datePrecision: 'MONTH' }).day).toEqual({ big: 'June', small: '2019' });
    expect(oneShotTicket({ seenOn: '2019-06-01', datePrecision: 'MONTH' }).stamp.bottom).toBe('JUN 2019');
    expect(oneShotTicket({ seenOn: '2019-01-01', datePrecision: 'YEAR' }).day).toEqual({ big: '2019', small: '' });
    expect(oneShotTicket({ seenOn: '2019-01-01', datePrecision: 'YEAR' }).stamp.bottom).toBe('2019');
  });

  it('a place with no date, a date with no place, and neither', () => {
    const italy = oneShotTicket({ seenOn: null, countryCode: 'IT' });
    expect(italy.day).toBeNull();
    expect(italy.stamp).toEqual({ top: 'ITALY', bottom: '' });
    expect(italy.number).toBe('IT');
    const undated = oneShotTicket({ seenOn: '2020-03-02', datePrecision: 'DAY', countryCode: null });
    expect(undated.place).toBeNull();
    expect(undated.stamp).toEqual({ top: '', bottom: '2 MAR 2020' });
    expect(undated.number).toBe('2020');
    expect(oneShotTicket({})).toEqual({ day: null, place: null, stamp: { top: '', bottom: '' }, number: '' });
    expect(oneShotTicket(null).number).toBe('');
  });

  it('stamps a name too long for the arc with its code', () => {
    const ticket = oneShotTicket({ seenOn: '2018-05-04', datePrecision: 'DAY', countryCode: 'US' });
    expect(ticket.place.name.length).toBeGreaterThan(STAMP_PLACE_MAX);
    expect(ticket.stamp.top).toBe('US');
    // "South Africa", one letter too many
    expect(oneShotTicket({ countryCode: 'ZA' }).stamp.top).toBe('ZA');
    expect(oneShotTicket({ countryCode: 'NZ' }).stamp.top).toBe('NEW ZEALAND');
  });
});
