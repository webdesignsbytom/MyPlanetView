import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import CountryFlag from '@/components/countryMap/CountryFlag';
import CountryMapList from '@/components/countryMap/CountryMapList';
import StatePopover from '@/components/countryMap/StatePopover';

describe('CountryFlag', () => {
  it('shows the flag only once its file has loaded', () => {
    render(<CountryFlag code='FR' name='France' />);
    const img = screen.getByAltText('Flag of France');
    expect(img.getAttribute('src')).toBe('/flags/fr.svg');
    expect(img.className).toContain('hidden');
    fireEvent.load(img);
    expect(img.className).not.toContain('hidden');
    fireEvent.error(img);
    expect(img.className).toContain('hidden');
  });

  it('uses the UK nations’ own files', () => {
    render(<CountryFlag code='XC' name='Scotland' />);
    expect(screen.getByAltText('Flag of Scotland').getAttribute('src')).toBe('/flags/xc.svg');
  });

  it('is decorative with no name, for a flag beside its country’s name', () => {
    const { container } = render(<CountryFlag code='SE' />);
    const img = container.querySelector('img');
    expect(img.getAttribute('alt')).toBe('');
    expect(img.getAttribute('src')).toBe('/flags/se.svg');
  });
});

describe('CountryMapList', () => {
  const AREAS = [
    { code: 'LU-L', name: 'Luxembourg' },
    { code: 'LU-D', name: 'Diekirch' },
    { code: null, name: 'Lake' },
  ];
  const statuses = new Map([['LU-D', 'VISITED']]);

  it('lists the states A to Z with how the map stands with each, and opens one', () => {
    const onOpenState = vi.fn();
    render(<CountryMapList areas={AREAS} statuses={statuses} pins={[]} word={['district', 'districts']} onOpenState={onOpenState} onOpenPin={() => {}} />);
    expect(screen.getByText('Districts')).toBeTruthy();
    const buttons = [...document.querySelectorAll('section:first-of-type button')];
    expect(buttons.map((b) => b.textContent)).toEqual(['DiekirchVisited', 'LuxembourgNot been yet']);
    fireEvent.click(buttons[0]);
    expect(onOpenState).toHaveBeenCalledWith('LU-D', buttons[0]);
    expect(screen.getByText('No pins yet.')).toBeTruthy();
  });

  // 18 Dec 2026, the user's design: rows with a ring on the right, the count beside the heading
  it('marks each state with a ring, filled for a visit or a home, and counts those been to', () => {
    const areas = [...AREAS, { code: 'LU-G', name: 'Grevenmacher' }, { code: 'LU-R', name: 'Remich' }];
    const marks = new Map([
      ['LU-D', 'VISITED'],
      ['LU-G', 'LIVED'],
      ['LU-R', 'WANT_TO_GO'],
    ]);
    render(<CountryMapList areas={areas} statuses={marks} pins={[]} word={['district', 'districts']} onOpenState={() => {}} onOpenPin={() => {}} />);
    const ring = (name) => screen.getByText(name).closest('button').querySelector('[data-state-mark]');
    expect(ring('Diekirch').getAttribute('data-state-mark')).toBe('VISITED');
    expect(ring('Diekirch').className).toContain('bg-atlas-gold');
    expect(ring('Grevenmacher').getAttribute('data-state-mark')).toBe('LIVED');
    expect(ring('Grevenmacher').querySelector('svg')).toBeTruthy();
    expect(ring('Remich').className).toContain('border-dashed');
    expect(ring('Luxembourg').getAttribute('data-state-mark')).toBe('none');
    expect(ring('Luxembourg').querySelector('svg')).toBeNull();
    // Shown "2/4 visited", read "2 of 4 districts visited"
    const count = document.querySelector('[data-list-state-count]');
    expect(count.querySelector('[aria-hidden="true"]').textContent).toBe('2/4 visited');
    expect(count.querySelector('.sr-only').textContent).toBe('2 of 4 districts visited');
  });

  it('lists the landmark models A to Z between the states and the pins, each opening its card', () => {
    const onOpenModel = vi.fn();
    const models = [
      { id: 'tower', name: 'Tower' },
      { id: 'abbey', name: 'Abbey' },
    ];
    render(<CountryMapList areas={AREAS} statuses={statuses} pins={[]} models={models} onOpenState={() => {}} onOpenModel={onOpenModel} onOpenPin={() => {}} />);
    expect([...document.querySelectorAll('h3')].map((h) => h.textContent)).toEqual(['States', 'Landmarks', 'Pins']);
    const buttons = [...document.querySelectorAll('[data-list-model]')];
    expect(buttons.map((b) => b.textContent)).toEqual(['Abbey', 'Tower']);
    // Each with its kind's icon before the name (an abbey a cathedral, the user's picture as a
    // mask) and an arrow after it
    const icon = buttons[0].querySelector('[data-landmark-kind]');
    expect(icon.getAttribute('data-landmark-kind')).toBe('cathedral');
    expect(icon.getAttribute('data-kind-icon')).toBe('picture');
    expect(icon.style.maskImage).toContain('cathedral.webp');
    expect(buttons[1].querySelector('[data-landmark-kind]').getAttribute('data-landmark-kind')).toBe('tower');
    expect(buttons[0].lastElementChild.tagName.toLowerCase()).toBe('svg');
    fireEvent.click(buttons[1]);
    expect(onOpenModel).toHaveBeenCalledWith('tower', buttons[1]);
  });

  it('shows a classical building for a landmark of no known kind', () => {
    render(<CountryMapList areas={AREAS} statuses={statuses} pins={[]} models={[{ id: 'x', name: 'Qwerty' }]} onOpenState={() => {}} onOpenModel={() => {}} onOpenPin={() => {}} />);
    const icon = document.querySelector('[data-list-model] [data-landmark-kind]');
    expect(icon.getAttribute('data-landmark-kind')).toBe('landmark');
    expect(icon.getAttribute('data-kind-icon')).toBe('stand-in');
    expect(icon.querySelector('svg')).toBeTruthy();
  });

  it('has no landmarks section on a map with no models', () => {
    render(<CountryMapList areas={AREAS} statuses={statuses} pins={[]} onOpenState={() => {}} onOpenPin={() => {}} />);
    expect(screen.queryByText('Landmarks')).toBeNull();
  });

  // 21 Dec 2026, the user's report: a viewer pressing a state got a card with nothing to do
  it('for someone who can’t change the map, lists only the places been to, with nothing to open but the pins', () => {
    const areas = [...AREAS, { code: 'LU-G', name: 'Grevenmacher' }, { code: 'LU-R', name: 'Remich' }];
    const marks = new Map([
      ['LU-D', 'VISITED'],
      ['LU-G', 'LIVED'],
      ['LU-R', 'WANT_TO_GO'],
    ]);
    const onOpenState = vi.fn();
    const onOpenPin = vi.fn();
    const models = [{ id: 'tower', name: 'Tower' }];
    render(
      <CountryMapList areas={areas} statuses={marks} pins={[{ id: 'pin1', name: 'Our café' }]} word={['district', 'districts']} models={models} readOnly onOpenState={onOpenState} onOpenPin={onOpenPin} />,
    );
    expect([...document.querySelectorAll('[data-list-state]')].map((row) => row.getAttribute('data-list-state'))).toEqual(['LU-D', 'LU-G']);
    // The count is still of every district
    expect(document.querySelector('[data-list-state-count] [aria-hidden="true"]').textContent).toBe('2/4 visited');
    // No buttons but the pin's
    expect([...document.querySelectorAll('button')].map((b) => b.textContent)).toEqual(['Our café']);
    expect(document.querySelector('[data-list-model="tower"]').textContent).toBe('Tower');
    fireEvent.click(screen.getByText('Diekirch'));
    expect(onOpenState).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Our café'));
    expect(onOpenPin).toHaveBeenCalledWith('pin1');
  });

  it('for someone who can’t change the map, says when no state has been visited, and has no landmarks without any been to', () => {
    render(<CountryMapList areas={AREAS} statuses={new Map()} pins={[]} models={[]} readOnly onOpenState={() => {}} onOpenPin={() => {}} />);
    expect(document.querySelector('[data-list-none="states"]').textContent).toBe('None visited yet.');
    expect(screen.queryByText('Landmarks')).toBeNull();
  });

  it('lists the pins, each opening its panel', () => {
    const onOpenPin = vi.fn();
    render(<CountryMapList areas={AREAS} statuses={new Map()} pins={[{ id: 'pin1', name: 'Our café' }]} onOpenState={() => {}} onOpenPin={onOpenPin} />);
    expect(screen.getByText('States')).toBeTruthy();
    fireEvent.click(screen.getByText('Our café'));
    expect(onOpenPin).toHaveBeenCalledWith('pin1');
  });

  it('on a map with no states (Antarctica’s, the North Pole’s), has no states’ list, only its landmarks and pins', () => {
    const onOpenPin = vi.fn();
    const ice = [{ code: null, name: 'Antarctica', at: [0, 0], width: 10, colour: 'ice', paths: [] }];
    render(<CountryMapList areas={ice} statuses={new Map()} pins={[{ id: 'pin1', name: 'Port Lockroy' }]} onOpenState={() => {}} onOpenPin={onOpenPin} />);
    expect(screen.queryByText('States')).toBeNull();
    expect(document.querySelector('[data-list-state-count]')).toBeNull();
    expect(document.querySelector('[data-list-none="states"]')).toBeNull();
    fireEvent.click(screen.getByText('Port Lockroy'));
    expect(onOpenPin).toHaveBeenCalledWith('pin1');
  });
});

