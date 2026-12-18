// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { MORE_TAB_DESIGNS, SIDE_TAB_DESIGNS, TAB_SAMPLE_SETS, TAB_TYPES } from '@/utils/designLab/tabOptions';

// 17 Dec 2026, the user's wish: the design lab's "Tabs", "check of any others and label them on
// the lab page": every row of tabs on the site is on it, with where it's used

const SRC = path.resolve(process.cwd(), 'src');

function sourceFiles(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) return entry.name === 'dev' ? [] : sourceFiles(full);
    return /\.jsx?$/.test(entry.name) ? [full] : [];
  });
}

// The site's own files (not the lab's, which draws them all)
const files = sourceFiles(SRC).filter((file) => !file.includes(`${path.sep}designLab${path.sep}`) && !file.endsWith(`${path.sep}DesignLabPage.jsx`));
const nameOf = (file) => path.basename(file).replace(/\.jsx?$/, '');
const named = new Set(TAB_TYPES.flatMap((type) => type.components));

describe('the design lab’s tabs', () => {
  it('lists every component with a row of tabs, its own or the site’s PanelTabs', () => {
    const withTabs = files
      .filter((file) => {
        const text = fs.readFileSync(file, 'utf8');
        return /role=['"]tablist['"]/.test(text) || text.includes("from '@/components/common/PanelTabs'");
      })
      .map(nameOf);
    expect(withTabs).toEqual(expect.arrayContaining(['PanelTabs']));
    // The Strings panel's Visited and Planned were these until 19 Dec 2026 (the user's redesign):
    // a dropdown with each kind's count
    expect(withTabs).not.toContain('StringsPanel');
    // Settings' tabs were these until 18 Dec 2026 (the user's redesign): a list down its side,
    // buttons pressed one at a time
    expect(withTabs).not.toContain('SettingsPanel');
    const settings = TAB_TYPES.find((type) => type.components.includes('SettingsNav'));
    expect(settings.tabs).toBe(false);
    expect(settings.components).toContain('SettingsPanel');
    // Life's One Shots' lists were tabs until 17 Dec 2026 (the user's redesign): a dropdown and
    // each list's chapters, buttons pressed one at a time
    expect(withTabs).not.toContain('OneShotsPanel');
    const chapters = TAB_TYPES.find((type) => type.components.includes('OneShotChapters'));
    expect(chapters.tabs).toBe(false);
    expect(chapters.components).toContain('OneShotsPanel');
    for (const name of withTabs) expect(named.has(name), name).toBe(true);
    // Each a real row of tabs on the lab
    for (const name of withTabs) expect(TAB_TYPES.find((type) => type.components.includes(name)).tabs, name).toBe(true);
  });

  it('lists every component drawing one of the tab rows’ classes, and every one it names exists', () => {
    const users = files.filter((file) => fs.readFileSync(file, 'utf8').includes('@/utils/layout/tabStyles')).map(nameOf);
    expect(users.length).toBeGreaterThanOrEqual(7);
    for (const name of users) expect(named.has(name), name).toBe(true);
    const all = new Set(files.map(nameOf));
    for (const name of named) expect(all.has(name), name).toBe(true);
  });

  // 17 Dec 2026, the user's wish: tabs side by side in the map's menus tab's shape
  it('has new designs, each with its own id, name and words, the site’s last', () => {
    for (const designs of [SIDE_TAB_DESIGNS]) {
      expect(designs.length).toBeGreaterThanOrEqual(5);
      expect(new Set(designs.map((d) => d.id)).size).toBe(designs.length);
      for (const design of designs) {
        expect(design.name.length, design.id).toBeGreaterThan(3);
        expect(design.about.length, design.id).toBeGreaterThan(20);
      }
    }
    // The one the user chose (17 Dec 2026: "use option 6 with burgandy selected tabs"), marked
    expect(SIDE_TAB_DESIGNS.at(-1).id).toBe('site');
    expect(SIDE_TAB_DESIGNS.at(-1).name).toContain('(now)');
    expect(SIDE_TAB_DESIGNS.filter((d) => d.name.includes('(now)'))).toHaveLength(1);
    // Drawn with Settings' two tabs and Life's One Shots' three, each with an icon
    expect(TAB_SAMPLE_SETS.settings.tabs.map((t) => t.label)).toEqual(['How it looks', 'This map']);
    expect(TAB_SAMPLE_SETS.oneShots.tabs.map((t) => t.count)).toEqual(['28 of 80', '16 of 32', '17 of 43']);
    for (const set of Object.values(TAB_SAMPLE_SETS)) for (const tab of set.tabs) expect(tab.icon, tab.label).toBeTruthy();
  });

  // 17 Dec 2026, the user's wish: "design some more options ... dont delete old designs just add new ones"
  it('has more designs, each with its own id, name and words, none sharing an id with the first seven', () => {
    expect(MORE_TAB_DESIGNS.length).toBeGreaterThanOrEqual(10);
    const ids = [...SIDE_TAB_DESIGNS, ...MORE_TAB_DESIGNS].map((d) => d.id);
    expect(new Set(ids).size).toBe(ids.length);
    for (const design of MORE_TAB_DESIGNS) {
      expect(design.name.length, design.id).toBeGreaterThan(3);
      expect(design.about.length, design.id).toBeGreaterThan(20);
      expect(design.name, design.id).not.toContain('(now)');
    }
    // The first seven kept, the site's still last of them
    expect(SIDE_TAB_DESIGNS).toHaveLength(7);
    expect(SIDE_TAB_DESIGNS.at(-1).id).toBe('site');
  });

  it('says where each is used, each with its own id', () => {
    expect(new Set(TAB_TYPES.map((type) => type.id)).size).toBe(TAB_TYPES.length);
    for (const type of TAB_TYPES) {
      expect(type.usedOn.length, type.id).toBeGreaterThan(0);
      expect(type.components.length, type.id).toBeGreaterThan(0);
      expect(['card', 'paper'], type.id).toContain(type.ground);
    }
  });
});
