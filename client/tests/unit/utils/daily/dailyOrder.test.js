// The daily landmark's order (utils/daily/dailyOrder.js): every model drawn on the country maps but
// the ones whose name says their country, each once. A new model goes on the end of the order;
// this says which are missing. Never reorder it, or past days' landmarks change.
import { describe, expect, it } from 'vitest';
import { LANDMARK_MODELS } from '@/utils/map/landmarkModels';
import { DAILY_GIVEAWAYS, DAILY_ORDER } from '@/utils/daily/dailyOrder';
import { answerCodes, isGuessable, plainWords } from '@/utils/daily/dailyRules';
import { countryName } from '@/utils/map/countries';
import { modelById } from '@/utils/daily/dailyModels';

const BY_ID = new Map(LANDMARK_MODELS.map((model) => [model.id, model]));
const ON_MAP = LANDMARK_MODELS.filter((model) => model.onMap !== false);
// A model no player can name the place of (Antarctica's, a pole's, one on no map) sits the game out
const PLAYABLE = ON_MAP.filter((model) => {
  const codes = answerCodes(model);
  return codes.length > 0 && codes.every(isGuessable);
});
const giveaways = new Set(DAILY_GIVEAWAYS);

describe('the daily order', () => {
  it('starts as it was first made', () => {
    expect(DAILY_ORDER.slice(0, 3)).toEqual(['verla', 'orkhon-valley', 'cst-mumbai']);
  });

  it('has each model once, every one a model drawn on the maps', () => {
    expect(new Set(DAILY_ORDER).size).toBe(DAILY_ORDER.length);
    const unknown = DAILY_ORDER.filter((id) => !BY_ID.has(id));
    expect(unknown).toEqual([]);
    const offMap = DAILY_ORDER.filter((id) => BY_ID.get(id)?.onMap === false);
    expect(offMap).toEqual([]);
  });

  it('has every model on the maps a player can answer but the giveaways (add a missing one to the end)', () => {
    const missing = PLAYABLE.filter((model) => !giveaways.has(model.id) && !DAILY_ORDER.includes(model.id)).map((model) => model.id);
    expect(missing).toEqual([]);
  });

  it('never has a giveaway, each one a real model', () => {
    expect(DAILY_ORDER.filter((id) => giveaways.has(id))).toEqual([]);
    expect(DAILY_GIVEAWAYS.filter((id) => !BY_ID.has(id))).toEqual([]);
  });

  it('has an answer a player can give for every model', () => {
    const problems = DAILY_ORDER.filter((id) => {
      const codes = answerCodes(BY_ID.get(id));
      return !codes.length || !codes.every(isGuessable);
    });
    expect(problems).toEqual([]);
  });

  it('has no model whose name says its country (the name is the hint)', () => {
    const named = DAILY_ORDER.filter((id) => {
      const model = BY_ID.get(id);
      const name = ` ${plainWords(model.name)} `;
      return answerCodes(model).some((code) => name.includes(` ${plainWords(countryName(code))} `));
    });
    expect(named).toEqual([]);
  });
});

describe('finding the day’s model', () => {
  it('finds a model by its id, or none', () => {
    expect(modelById(LANDMARK_MODELS, 'verla').name).toBe('Verla Mill');
    expect(modelById(LANDMARK_MODELS, 'nowhere')).toBeNull();
    expect(modelById(null, 'verla')).toBeNull();
  });
});
