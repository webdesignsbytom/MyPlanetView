// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { PANEL_TAB_LOOK, TAB_LAYERS, menuTabShapes, nextTabIndex, tabHeight } from '@/utils/layout/panelTabs';

// The site's rows of tabs (17 Dec 2026, the user's pick from the design lab: "use option 6 with
// burgandy selected tabs"): the map's "Hide the menus" tab stood upright

describe('the panels’ tabs', () => {
  it('stands the menu tab’s two outlines up at any height, its slopes scaled evenly, its paper 1.5px inside', () => {
    // At MenusTab's own size (20 deep), the same points as its TAB_EDGE and TAB_PAPER, turned upright
    const own = menuTabShapes(20);
    expect(own.scale).toBe(1);
    expect(own.edge).toBe(
      'shape(from 0 100%, curve to 7px 15px with 4px 100% / 6px 17px, line to 14px 4px, curve to 21px 0 with 15.5px 1.5px / 18px 0, line to calc(100% - 21px) 0, curve to calc(100% - 14px) 4px with calc(100% - 18px) 0 / calc(100% - 15.5px) 1.5px, line to calc(100% - 7px) 15px, curve to 100% 100% with calc(100% - 6px) 17px / calc(100% - 4px) 100%, close)',
    );
    expect(own.paper).toBe(
      'shape(from 1.5px 100%, curve to 8.3px 15.6px with 5px 100% / 7.2px 17px, line to 15.2px 4.8px, curve to 21.6px 1.5px with 16.6px 2.6px / 18.8px 1.5px, line to calc(100% - 21.6px) 1.5px, curve to calc(100% - 15.2px) 4.8px with calc(100% - 18.8px) 1.5px / calc(100% - 16.6px) 2.6px, line to calc(100% - 8.3px) 15.6px, curve to calc(100% - 1.5px) 100% with calc(100% - 7.2px) 17px / calc(100% - 5px) 100%, close)',
    );
    // Twice as tall: the slopes twice as wide, the paper still 1.5px in, the words clear of them
    const big = menuTabShapes(40);
    expect(big.edge).toContain('curve to 14px 30px with 8px 100% / 12px 34px');
    expect(big.edge).toContain('line to calc(100% - 42px) 0');
    expect(big.paper).toContain('line to calc(100% - 42.6px) 1.5px');
    expect(big.pad).toBe(34);
  });

  it('is one height for one line of words, taller with a count under them', () => {
    expect(tabHeight(false)).toBe(34);
    expect(tabHeight(true)).toBe(48);
  });

  it('chooses the site’s look: sharing the width, the chosen one burgundy and joined, the others the menu tab', () => {
    expect(PANEL_TAB_LOOK.on).toBe(TAB_LAYERS.burgundy);
    expect(TAB_LAYERS.burgundy.paper).toBe('bg-(--atlas-red-top)');
    expect(TAB_LAYERS.menu).toEqual({ edge: 'bg-poster-brown', paper: 'paper-aged-side' });
    expect(PANEL_TAB_LOOK).toMatchObject({ onInk: 'text-atlas-cream', offInk: 'text-atlas-muted', join: true, wide: true });
  });

  it('moves along a row of tabs with the arrow keys, round at the ends, and Home and End', () => {
    expect(nextTabIndex('ArrowRight', 0, 3)).toBe(1);
    expect(nextTabIndex('ArrowRight', 2, 3)).toBe(0);
    expect(nextTabIndex('ArrowLeft', 0, 3)).toBe(2);
    expect(nextTabIndex('Home', 2, 3)).toBe(0);
    expect(nextTabIndex('End', 0, 3)).toBe(2);
    expect(nextTabIndex('Enter', 0, 3)).toBeUndefined();
  });
});
