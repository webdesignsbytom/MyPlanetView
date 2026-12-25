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

const ALL_GROUPS = ONE_SHOT_LISTS.flatMap((list) => ONE_SHOT_GROUPS[list].map((g) => `${list}:${g}`));

const ASSETS = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../../src/assets/oneShots/groups');

describe('OneShotGroupIcon', () => {
  it('has the user’s own picture for every group', () => {
    for (const list of ONE_SHOT_LISTS) {
      for (const group of ONE_SHOT_GROUPS[list]) {
        const { container, unmount } = render(<OneShotGroupIcon list={list} group={group} className='h-8 w-8' />);
        const icon = container.firstElementChild;
        expect(icon, `${list}:${group}`).not.toBeNull();
        expect(icon.getAttribute('aria-hidden')).toBe('true');
        expect(icon.getAttribute('data-group-icon'), `${list}:${group}`).toBe('picture');
        unmount();
      }
    }
  });

  it('draws every group’s icon as a mask in the text’s colour', () => {
    expect(Object.keys(ONE_SHOT_GROUP_ICONS).sort()).toEqual([...ALL_GROUPS].sort());
    for (const [list, group, file] of [
      ['WILDLIFE', 'cold', 'wildlife-cold.webp'],
      ['WILDLIFE', 'nudibranchs', 'wildlife-nudibranchs.webp'],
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

  // 22 Dec 2026, the user's pick from the design lab's "Chapter lists": option 2, slim tickets
  it('is a list of the chapters, each a slim ticket with its icon on a stub, the one showing marked', () => {
    render(<OneShotChapters list='JOURNEYS' groups={groups} value='road' onChoose={() => {}} buttonId={(g) => `row-${g}`} controls='the-chapter' />);
    const nav = screen.getByRole('navigation', { name: 'Chapters' });
    expect(nav.getAttribute('data-one-shot-chapters')).toBe('JOURNEYS');
    const rows = within(nav).getAllByRole('button');
    // Each named by its chapter alone
    expect(rows.map((b) => document.getElementById(b.getAttribute('aria-labelledby')).textContent)).toEqual([
      'By rail',
      'On foot',
      'On the road',
      'On the water',
      'Lines on the globe',
      'Thrills',
    ]);
    expect(screen.getByRole('button', { name: 'On the road' })).toBe(rows[2]);
    for (const row of rows) {
      // The icon on its stub, behind the dashed perforation
      const stub = row.querySelector('[data-one-shot-stub]');
      expect(stub.getAttribute('aria-hidden')).toBe('true');
      expect(stub.className.split(' ')).toEqual(expect.arrayContaining(['border-r-2', 'border-dashed']));
      expect(stub.querySelector('[data-group-icon]')).not.toBeNull();
      expect(row.getAttribute('aria-controls')).toBe('the-chapter');
      // The ticket, cut to its edge, so each punched notch is a half circle
      const ticket = row.closest('li');
      expect(ticket.className.split(' ')).toEqual(expect.arrayContaining(['stub-ticket', 'stub-ticket-slim', 'relative', 'overflow-hidden']));
      const notches = ticket.querySelectorAll('.stub-ticket-notch');
      expect(notches).toHaveLength(2);
      expect(notches[0].className).toContain('-top-2.5');
      expect(notches[1].className).toContain('-bottom-2.5');
      // No ticks given, no count
      expect(row.querySelector('[data-one-shot-chapter-count]')).toBeNull();
      expect(row.hasAttribute('aria-describedby')).toBe(false);
    }
    expect(rows[2].id).toBe('row-road');
    expect(rows[2].getAttribute('data-one-shot-chapter')).toBe('JOURNEYS:road');
    expect(rows.filter((b) => b.getAttribute('aria-current') === 'true')).toEqual([rows[2]]);
    // The one showing a burgundy ticket (styles/stubTicket.css, wide screens only); the others a
    // shade lighter under the pointer
    expect(rows[2].closest('li').classList.contains('stub-ticket-chosen')).toBe(true);
    expect(rows[2].closest('li').classList.contains('stub-ticket-link')).toBe(false);
    expect(rows[0].closest('li').classList.contains('stub-ticket-chosen')).toBe(false);
    expect(rows[0].closest('li').classList.contains('stub-ticket-link')).toBe(true);
  });

  it('says how many of each chapter are ticked, as its description', () => {
    const ticked = new Set([groups[0].items[0].key, groups[0].items[1].key, groups[3].items[0].key]);
    render(<OneShotChapters list='JOURNEYS' groups={groups} value='rail' onChoose={() => {}} ticked={ticked} />);
    const rail = screen.getByRole('button', { name: 'By rail' });
    const count = rail.querySelector('[data-one-shot-chapter-count]');
    expect(count.querySelector('[aria-hidden="true"]').textContent).toBe(`2/${groups[0].items.length}`);
    expect(document.getElementById(rail.getAttribute('aria-describedby')).textContent).toBe(`2 of ${groups[0].items.length} ticked`);
    const water = screen.getByRole('button', { name: 'On the water' });
    expect(document.getElementById(water.getAttribute('aria-describedby')).textContent).toBe(`1 of ${groups[3].items.length} ticked`);
    const foot = screen.getByRole('button', { name: 'On foot' });
    expect(foot.querySelector('[data-one-shot-chapter-count] [aria-hidden="true"]').textContent).toBe(`0/${groups[1].items.length}`);
  });

  it('says which chapter was pressed', () => {
    const onChoose = vi.fn();
    render(<OneShotChapters list='JOURNEYS' groups={groups} value='rail' onChoose={onChoose} />);
    fireEvent.click(screen.getByRole('button', { name: 'Thrills' }));
    expect(onChoose).toHaveBeenCalledWith('thrills');
  });
});
