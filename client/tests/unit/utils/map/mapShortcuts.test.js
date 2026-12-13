// @vitest-environment jsdom
import { describe, expect, it } from 'vitest';
import {
  MAP_MOVE_KEYS,
  MAP_SHORTCUTS,
  MOVE_KEYS,
  SHORTCUT_ROWS,
  focusIsLoose,
  isTypingTarget,
  keyLabel,
  modalOpen,
  movesMap,
  shortcutFor,
  shortcutKey,
  toolShortcut,
  withShortcut,
} from '@/utils/map/mapShortcuts';

// The map's keyboard shortcuts (13 Dec 2026, the user's idea, made single keys at their word)

const press = (key, more = {}) => ({ key, ctrlKey: false, metaKey: false, altKey: false, shiftKey: false, isComposing: false, ...more });

describe('the list', () => {
  it('is the keys agreed, in the table’s order', () => {
    expect(MAP_SHORTCUTS.map((s) => [s.key, s.id])).toEqual([
      ['h', 'menus'],
      ['g', 'photos'],
      ['/', 'goTo'],
      ['l', 'countries'],
      ['s', 'stats'],
      ['t', 'timeline'],
      ['b', 'badges'],
      ['w', 'next'],
      ['o', 'oneShots'],
      ['p', 'passport'],
      ['m', 'switcher'],
      ['f', 'fullscreen'],
      ['?', 'help'],
    ]);
  });

  it('gives each key and id once, never one the map moves with, and words for each', () => {
    expect(new Set(MAP_SHORTCUTS.map((s) => s.key)).size).toBe(MAP_SHORTCUTS.length);
    expect(new Set(SHORTCUT_ROWS.map((row) => row.id)).size).toBe(SHORTCUT_ROWS.length);
    for (const shortcut of MAP_SHORTCUTS) {
      expect(MOVE_KEYS.has(shortcut.key), shortcut.key).toBe(false);
      expect(shortcut.label, shortcut.id).toBeTruthy();
    }
  });

  it('makes the table’s rows: each key as shown, then the keys that move the map', () => {
    expect(SHORTCUT_ROWS[0]).toEqual({ id: 'menus', keys: ['H'], label: 'Hide or show the menus' });
    expect(SHORTCUT_ROWS.find((row) => row.id === 'goTo').keys).toEqual(['/']);
    expect(SHORTCUT_ROWS.slice(-MAP_MOVE_KEYS.length)).toEqual([...MAP_MOVE_KEYS]);
    expect(SHORTCUT_ROWS.find((row) => row.id === 'world').keys).toEqual(['0']);
  });

  it('shows a letter as a capital and anything else as it is', () => {
    expect(keyLabel('g')).toBe('G');
    expect(keyLabel('?')).toBe('?');
    expect(keyLabel('/')).toBe('/');
  });
});

describe('the toolbar’s tooltips', () => {
  it('name each tool’s key, and nothing for a tool without one', () => {
    expect(toolShortcut('photos')).toBe('G');
    expect(toolShortcut('countries')).toBe('L');
    expect(toolShortcut('switcher')).toBe('M');
    expect(toolShortcut('settings')).toBeNull();
    expect(toolShortcut('share')).toBeNull();
    expect(shortcutKey('menus')).toBe('H');
    expect(shortcutKey('nothing')).toBeNull();
    expect(withShortcut('Photo album', 'G')).toBe('Photo album (G)');
    expect(withShortcut('Map settings', null)).toBe('Map settings');
  });
});

describe('shortcutFor', () => {
  it('is the shortcut a key on its own is, a capital or not', () => {
    expect(shortcutFor(press('g'))).toBe('photos');
    expect(shortcutFor(press('G', { shiftKey: true }))).toBe('photos');
    expect(shortcutFor(press('H'))).toBe('menus');
    expect(shortcutFor(press('/'))).toBe('goTo');
    // ? is Shift and / on most keyboards
    expect(shortcutFor(press('?', { shiftKey: true }))).toBe('help');
  });

  it('is nothing with Ctrl, Alt or Cmd held, while composing, or for another key', () => {
    expect(shortcutFor(press('h', { ctrlKey: true }))).toBeNull();
    expect(shortcutFor(press('g', { metaKey: true }))).toBeNull();
    expect(shortcutFor(press('g', { altKey: true }))).toBeNull();
    expect(shortcutFor(press('g', { isComposing: true }))).toBeNull();
    expect(shortcutFor(press('x'))).toBeNull();
    expect(shortcutFor(press('Enter'))).toBeNull();
    expect(shortcutFor(press('ArrowUp'))).toBeNull();
    expect(shortcutFor(null)).toBeNull();
  });
});

describe('movesMap', () => {
  it('is the arrows, + − and 0, on their own', () => {
    for (const key of ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', '+', '=', '-', '_', '0']) expect(movesMap(press(key)), key).toBe(true);
    expect(movesMap(press('ArrowLeft', { altKey: true }))).toBe(false);
    expect(movesMap(press('0', { ctrlKey: true }))).toBe(false);
    expect(movesMap(press('g'))).toBe(false);
  });
});

describe('where keys count', () => {
  const make = (html) => {
    document.body.innerHTML = html;
    return document.body;
  };

  it('never in a box, a dropdown, a list or a slider', () => {
    const body = make(
      '<input id="a"><textarea id="b"></textarea><select id="c"></select><div id="d" contenteditable="true"></div><div role="combobox" id="e"></div><div role="slider" id="f"></div><div role="listbox"><span id="g"></span></div><button id="h">Go</button><p id="i">Words</p>',
    );
    for (const id of ['a', 'b', 'c', 'e', 'f', 'g']) expect(isTypingTarget(body.querySelector(`#${id}`)), id).toBe(true);
    expect(isTypingTarget(body.querySelector('#h'))).toBe(false);
    expect(isTypingTarget(body.querySelector('#i'))).toBe(false);
    expect(isTypingTarget(body)).toBe(false);
    expect(isTypingTarget(null)).toBe(false);
  });

  it('never while a modal dialog or the phone’s menu is open', () => {
    make('<div role="dialog" aria-modal="false"></div>');
    expect(modalOpen()).toBe(false);
    make('<div role="dialog" aria-modal="true"></div>');
    expect(modalOpen()).toBe(true);
    make('<dialog open></dialog>');
    expect(modalOpen()).toBe(true);
    make('<dialog></dialog>');
    expect(modalOpen()).toBe(false);
  });

  it('moves the map when focus is on the page or its main area, not on a control', () => {
    const body = make('<main id="main-content" tabindex="-1"><button id="b">Stamp</button></main>');
    expect(focusIsLoose(body)).toBe(true);
    expect(focusIsLoose(document.documentElement)).toBe(true);
    expect(focusIsLoose(body.querySelector('#main-content'))).toBe(true);
    expect(focusIsLoose(body.querySelector('#b'))).toBe(false);
    expect(focusIsLoose(null)).toBe(false);
  });
});
