// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { MENU_BAR_PANELS, seaPausedFor } from '@/utils/map/seaPause';

// 13 Dec 2026, the user's wish: the sea stands still while a menu from the menu bar is open,
// "not little things like popups or badge achieved modals or progress menus that are open in
// the top left"
describe('seaPausedFor', () => {
  it('stands the sea still for every tool on the menu bar', () => {
    for (const panel of ['switcher', 'stats', 'countries', 'next', 'timeline', 'badges', 'oneShots', 'bucket', 'photos', 'feedback', 'settings']) {
      expect(seaPausedFor({ panel })).toBe(true);
    }
  });

  it('and for the panels opened from inside them', () => {
    for (const panel of ['capitals', 'strings', 'trips', 'planTrip', 'upload']) expect(seaPausedFor({ panel })).toBe(true);
  });

  // The old Unplaced photos panel went on 2 Jan 2027 (the user's wish: nothing opened it)
  it('has no Unplaced photos panel any more', () => {
    expect(MENU_BAR_PANELS.has('unplaced')).toBe(false);
  });

  it('and for the share dialog, whatever else is open', () => {
    expect(seaPausedFor({ panel: null, sharing: true })).toBe(true);
    expect(seaPausedFor({ panel: 'country', sharing: true })).toBe(true);
  });

  it('keeps it moving for a country’s ticket, a pin and nothing open', () => {
    expect(seaPausedFor({ panel: 'country' })).toBe(false);
    expect(seaPausedFor({ panel: 'pin' })).toBe(false);
    expect(seaPausedFor({ panel: null })).toBe(false);
    expect(seaPausedFor()).toBe(false);
  });

  it('knows nothing of the pop-ups, the tips, the photo viewer or a slideshow', () => {
    for (const panel of ['tips', 'play', 'photo', 'celebration', 'award']) expect(MENU_BAR_PANELS.has(panel)).toBe(false);
  });
});
