// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { LANDMARK_MODELS } from '@/utils/map/landmarkModels';
import { ICON_KIND_OVERRIDES, LANDMARK_KINDS, landmarkIconKind } from '@/utils/map/landmarkIconKinds';
import { LANDMARK_ICON_FILES } from '@/utils/map/landmarkIconFiles';

const byId = new Map(LANDMARK_MODELS.map((model) => [model.id, model]));
const kindOf = (id) => landmarkIconKind(byId.get(id));

// 18 Dec 2026, the user's design and icons: each landmark in a country map's list has an icon of
// its kind of place
describe('landmarkIconKind', () => {
  it('gives every model drawn on a map a kind, none left as "anything else"', () => {
    const left = LANDMARK_MODELS.filter((model) => model.onMap !== false && landmarkIconKind(model) === 'landmark').map((model) => model.name);
    expect(left).toEqual([]);
    for (const model of LANDMARK_MODELS) expect(LANDMARK_KINDS[landmarkIconKind(model)]).toBeTruthy();
  });

  it('names a real model and a real kind in every override', () => {
    for (const [id, kind] of Object.entries(ICON_KIND_OVERRIDES)) {
      expect(byId.has(id), id).toBe(true);
      expect(LANDMARK_KINDS[kind], `${id}: ${kind}`).toBeTruthy();
    }
  });

  it('sorts the particular before the general', () => {
    expect(kindOf('mount-rushmore')).toBe('monument');
    expect(kindOf('mount-fuji')).toBe('mountain');
    expect(kindOf('fujian-tulou')).toBe('old-town');
    expect(kindOf('golden-gate-bridge')).toBe('bridge');
    expect(kindOf('brandenburg-gate')).toBe('gate');
    expect(kindOf('trakai')).toBe('castle');
    expect(kindOf('ephesus')).toBe('ancient-ruins');
    expect(kindOf('djenne')).toBe('mosque');
    expect(kindOf('angkor-wat')).toBe('temple');
    expect(kindOf('cologne-cathedral')).toBe('cathedral');
    expect(kindOf('victoria-falls')).toBe('waterfall');
    expect(kindOf('big-ben')).toBe('tower');
    expect(kindOf('schonbrunn')).toBe('palace');
    expect(kindOf('burj-khalifa')).toBe('skyscraper');
  });

  it('has a picture only for kinds it knows, each its own file', () => {
    for (const [kind, url] of Object.entries(LANDMARK_ICON_FILES)) {
      expect(LANDMARK_KINDS[kind], kind).toBeTruthy();
      expect(url).toContain(`landmarkIcons/${kind}.webp`);
    }
    // Every kind has one (the user's 28, 18 and 19 Dec 2026) but "anything else", which no model
    // on a map is
    expect(Object.keys(LANDMARK_ICON_FILES).sort()).toEqual(Object.keys(LANDMARK_KINDS).filter((kind) => kind !== 'landmark').sort());
  });
});
