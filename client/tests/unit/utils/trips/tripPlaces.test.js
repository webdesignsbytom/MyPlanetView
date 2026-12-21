// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { tripPlaces, tripPlacesWords } from '@/utils/trips/tripPlaces';

const stops = (...codes) => codes.map((countryCode, position) => ({ id: `s${position}`, position, countryCode }));

describe('tripPlaces', () => {
  it('lists the stops’ places and their continents, each once in the stops’ order', () => {
    expect(tripPlaces(stops('FR', 'IT', 'FR', 'JP', 'IT'))).toEqual({
      codes: ['FR', 'IT', 'JP'],
      places: ['France', 'Italy', 'Japan'],
      continents: ['Europe', 'Asia'],
    });
  });

  it('skips a stop with no place, and a pole’s missing continent', () => {
    expect(tripPlaces([{ countryCode: null }, ...stops('XN', 'AQ')])).toEqual({
      codes: ['XN', 'AQ'],
      places: ['North Pole', 'Antarctica'],
      continents: ['Antarctica'],
    });
  });

  it('is empty with no stops', () => {
    expect(tripPlaces()).toEqual({ codes: [], places: [], continents: [] });
  });
});

describe('tripPlacesWords', () => {
  it('writes them as a list', () => {
    expect(tripPlacesWords(stops('PE'))).toEqual({ places: 'Peru', continents: 'South America' });
    expect(tripPlacesWords(stops('MA', 'JO', 'TZ', 'IN'))).toEqual({ places: 'Morocco, Jordan, Tanzania and India', continents: 'Africa and Asia' });
  });

  it('has no continents for a pole alone, and no words with no stops', () => {
    expect(tripPlacesWords(stops('XN'))).toEqual({ places: 'North Pole', continents: null });
    expect(tripPlacesWords([])).toBeNull();
    expect(tripPlacesWords(undefined)).toBeNull();
  });
});
