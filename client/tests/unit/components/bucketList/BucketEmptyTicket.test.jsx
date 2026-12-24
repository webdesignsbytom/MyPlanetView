// The bucket list page's list with nothing on it (src/components/bucketList/BucketEmptyTicket.jsx;
// 19 Dec 2026, the user's wish: "a bit boring when you have nothing in your bucket list. how about
// a empty ticket"): a row's ticket left blank, with a way to the add form for the list's editors.
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import BucketEmptyTicket from '@/components/bucketList/BucketEmptyTicket';

describe('BucketEmptyTicket', () => {
  it('is a row’s ticket left blank: an empty tick on its stub, a blank print, blank lines and a Someday stamp', () => {
    const { container } = render(<BucketEmptyTicket onAdd={() => {}} />);
    const ticket = container.querySelector('[data-bucket-empty="all"]');
    expect(ticket.className).toContain('bucket-row');
    expect(ticket.className).toContain('bucket-empty');
    // The rows' stub, its tick an empty ring
    const stub = ticket.querySelector('[data-bucket-stub]');
    expect(stub.getAttribute('aria-hidden')).toBe('true');
    expect(stub.querySelector('.bucket-tick svg')).toBeNull();
    expect(stub.querySelector('[data-bucket-perforation]')).toBeTruthy();
    // Where a picture, a place and a day would go, and the stamp: all only to look at
    for (const part of ['[data-bucket-empty-print]', '[data-bucket-empty-lines]', '[data-bucket-empty-stamp]']) {
      expect(ticket.querySelector(part).getAttribute('aria-hidden')).toBe('true');
    }
    expect(ticket.querySelectorAll('[data-bucket-empty-lines] .bucket-empty-line')).toHaveLength(2);
    expect(ticket.querySelector('[data-bucket-empty-stamp]').textContent).toBe('Someday');
    expect(ticket.querySelector('.bucket-empty-kicker').textContent).toBe('Next adventure');
    // On a phone its blank print is across the top, torn off along a punched perforation, as a row's
    const print = ticket.querySelector('[data-bucket-print-stub] [data-bucket-empty-print]');
    expect(print.className).toContain('w-full');
    expect(print.className).toContain('aspect-[4/1]');
    const tear = ticket.querySelector('[data-bucket-print-stub] [data-bucket-tear]');
    expect(tear.className).toBe('contents sm:hidden');
    expect(tear.querySelectorAll('.atlas-leather')).toHaveLength(2);
  });

  // Beside the button the stamp goes under 360px; alone, it stays
  it('keeps the Someday stamp on the narrowest phones only when it has the strip to itself', () => {
    const editor = render(<BucketEmptyTicket onAdd={() => {}} />);
    expect(editor.container.querySelector('[data-bucket-empty-stamp]').className).toContain('max-[360px]:hidden');
    const viewer = render(<BucketEmptyTicket />);
    expect(viewer.container.querySelector('[data-bucket-empty-stamp]').className).not.toContain('max-[360px]:hidden');
  });

  // Its button "Create" (20 Dec 2026, the user's wish), named in full for screen readers
  it('tells an editor what to do and takes them to the form', () => {
    const onAdd = vi.fn();
    const { container } = render(<BucketEmptyTicket onAdd={onAdd} />);
    expect(container.textContent).toContain('Your first adventure goes here');
    expect(container.textContent).toContain('Nothing on the list yet. Add something you’d love to do one day and it lands on this ticket.');
    // "Create", then a hidden " your first adventure": a browser reads the space; the tests' name library
    // drops it under jsdom 31 (a span is inline there, and it trims an inline element's words), so the
    // name is matched either way and the two parts are checked word for word below
    const button = screen.getByRole('button', { name: /^Create ?your first adventure$/ });
    expect(button.querySelector('.sr-only').textContent).toBe(' your first adventure');
    expect(button.textContent.replace(' your first adventure', '')).toBe('Create');
    fireEvent.click(button);
    expect(onAdd).toHaveBeenCalledTimes(1);
  });

  // 20 Dec 2026, the user's report ("doesnt fit properly"): beside the words from sm they were
  // squeezed and the stamp ran over them, so the stamp and button have a row of their own until xl,
  // the stub down both rows
  it('puts the stamp and button on a row of their own under the words until xl', () => {
    const { container } = render(<BucketEmptyTicket onAdd={() => {}} />);
    const ticket = container.querySelector('[data-bucket-empty="all"]');
    expect(ticket.className).toContain('sm:grid-cols-[auto_auto_minmax(0,1fr)]');
    expect(ticket.className).toContain('xl:grid-cols-[auto_auto_minmax(0,1fr)_auto]');
    expect(ticket.querySelector('[data-bucket-stub]').className).toContain('sm:row-span-2 xl:row-span-1');
    const actions = ticket.querySelector('[data-bucket-empty-actions]');
    expect(actions.className).toContain('sm:col-span-2 sm:col-start-2');
    expect(actions.className).toContain('xl:col-span-1 xl:col-start-auto');
  });

  it('tells anyone else the list is empty, with nothing to press', () => {
    const { container } = render(<BucketEmptyTicket />);
    expect(container.textContent).toContain('Nothing on the list yet');
    expect(container.textContent).not.toContain('Your first adventure');
    expect(screen.queryByRole('button')).toBeNull();
  });
});
