import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import MomentList from '@/components/moments/MomentList';

vi.mock('@/api/travelApi', () => ({ deleteMoment: vi.fn() }));
// The form isn't opened here
vi.mock('@/components/moments/MomentForm', () => ({ default: () => <div data-moment-form='' /> }));

const moment = (id, title, kind = 'SAW_OR_DID') => ({ id, title, kind, countryCode: 'KE', travellerIds: [], photos: [], happenedOn: '2025-03-04', datePrecision: 'DAY' });
const listOf = (moments) => ({ moments, loading: false, error: null, nextCursor: null, loadMore: vi.fn(), saved: vi.fn(), removed: vi.fn() });

describe('MomentList', () => {
  // 15 Dec 2026, the user's wish: the form opened under a long list, a scroll away
  it('opens a new moment’s form at the top, above the moments, from a ticket’s plus', () => {
    const { container } = render(
      <MomentList list={listOf([moment('a', 'First'), moment('b', 'Second')])} header={<h3>Moments</h3>} canEdit inPanel form={{}} />,
    );
    fireEvent.click(screen.getByLabelText('Add a moment'));
    const adding = container.querySelector('[data-moment-adding]');
    const list = container.querySelector('ul');
    expect(adding.compareDocumentPosition(list) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  });

  // 15 Dec 2026, the user's wish: "a cancel icon button to appear where the + button was. so
  // people dont have to scroll down if they press it by accident"
  it('turns the plus into a red cross that closes the new moment’s form, focus kept on it', () => {
    const { container } = render(<MomentList list={listOf([moment('a', 'First')])} header={<h3>Moments</h3>} canEdit inPanel form={{}} />);
    const plus = screen.getByRole('button', { name: 'Add a moment' });
    expect(plus.className).toContain('btn-paper');
    expect(plus.getAttribute('aria-expanded')).toBe('false');
    plus.focus();
    fireEvent.click(plus);
    const cross = screen.getByRole('button', { name: 'Cancel the new moment' });
    // The same button, in the same place, now red with a cross
    expect(cross).toBe(plus);
    expect(document.activeElement).toBe(cross);
    expect(cross.className).toContain('btn-danger');
    expect(cross.getAttribute('aria-expanded')).toBe('true');
    const form = container.querySelector('[data-moment-adding]');
    expect(cross.getAttribute('aria-controls')).toBe(form.id);
    expect(cross.parentElement.className).toContain('col-start-2 row-start-1');
    fireEvent.click(cross);
    expect(container.querySelector('[data-moment-adding]')).toBeNull();
    expect(screen.getByRole('button', { name: 'Add a moment' })).toBe(plus);
  });

  // On a phone the ticket's stub steps aside as the form opens and the words above re-wrap, so
  // the button moved; the ticket's content is scrolled back by as much
  it('scrolls the ticket so the cross stands where the plus was pressed', () => {
    const { container } = render(
      <div data-ticket-scroll=''>
        <MomentList list={listOf([moment('a', 'First')])} header={<h3>Moments</h3>} canEdit inPanel form={{}} />
      </div>,
    );
    const scroller = container.querySelector('[data-ticket-scroll]');
    scroller.scrollTop = 100;
    const plus = screen.getByRole('button', { name: 'Add a moment' });
    // Read at the press, then once the form is open: 20px higher
    const tops = [300, 280];
    plus.parentElement.getBoundingClientRect = () => ({ top: tops.shift() ?? 280 });
    fireEvent.click(plus);
    expect(scroller.scrollTop).toBe(80);
  });

  it('puts “Add a moment” above the moments on a trip’s page too, and its form there', () => {
    const { container } = render(<MomentList list={listOf([moment('a', 'First')])} canEdit form={{}} />);
    const button = screen.getByText('Add a moment');
    const list = container.querySelector('ul');
    expect(button.compareDocumentPosition(list) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    fireEvent.click(button);
    expect(container.querySelector('[data-moment-adding]').compareDocumentPosition(list) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  });

  // 1 Jan 2027, the user's decision: a bucket list tick is the map owner's alone to change
  it('gives a bucket list tick its Edit and Delete only with `canEditTicks`, other moments with `canEdit`', () => {
    const moments = [moment('a', 'A day out'), { ...moment('t', 'See the pyramids', 'BUCKET_LIST'), bucketItemId: 'item-1' }];
    const { rerender } = render(<MomentList list={listOf(moments)} canEdit form={{}} />);
    expect(screen.getByLabelText('Edit A day out')).toBeTruthy();
    expect(screen.getByLabelText('Delete A day out')).toBeTruthy();
    expect(screen.queryByLabelText('Edit See the pyramids')).toBeNull();
    expect(screen.queryByLabelText('Delete See the pyramids')).toBeNull();
    rerender(<MomentList list={listOf(moments)} canEdit canEditTicks form={{}} />);
    expect(screen.getByLabelText('Edit See the pyramids')).toBeTruthy();
    expect(screen.getByLabelText('Delete See the pyramids')).toBeTruthy();
    // Nothing without `canEdit`, whatever the ticks
    rerender(<MomentList list={listOf(moments)} canEditTicks form={{}} />);
    expect(screen.queryByLabelText('Edit See the pyramids')).toBeNull();
    expect(screen.queryByLabelText('Edit A day out')).toBeNull();
  });

  it('is one plain list without groups, its titles at the level given', () => {
    const { container } = render(<MomentList list={listOf([moment('a', 'Lions')])} headingLevel={3} />);
    expect(container.querySelector('[data-moment-days]')).toBeNull();
    expect(container.querySelector('ul > li h3').textContent).toBe('Lions');
  });

  // 23 Nov 2026: a trip's moments day by day
  it('draws each group under its own heading, a level above the moments, with where it was', () => {
    const groupMoments = vi.fn((moments) => [
      { key: '2025-03-04', title: 'Day 3 · Tuesday 4 March 2025', where: ['Maasai Mara'], moments: moments.slice(0, 2) },
      { key: 'other', title: 'Other moments', where: null, moments: moments.slice(2) },
    ]);
    const { container } = render(
      <MomentList list={listOf([moment('a', 'Lions at dawn', 'SAFARI'), moment('b', 'Bush dinner', 'MEAL'), moment('c', 'A note')])} headingLevel={4} groupMoments={groupMoments} />,
    );
    const days = [...container.querySelectorAll('[data-moment-days] > li')];
    expect(days.map((d) => d.getAttribute('data-moment-day'))).toEqual(['2025-03-04', 'other']);
    expect(days[0].querySelector('h3').textContent).toBe('Day 3 · Tuesday 4 March 2025');
    expect(days[0].querySelector('p').textContent).toBe('Maasai Mara');
    expect([...days[0].querySelectorAll('h4')].map((h) => h.textContent)).toEqual(['Lions at dawn', 'Bush dinner']);
    // The kind is written on each card
    expect(days[0].textContent).toContain('Safari');
    expect(days[0].textContent).toContain('A meal to remember');
    expect(days[1].querySelector('h3').textContent).toBe('Other moments');
    expect(days[1].querySelectorAll('p').length).toBeGreaterThan(0);
  });

  it('shows the empty line, and never calls the grouping, with no moments', () => {
    const groupMoments = vi.fn();
    const { container } = render(<MomentList list={listOf([])} groupMoments={groupMoments} emptyText='Nothing yet.' />);
    expect(container.textContent).toContain('Nothing yet.');
    expect(groupMoments).not.toHaveBeenCalled();
  });
});
