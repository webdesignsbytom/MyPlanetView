import { describe, expect, it } from 'vitest';
import { landmarkIcon } from '@/utils/recap/landmarkIcon';

describe('landmarkIcon', () => {
  it('reads the kind of place from its name', () => {
    expect(landmarkIcon('Cologne Cathedral')).toBe('church');
    expect(landmarkIcon('Golden Gate Bridge')).toBe('bridge');
    expect(landmarkIcon('Grand Canyon National Park')).toBe('mountain');
    expect(landmarkIcon('Yosemite National Park')).toBe('mountain');
    expect(landmarkIcon('Neuschwanstein Castle')).toBe('castle');
    expect(landmarkIcon('Blue Mosque')).toBe('mosque');
    expect(landmarkIcon('Wat Arun')).toBe('temple');
    expect(landmarkIcon('Fushimi Inari Shrine')).toBe('shrine');
    expect(landmarkIcon('Niagara Falls')).toBe('water');
    expect(landmarkIcon('Eiffel Tower')).toBe('tower');
    expect(landmarkIcon('Statue of Liberty')).toBe('tower');
    expect(landmarkIcon('Central Park')).toBe('tree');
    expect(landmarkIcon('British Museum')).toBe('hall');
  });

  it('a name that says nothing takes a general one by its place, so they vary', () => {
    expect(landmarkIcon('Colosseum', 0)).toBe('landmark');
    expect(landmarkIcon('Petra', 1)).toBe('monument');
    expect(landmarkIcon('Machu Picchu', 2)).toBe('hall');
    expect(landmarkIcon('Stonehenge', 5)).toBe('monument');
    expect(landmarkIcon('', 0)).toBe('landmark');
  });
});
