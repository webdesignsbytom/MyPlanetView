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

  it('tells an editor what to do and takes them to the form', () => {
    const onAdd = vi.fn();
    const { container } = render(<BucketEmptyTicket onAdd={onAdd} />);
    expect(container.textContent).toContain('Your first adventure goes here');
    expect(container.textContent).toContain('Nothing on the list yet. Add something you’d love to do one day and it lands on this ticket.');
    fireEvent.click(screen.getByRole('button', { name: 'Add the first thing' }));
    expect(onAdd).toHaveBeenCalledTimes(1);
  });

  it('tells anyone else the list is empty, with nothing to press', () => {
    const { container } = render(<BucketEmptyTicket />);
    expect(container.textContent).toContain('Nothing on the list yet');
    expect(container.textContent).not.toContain('Your first adventure');
    expect(screen.queryByRole('button')).toBeNull();
  });
});
