// The scrapbook's landmark models are drawn with no shadow (24 Dec 2026, the user's wish), with
// their usual pictures only while those aren't made yet
import { describe, expect, it } from 'vitest';
import { modelPictures } from '@/utils/scrapbook/modelPictures';
import { NO_SHADOW_MODELS } from '@/utils/scrapbook/noShadowModels';
import { LANDMARK_MODEL_HEIGHTS, LANDMARK_MODELS } from '@/utils/map/landmarkModels';

const modelIds = new Set(LANDMARK_MODELS.map((model) => model.id));

describe('modelPictures', () => {
  it('gives a model its pictures with no shadow when they are made', () => {
    const model = LANDMARK_MODELS.find((m) => NO_SHADOW_MODELS[m.id]);
    expect(model).toBeTruthy();
    const pictures = modelPictures(model);
    for (const height of LANDMARK_MODEL_HEIGHTS) {
      expect(pictures[height]).toMatch(new RegExp(`landmarkModelsNoShadow/${model.id}-${height}\\.webp$`));
      expect(pictures[height]).not.toBe(model.images[height]);
    }
  });

  it('keeps a model’s usual pictures until its no-shadow ones are made', () => {
    const model = { id: 'not-made-yet', images: { 160: 'usual-160.webp', 320: 'usual-320.webp' } };
    expect(modelPictures(model)).toBe(model.images);
  });

  it('is null for no model', () => {
    expect(modelPictures(null)).toBeNull();
  });

  it('lists only real models, each at every height', () => {
    for (const [id, pictures] of Object.entries(NO_SHADOW_MODELS)) {
      expect(modelIds.has(id)).toBe(true);
      expect(Object.keys(pictures).map(Number).sort((a, b) => a - b)).toEqual([...LANDMARK_MODEL_HEIGHTS].sort((a, b) => a - b));
    }
  });
});
