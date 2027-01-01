// The daily landmark game's advert: the landmark it shows and the parts it leaves out
// (src/utils/plans/houseGame.js; 31 Dec 2026, the user's wish: each set of adverts in its own look)
import { describe, expect, it } from 'vitest';
import { GAME_DROPS, GAME_SAMPLE, GAME_SAMPLE_GUESSES, gamePictureMin, gameShows } from '@/utils/plans/houseGame';
import { HOUSE_CARDS } from '@/utils/plans/houseCards';
import { DAILY_GIVEAWAYS, DAILY_ORDER } from '@/utils/daily/dailyOrder';
import { DAILY_GUESSES, DAILY_HINT_AFTER, judgeGuess, squareKind } from '@/utils/daily/dailyRules';
import { LANDMARK_MODELS } from '@/utils/map/landmarkModels';

describe('the game advert’s parts and landmark', () => {
  it('leaves the hook and the button in every layout, and the line of what it is last', () => {
    for (const layout of Object.keys(GAME_DROPS)) {
      expect(GAME_DROPS[layout]).not.toContain('hook');
      expect(GAME_DROPS[layout]).not.toContain('cta');
      expect(gameShows(layout, GAME_DROPS[layout].length, 'hook')).toBe(true);
    }
    for (const layout of Object.keys(GAME_DROPS)) expect(GAME_DROPS[layout].at(-1)).toBe('info');
    expect(gameShows('column', 1, 'points')).toBe(false);
    expect(gameShows('column', 1, 'caption')).toBe(true);
    expect(gamePictureMin(1)).toBe(80);
    expect(gamePictureMin(0.62)).toBe(56);
    expect(gamePictureMin(1, 'slim')).toBe(40);
  });

  // Never a day's landmark, so the advert spoils no day's game
  it('shows a landmark the game never asks, at its own place and shape', () => {
    const { id } = GAME_SAMPLE.model;
    expect(DAILY_GIVEAWAYS).toContain(id);
    expect(DAILY_ORDER).not.toContain(id);
    const model = LANDMARK_MODELS.find((entry) => entry.id === id);
    expect(model.latitude).toBe(GAME_SAMPLE.model.latitude);
    expect(model.longitude).toBe(GAME_SAMPLE.model.longitude);
    expect(model.maps).toEqual(GAME_SAMPLE.model.maps);
    expect(model.aspect).toBe(GAME_SAMPLE.model.aspect);
  });

  it('shows two misses, judged by the game’s rules, the second nearer, before the hint would show', () => {
    const guesses = GAME_SAMPLE_GUESSES;
    expect(guesses).toEqual(GAME_SAMPLE.misses.map((code) => judgeGuess(code, GAME_SAMPLE.model)));
    expect(guesses).toHaveLength(2);
    expect(guesses.length).toBeLessThan(DAILY_HINT_AFTER);
    for (const guess of guesses) {
      expect(guess.correct).toBe(false);
      expect(guess.direction).not.toBeNull();
    }
    expect(guesses[1].km).toBeLessThan(guesses[0].km);
    expect(guesses.map(squareKind)).toEqual(['near', 'close']);
  });

  it('says the game’s own number of guesses', () => {
    expect(DAILY_GUESSES).toBe(6);
    expect(HOUSE_CARDS.dailyGame.game.points[0]).toMatch(/^Six guesses/);
  });
});
