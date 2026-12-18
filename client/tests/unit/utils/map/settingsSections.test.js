import { beforeEach, describe, expect, it } from 'vitest';
import {
  SETTINGS_SECTIONS,
  SETTINGS_SECTION_KEY,
  keepSettingsSection,
  keptSettingsSection,
  openingSection,
  settingsSectionsFor,
} from '@/utils/map/settingsSections';

// Settings' parts (18 Dec 2026, the user's design: a list down the side, each part a page of its own)
const ids = (sections) => sections.map((section) => section.id);
const OWNER = { hasMap: true, canEdit: true, canManage: true, isOwner: true, visited: true, design: true };

describe('settingsSectionsFor', () => {
  it('lists how the map looks, then the map itself, each with its own id and name', () => {
    expect(ids(SETTINGS_SECTIONS)).toEqual(['style', 'visited', 'design', 'overlays', 'details', 'preferences', 'thisMap', 'plan', 'import']);
    expect(SETTINGS_SECTIONS.map((section) => section.label)).toEqual([
      'Map style',
      'Visited places',
      'Custom design',
      'Map overlays',
      'Map details',
      'Preferences',
      'This map',
      'Plan',
      'Import and download',
    ]);
    expect(SETTINGS_SECTIONS.map((section) => section.group)).toEqual(['look', 'look', 'look', 'look', 'look', 'look', 'map', 'map', 'map']);
  });

  it('gives the owner every part', () => {
    expect(ids(settingsSectionsFor(OWNER))).toEqual(ids(SETTINGS_SECTIONS));
  });

  it('gives a co-owner all but the plan, an editor the map but not its look', () => {
    expect(ids(settingsSectionsFor({ ...OWNER, isOwner: false }))).toEqual(['style', 'visited', 'design', 'overlays', 'details', 'preferences', 'thisMap', 'import']);
    expect(ids(settingsSectionsFor({ ...OWNER, isOwner: false, canManage: false }))).toEqual(['style', 'overlays', 'details', 'preferences', 'thisMap', 'import']);
  });

  it('gives a viewer, a share link or a page with no map how it looks alone', () => {
    const looks = ['style', 'overlays', 'details', 'preferences'];
    expect(ids(settingsSectionsFor({ hasMap: true }))).toEqual(looks);
    expect(ids(settingsSectionsFor({ ...OWNER, hasMap: false }))).toEqual(looks);
    expect(ids(settingsSectionsFor())).toEqual(looks);
  });

  it('leaves out the visited look and the design where this page can’t change them', () => {
    expect(ids(settingsSectionsFor({ ...OWNER, visited: false, design: false }))).not.toEqual(expect.arrayContaining(['visited']));
    expect(ids(settingsSectionsFor({ ...OWNER, design: false }))).toContain('visited');
    expect(ids(settingsSectionsFor({ ...OWNER, design: false }))).not.toContain('design');
  });
});

describe('the part kept for the visit', () => {
  beforeEach(() => sessionStorage.clear());

  it('opens where it was left while this person has that part, else on the first', () => {
    const owner = settingsSectionsFor(OWNER);
    expect(openingSection(owner)).toBe('style');
    keepSettingsSection('plan');
    expect(sessionStorage.getItem(SETTINGS_SECTION_KEY)).toBe('plan');
    expect(keptSettingsSection()).toBe('plan');
    expect(openingSection(owner)).toBe('plan');
    expect(openingSection(settingsSectionsFor({ hasMap: true }))).toBe('style');
    expect(openingSection(owner, 'nothing')).toBe('style');
  });
});