describe('StatePopover', () => {
  it('lets an editor mark the state with a stamp, the current one pressed and focused', () => {
    const onChange = vi.fn();
    const onClose = vi.fn();
    render(<StatePopover name='Diekirch' status='VISITED' x={100} y={100} canEdit onChange={onChange} onClose={onClose} />);
    const card = document.querySelector('[data-state-popover]');
    expect(card.getAttribute('role')).toBe('dialog');
    expect(card.getAttribute('aria-label')).toBe('Diekirch');
    const stamps = [...card.querySelectorAll('[role="group"] button')];
    expect(stamps.map((b) => b.textContent)).toEqual(['Visited', 'Lived there', 'Want to go', 'Not yet']);
    expect(stamps[0].getAttribute('aria-pressed')).toBe('true');
    expect(document.activeElement).toBe(stamps[0]);
    fireEvent.click(stamps[3]);
    expect(onChange).toHaveBeenCalledWith(null);
    expect(onClose).toHaveBeenCalled();
  });

  it('only closes when the stamp already pressed is pressed again', () => {
    const onChange = vi.fn();
    const onClose = vi.fn();
    render(<StatePopover name='Diekirch' status={null} x={0} y={0} canEdit onChange={onChange} onClose={onClose} />);
    fireEvent.click(screen.getByText('Not yet'));
    expect(onChange).not.toHaveBeenCalled();
    expect(onClose).toHaveBeenCalled();
  });

  it('only says how the map stands with it to a viewer', () => {
    const onClose = vi.fn();
    render(<StatePopover name='Diekirch' status='LIVED' x={0} y={0} canEdit={false} onChange={() => {}} onClose={onClose} />);
    expect(screen.getByText('Lived there')).toBeTruthy();
    expect(screen.queryByText('Visited')).toBeNull();
    fireEvent.click(screen.getByLabelText('Close Diekirch'));
    expect(onClose).toHaveBeenCalled();
  });

  it('stays on the screen', () => {
    render(<StatePopover name='Diekirch' status={null} x={-500} y={-500} canEdit={false} onChange={() => {}} onClose={() => {}} />);
    const card = document.querySelector('[data-state-popover]');
    expect(card.style.left).toBe('8px');
    expect(card.style.top).toBe('8px');
  });

  // 15 Dec 2026, the user's wishes: the name level with the close stamp, and the state's landmarks
  it('sets the name level with the close stamp', () => {
    render(<StatePopover name='Nghệ An' status={null} x={0} y={0} canEdit onChange={() => {}} onClose={() => {}} />);
    const row = document.querySelector('[data-state-popover-title]');
    expect(row.className.split(' ')).toContain('items-center');
    expect(row.className).not.toContain('items-start');
  });

  // 15 Dec 2026, the user's wish: wider when a word of the name needs it, never cut mid-word
  it('grows past 16rem to fit the longest word of its name, never past the screen', () => {
    render(<StatePopover name='Höfuðborgarsvæði' status={null} x={0} y={0} canEdit onChange={() => {}} onClose={() => {}} />);
    const card = document.querySelector('[data-state-popover]').className.split(' ');
    expect(card).toEqual(expect.arrayContaining(['w-min', 'min-w-64', 'max-w-[calc(100vw-1rem)]']));
    expect(card).not.toContain('w-64');
    // The name's column is at least its longest word (minmax(0, …) let it shrink to nothing)
    expect(document.querySelector('[data-state-popover-title]').className.split(' ')).toContain('grid-cols-[1fr_auto]');
  });

  it('lists the landmarks in the state, each been to marked', () => {
    const landmarks = [
      { id: 'l1', name: 'Ha Long Bay', been: true },
      { id: 'l2', name: 'Bai Tu Long Bay', been: false },
    ];
    render(<StatePopover name='Quảng Ninh' status={null} x={0} y={0} canEdit onChange={() => {}} onClose={() => {}} landmarks={landmarks} />);
    const list = screen.getByRole('list', { name: 'Landmarks (2)' });
    const items = [...list.querySelectorAll('[data-state-landmark]')];
    expect(items.map((li) => li.firstChild.textContent)).toEqual(['Ha Long Bay', 'Bai Tu Long Bay']);
    expect(items[0].getAttribute('data-been')).toBe('true');
    expect(items[0].textContent).toContain('Been here');
    expect(items[1].hasAttribute('data-been')).toBe(false);
    expect(items[1].textContent).not.toContain('Been here');
  });

  it('says “Landmark” for one, and has no list for a state with none', () => {
    const { unmount } = render(<StatePopover name='Huế' status={null} x={0} y={0} canEdit={false} onChange={() => {}} onClose={() => {}} landmarks={[{ id: 'l1', name: 'Hue Monuments', been: false }]} />);
    expect(screen.getByRole('list', { name: 'Landmark' })).toBeTruthy();
    unmount();
    render(<StatePopover name='Nghệ An' status={null} x={0} y={0} canEdit={false} onChange={() => {}} onClose={() => {}} />);
    expect(document.querySelector('[data-state-landmarks]')).toBeNull();
  });
});
