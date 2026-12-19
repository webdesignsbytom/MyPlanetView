// A thing on the bucket list page's list (src/components/bucketList/BucketRow.jsx; 16 Dec 2026,
// the user's design): its tick, picture, name, place and day, and an editor's buttons.
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import BucketRow from '@/components/bucketList/BucketRow';

const DOLPHINS = { id: 'b2', title: 'Swim with dolphins', notes: 'Anywhere warm will do.', countryCode: null, landmark: null, done: false, moment: null };
const KISS = {
  id: 'b1',
  title: 'Kiss at the top of the Eiffel Tower',
  notes: null,
  countryCode: 'FR',
  landmark: { id: 'lm-eiffel', name: 'Eiffel Tower' },
  done: true,
  moment: { id: 'mo', happenedOn: '2019-04-14', datePrecision: 'DAY', countryCode: 'FR', photos: [{ id: 'p1', thumbUrl: 'kiss-thumb.jpg' }] },
};

describe('BucketRow', () => {
  it('shows a done thing with its photo, place and day', () => {
    const { container } = render(<BucketRow item={KISS} />);
    expect(container.textContent).toContain('Done: Kiss at the top of the Eiffel Tower');
    expect(container.querySelector('[data-bucket-picture="photo"] img').getAttribute('src')).toBe('kiss-thumb.jpg');
    expect(container.querySelector('[data-bucket-place]').textContent).toBe('Eiffel Tower, France');
    expect(container.querySelector('[data-bucket-day]').textContent).toBe('Done on 14 Apr 2019');
    expect(container.querySelector('.bucket-tick svg')).toBeTruthy();
  });

  // 19 Dec 2026, the user's wish: "just a tiny bit more style": the tick on a stub behind a dashed
  // perforation punched top and bottom (from sm: on a phone the buttons need the room), and the
  // picture a small print in a white frame, tilted
  it('puts its tick on a stub behind a punched perforation, hidden from screen readers, and its picture on a print', () => {
    const { container } = render(<BucketRow item={KISS} />);
    const stub = container.querySelector('[data-bucket-stub]');
    expect(stub.getAttribute('aria-hidden')).toBe('true');
    expect(stub.querySelector('.bucket-tick')).toBeTruthy();
    const perforation = stub.querySelector('[data-bucket-perforation]');
    expect(perforation.className).toContain('border-dashed');
    expect(perforation.className).toContain('hidden');
    expect(perforation.className).toContain('sm:block');
    expect(stub.querySelectorAll('.atlas-leather')).toHaveLength(2);
    const picture = container.querySelector('[data-bucket-picture]');
    expect(picture.className).toContain('bucket-row-picture');
    expect(picture.className).toContain('-rotate-2');
  });

  it('shows a thing still to do with an empty ring, its note and a globe when it has no place', () => {
    const { container } = render(<BucketRow item={DOLPHINS} />);
    expect(container.textContent).not.toContain('Done');
    expect(container.querySelector('.bucket-tick svg')).toBeNull();
    expect(container.querySelector('[data-bucket-picture="none"]')).toBeTruthy();
    expect(container.querySelector('[data-bucket-day]')).toBeNull();
    expect(container.textContent).toContain('Anywhere warm will do.');
  });

  // The user's wish: a gold Done stamp, like the Saved stamp, after the words and before the
  // buttons, tilted; never read out, as the name already says "Done:"
  it('stamps a done thing in gold before its buttons, and nothing still to do', () => {
    const { container } = render(<BucketRow item={KISS} editable onEdit={() => {}} onDelete={() => {}} />);
    const stamp = container.querySelector('[data-bucket-stamp]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.textContent).toBe('Done');
    expect(stamp.querySelector('.bucket-stamp').className).toMatch(/-rotate-/);
    expect(stamp.nextElementSibling.hasAttribute('data-bucket-actions')).toBe(true);
    const todo = render(<BucketRow item={DOLPHINS} editable onEdit={() => {}} onDelete={() => {}} />);
    expect(todo.container.querySelector('[data-bucket-stamp]')).toBeNull();
  });

  it('pictures a place’s poster', () => {
    const { container } = render(<BucketRow item={{ ...DOLPHINS, countryCode: 'IS' }} />);
    expect(container.querySelector('[data-bucket-picture="poster"] img').getAttribute('src')).toContain('is-land-of-fire-and-ice');
  });

  // A signed photo link out of date, or a poster the bucket can't give: the next, then a globe
  it('tries its place’s poster when its photo won’t load, then a globe', () => {
    const { container } = render(<BucketRow item={KISS} />);
    fireEvent.error(container.querySelector('[data-bucket-picture="photo"] img'));
    expect(container.querySelector('[data-bucket-picture="poster"] img').getAttribute('src')).toContain('fr-paris-riverside');
    fireEvent.error(container.querySelector('[data-bucket-picture="poster"] img'));
    expect(container.querySelector('[data-bucket-picture="none"]')).toBeTruthy();
  });

  it('has no buttons for someone who can’t write the list', () => {
    render(<BucketRow item={KISS} />);
    expect(screen.queryAllByRole('button')).toEqual([]);
  });

  it('gives an editor move, edit and delete, moving never past the ends', () => {
    const onMove = vi.fn();
    const onEdit = vi.fn();
    const onDelete = vi.fn();
    render(<BucketRow item={DOLPHINS} editable canMove first onMove={onMove} onEdit={onEdit} onDelete={onDelete} />);
    expect(screen.getByRole('button', { name: 'Move Swim with dolphins up' }).disabled).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Move Swim with dolphins down' }));
    expect(onMove).toHaveBeenCalledWith(1);
    fireEvent.click(screen.getByRole('button', { name: 'Edit Swim with dolphins' }));
    expect(onEdit).toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button', { name: 'Delete Swim with dolphins' }));
    expect(onDelete).toHaveBeenCalled();
  });

  it('leaves out moving while only some things show', () => {
    render(<BucketRow item={DOLPHINS} editable onEdit={() => {}} onDelete={() => {}} />);
    expect(screen.queryByRole('button', { name: /^Move / })).toBeNull();
    expect(screen.getByRole('button', { name: 'Edit Swim with dolphins' })).toBeTruthy();
  });
});
