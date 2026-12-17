import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import OneShotChapters from '@/components/oneShots/OneShotChapters';
import OneShotGroupIcon from '@/components/oneShots/OneShotGroupIcon';
import { ONE_SHOT_GROUPS, ONE_SHOT_LISTS } from '@/utils/oneShots/oneShotItems';
import { ONE_SHOT_GROUP_ICONS } from '@/utils/oneShots/oneShotGroupIcons';
import { oneShotGroups } from '@/utils/oneShots/oneShotWords';

// Life's One Shots' chapter index and its icons (17 Dec 2026, the user's redesign: each list's
// groups as chapters, the user's own icons: the seven wildlife groups' first, the other ten's the
// same day)

const ASSETS = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../../src/assets/oneShots/groups');

describe('OneShotGroupIcon', () => {
  it('has the user’s own picture for every group', () => {
    for (const list of ONE_SHOT_LISTS) {
      for (const group of ONE_SHOT_GROUPS[list]) {
        const { container, unmount } = render(<OneShotGroupIcon list={list} group={group} className='h-8 w-8' />);
        const icon = container.firstElementChild;
        expect(icon, `${list}:${group}`).not.toBeNull();
        expect(icon.getAttribute('aria-hidden')).toBe('true');
        expect(icon.getAttribute('data-group-icon')).toBe('picture');
        unmount();
      }
    }
  });

  it('draws every group’s icon as a mask in the text’s colour', () => {
    expect(Object.keys(ONE_SHOT_GROUP_ICONS).sort()).toEqual(ONE_SHOT_LISTS.flatMap((list) => ONE_SHOT_GROUPS[list].map((g) => `${list}:${g}`)).sort());
    for (const [list, group, file] of [
      ['WILDLIFE', 'cold', 'wildlife-cold.webp'],
      ['WONDERS', 'volcanoes', 'wonders-volcanoes.webp'],
      ['JOURNEYS', 'lines', 'journeys-lines.webp'],
    ]) {
      const { container, unmount } = render(<OneShotGroupIcon list={list} group={group} className='h-8 w-8' />);
      const icon = container.firstElementChild;
      expect(icon.className).toContain('bg-current');
      expect(icon.className).toContain('mask-contain');
      expect(icon.style.maskImage).toContain(file);
      unmount();
    }
  });

  it('shows the panel’s binoculars for a group added before its picture', () => {
    const { container } = render(<OneShotGroupIcon list='WILDLIFE' group='no-such-group' className='h-8 w-8' />);
    expect(container.firstElementChild.getAttribute('data-group-icon')).toBe('stand-in');
    expect(container.querySelector('svg')).not.toBeNull();
  });

  it('lists only pictures that are there, each named for its group', () => {
    const files = fs.readdirSync(ASSETS).filter((f) => f.endsWith('.webp'));
    const listed = Object.entries(ONE_SHOT_GROUP_ICONS).map(([id, url]) => {
      const [list, group] = id.split(':');
      expect(ONE_SHOT_GROUPS[list]).toContain(group);
      const name = `${list.toLowerCase()}-${group}.webp`;
      expect(url).toContain(name);
      return name;
    });
    expect(files.sort()).toEqual(listed.sort());
  });
});

describe('OneShotChapters', () => {
  const groups = oneShotGroups('JOURNEYS');

  it('is a list of the chapters, each its icon, name and arrow, the one showing marked', () => {
    render(<OneShotChapters list='JOURNEYS' groups={groups} value='road' onChoose={() => {}} buttonId={(g) => `row-${g}`} controls='the-chapter' />);
    const nav = screen.getByRole('navigation', { name: 'Chapters' });
    expect(nav.getAttribute('data-one-shot-chapters')).toBe('JOURNEYS');
    const rows = within(nav).getAllByRole('button');
    expect(rows.map((b) => b.textContent)).toEqual(['By rail', 'On foot', 'On the road', 'On the water', 'Lines on the globe', 'Thrills']);
    for (const row of rows) {
      expect(row.querySelector('[data-group-icon]')).not.toBeNull();
      expect(row.querySelectorAll('svg').length).toBeGreaterThanOrEqual(1);
      expect(row.getAttribute('aria-controls')).toBe('the-chapter');
    }
    expect(rows[2].id).toBe('row-road');
    expect(rows[2].getAttribute('data-one-shot-chapter')).toBe('JOURNEYS:road');
    expect(rows.filter((b) => b.getAttribute('aria-current') === 'true')).toEqual([rows[2]]);
    // Burgundy beside its chapter on wide screens only
    expect(rows[2].className).toContain('nophone:from-(--atlas-red-top)');
    expect(rows[0].className).not.toContain('from-(--atlas-red-top)');
    // One box with a gold edge, the rows its whole width with thin gold lines between them, the
    // one showing burgundy edge to edge (the user's wish: not a pill floating between the lines)
    const box = nav.querySelector('ul');
    expect(box.className).toContain('border-atlas-gold-muted');
    expect(box.className).toContain('rounded-lg');
    expect(box.className).toContain('overflow-hidden');
    expect(box.className).toContain('divide-y');
    expect(rows[2].className).not.toContain('rounded');
    expect(rows[2].className).toContain('w-full');
  });

  it('says which chapter was pressed', () => {
    const onChoose = vi.fn();
    render(<OneShotChapters list='JOURNEYS' groups={groups} value='rail' onChoose={onChoose} />);
    fireEvent.click(screen.getByRole('button', { name: 'Thrills' }));
    expect(onChoose).toHaveBeenCalledWith('thrills');
  });
});
