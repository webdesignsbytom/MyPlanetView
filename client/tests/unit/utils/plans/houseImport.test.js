import { describe, expect, it } from 'vitest';
import { IMPORT_DROPS, IMPORT_HOOK_STEPS, importHookScale, importShows, importStepsShown } from '@/utils/plans/houseImport';
import { HOUSE_CARDS } from '@/utils/plans/houseCards';

const STEPS = HOUSE_CARDS.import.importSteps.steps;

describe('houseImport', () => {
  it('leaves parts out least needed first, never the hook or the button', () => {
    expect(IMPORT_DROPS.column).toEqual(['note', 'kicker', 'others', 'swash', 'card', 'info']);
    expect(IMPORT_DROPS.row).toEqual(IMPORT_DROPS.column);
    expect(IMPORT_DROPS.strip).toEqual(['swash', 'kicker', 'card', 'info']);
    expect(IMPORT_DROPS.slim).toEqual(['kicker', 'card', 'info']);
    for (const drops of Object.values(IMPORT_DROPS)) {
      expect(drops).not.toContain('hook');
      expect(drops).not.toContain('cta');
    }
  });

  it('says whether a part shows after so many are left out', () => {
    expect(importShows('column', 0, 'note')).toBe(true);
    expect(importShows('column', 1, 'note')).toBe(false);
    expect(importShows('column', 1, 'kicker')).toBe(true);
    expect(importShows('column', 6, 'info')).toBe(false);
    // A part a layout never leaves out always shows
    expect(importShows('slim', 3, 'hook')).toBe(true);
    expect(importShows('nothing', 9, 'info')).toBe(true);
  });

  it('draws the hook a size smaller at a time', () => {
    expect([0, 1, 2, 3, IMPORT_HOOK_STEPS].map(importHookScale)).toEqual([1, 0.86, 0.74, 0.64, 0.55]);
    expect(importHookScale(-1)).toBe(1);
  });

  it('shows the three steps numbered, or only what comes over under its own title', () => {
    const all = importStepsShown(STEPS);
    expect(all.map((step) => [step.number, step.heading])).toEqual([
      [1, 'Your Polarsteps download'],
      [2, 'What to bring'],
      [3, 'On your map'],
    ]);
    const alone = importStepsShown(STEPS, { alone: true });
    expect(alone).toHaveLength(1);
    expect(alone[0].number).toBeNull();
    expect(alone[0].heading).toBe('What comes over');
    expect(alone[0].ticks).toEqual(['Your trips', 'Their photos', 'Each step’s story']);
    expect(importStepsShown([{ title: 'No ticks', words: 'Nothing' }], { alone: true })).toEqual([]);
    expect(importStepsShown()).toEqual([]);
  });

  it('keeps the card’s words in the import’s own: the navy banner’s and the link’s unchanged', () => {
    const card = HOUSE_CARDS.import;
    expect(card.hook).toBe('Already on Polarsteps?');
    expect(card.info).toBe('Bring your trips over, with their photos and stories.');
    expect(card.cta).toBe('Bring them over');
    expect(card.points).toBeUndefined();
    expect(card.importSteps.note).toBe('It’s read on your device. Polarsteps keeps everything it has.');
  });
});
