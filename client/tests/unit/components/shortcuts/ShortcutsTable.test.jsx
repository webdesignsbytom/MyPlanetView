import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import ShortcutsTable from '@/components/shortcuts/ShortcutsTable';
import { SHORTCUT_ROWS } from '@/utils/map/mapShortcuts';

// The map's keyboard shortcuts as a table (13 Dec 2026, the user's wish: "a table on one of the
// pages with the commands"): on the FAQ page and in the map's own list

describe('ShortcutsTable', () => {
  it('lists every key and what it does, each key in a <kbd>', () => {
    const { container } = render(<ShortcutsTable caption='Keyboard shortcuts on the map' />);
    const table = container.querySelector('table[data-shortcuts-table]');
    expect(table.querySelector('caption').textContent).toBe('Keyboard shortcuts on the map');
    expect([...table.querySelectorAll('thead th')].map((th) => th.textContent)).toEqual(['Key', 'What it does']);
    const rows = [...table.querySelectorAll('tbody tr')];
    expect(rows.map((row) => row.getAttribute('data-shortcut'))).toEqual(SHORTCUT_ROWS.map((row) => row.id));
    const photos = table.querySelector('[data-shortcut="photos"]');
    expect(photos.querySelector('th[scope="row"] kbd').textContent).toBe('G');
    expect(photos.querySelector('td').textContent).toBe('Photo album (the gallery)');
    expect([...table.querySelectorAll('[data-shortcut="move"] kbd')].map((kbd) => kbd.textContent)).toEqual(['↑', '↓', '←', '→']);
  });

  it('lists only the rows it’s given, with no caption unless one is', () => {
    const { container } = render(<ShortcutsTable rows={SHORTCUT_ROWS.filter((row) => row.id !== 'switcher')} />);
    expect(container.querySelector('caption')).toBeNull();
    expect(container.querySelector('[data-shortcut="switcher"]')).toBeNull();
    expect(container.querySelector('[data-shortcut="photos"]')).not.toBeNull();
  });
});
