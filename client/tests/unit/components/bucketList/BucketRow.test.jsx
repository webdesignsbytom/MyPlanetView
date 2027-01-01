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
  // perforation punched top and bottom (from sm: on a phone the picture's perforation instead), and the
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
    expect(stub.querySelectorAll('.atlas-navy')).toHaveLength(2);
    for (const notch of stub.querySelectorAll('.atlas-navy')) expect(notch.className).toContain('hidden sm:block');
    const picture = container.querySelector('[data-bucket-picture]');
    expect(picture.className).toContain('bucket-row-picture');
    expect(picture.className).toContain('-rotate-2');
  });

  // 19 Dec 2026, the user's reports: on a phone the rows lost their style, then "Theres not space
  // for the photo. And it looks squashed". There the picture is a big print across the top of the
  // ticket, torn off along a dashed perforation across the row, punched at both sides, and the
  // tick sits beside the words, which have the row's width; from sm one line, the tick on its stub
  it('on a phone puts the picture across the top, torn off along a punched perforation', () => {
    const { container } = render(<BucketRow item={KISS} editable canMove onMove={() => {}} onEdit={() => {}} onDelete={() => {}} />);
    const stub = container.querySelector('[data-bucket-print-stub]');
    // First in the row and its whole width on a phone; its own cell from sm
    for (const part of ['relative', 'order-first', 'col-span-full', 'sm:order-none', 'sm:col-span-1']) expect(stub.className).toContain(part);
    const picture = stub.querySelector('[data-bucket-picture="photo"]');
    expect(picture.className).toContain('w-full');
    expect(picture.className).toContain('sm:w-24');
    const tear = stub.querySelector('[data-bucket-tear]');
    expect(tear.getAttribute('aria-hidden')).toBe('true');
    // display: contents, so it takes no cell of the stub; none from sm
    expect(tear.className).toBe('contents sm:hidden');
    const line = tear.querySelector('[data-bucket-tear-line]');
    for (const part of ['absolute', 'border-t-2', 'border-dashed', '-left-5', '-right-4']) expect(line.className).toContain(part);
    const notches = tear.querySelectorAll('.atlas-navy');
    expect(notches).toHaveLength(2);
    expect(notches[0].className).toContain('-left-');
    expect(notches[1].className).toContain('-right-');
    // The tick beside the title's first line on a phone, on its stub's whole height from sm
    const tick = container.querySelector('[data-bucket-stub]');
    expect(tick.className).toContain('self-start');
    expect(tick.className).toContain('sm:self-stretch');
    // A thing still to do with no picture has a low dashed strip there, torn off too
    const todo = render(<BucketRow item={DOLPHINS} />);
    const blank = todo.container.querySelector('[data-bucket-print-stub] [data-bucket-picture="none"]');
    expect(blank.className).toContain('aspect-[4/1]');
    expect(blank.className).toContain('sm:aspect-[16/10]');
    expect(todo.container.querySelector('[data-bucket-print-stub] [data-bucket-tear-line]')).toBeTruthy();
  });

  // The big print would be blurry from a 400 px thumbnail: the display copy is offered too
  it('offers a photo’s display copy for the big print', () => {
    const item = { ...KISS, moment: { ...KISS.moment, photos: [{ id: 'p1', thumbUrl: 'kiss-thumb.jpg', displayUrl: 'kiss-display.jpg' }] } };
    const { container } = render(<BucketRow item={item} />);
    const img = container.querySelector('[data-bucket-picture="photo"] img');
    expect(img.getAttribute('src')).toBe('kiss-thumb.jpg');
    expect(img.getAttribute('srcset')).toBe('kiss-thumb.jpg 400w, kiss-display.jpg 1600w');
    expect(img.getAttribute('sizes')).toContain('(min-width: 640px) 96px');
    // One copy: no srcSet
    const one = render(<BucketRow item={KISS} />);
    expect(one.container.querySelector('[data-bucket-picture="photo"] img').hasAttribute('srcset')).toBe(false);
  });

  // A done thing someone can't change: the stamp has the strip to itself, so it stays on the
  // narrowest phones; beside the buttons it goes under 360px
  it('keeps the Done stamp on the narrowest phones only when it has the strip to itself', () => {
    const { container } = render(<BucketRow item={KISS} />);
    expect(container.querySelector('[data-bucket-stamp]').className).not.toContain('max-[360px]:hidden');
    const editable = render(<BucketRow item={KISS} editable onEdit={() => {}} onDelete={() => {}} />);
    expect(editable.container.querySelector('[data-bucket-stamp]').className).toContain('max-[360px]:hidden');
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

  // 2 Jan 2027, the browser test run's finding 18: a focused arrow disabled while its move saved
  // dropped focus to the top of the page, so while busy the arrows stay enabled and a press is ignored
  it('keeps its arrows enabled while a move saves, ignoring a press meanwhile', () => {
    const onMove = vi.fn();
    const { container } = render(<BucketRow item={DOLPHINS} editable canMove busy onMove={onMove} onEdit={() => {}} onDelete={() => {}} />);
    const up = container.querySelector('[data-bucket-move="up"]');
    const down = container.querySelector('[data-bucket-move="down"]');
    expect(up.disabled).toBe(false);
    expect(down.disabled).toBe(false);
    fireEvent.click(up);
    fireEvent.click(down);
    expect(onMove).not.toHaveBeenCalled();
  });

  it('leaves out moving while only some things show', () => {
    render(<BucketRow item={DOLPHINS} editable onEdit={() => {}} onDelete={() => {}} />);
    expect(screen.queryByRole('button', { name: /^Move / })).toBeNull();
    expect(screen.getByRole('button', { name: 'Edit Swim with dolphins' })).toBeTruthy();
  });

  // 20 Dec 2026, the user's wish: "i should be able to click the circle on the left to mark it as
  // done"
  it('makes a thing still to do’s ring a button that ticks it off, its perforation still hidden', () => {
    const onTick = vi.fn();
    const { container } = render(<BucketRow item={DOLPHINS} editable onTick={onTick} onEdit={() => {}} onDelete={() => {}} />);
    const ring = screen.getByRole('button', { name: 'Tick off Swim with dolphins' });
    expect(ring.hasAttribute('data-bucket-tick-button')).toBe(true);
    expect(ring.querySelector('.bucket-tick .bucket-tick-hint')).toBeTruthy();
    const stub = container.querySelector('[data-bucket-stub]');
    expect(stub.hasAttribute('aria-hidden')).toBe(false);
    expect(stub.querySelector('[data-bucket-perforation]').getAttribute('aria-hidden')).toBe('true');
    fireEvent.click(ring);
    expect(onTick).toHaveBeenCalledTimes(1);
  });

  it('never makes a done thing’s tick a button, nor a ring with nothing to tick it', () => {
    const { container, rerender } = render(<BucketRow item={KISS} editable onTick={() => {}} />);
    expect(screen.queryByRole('button', { name: /^Tick off/ })).toBeNull();
    expect(container.querySelector('[data-bucket-stub]').getAttribute('aria-hidden')).toBe('true');
    rerender(<BucketRow item={DOLPHINS} editable />);
    expect(screen.queryByRole('button', { name: /^Tick off/ })).toBeNull();
    expect(container.querySelector('[data-bucket-stub]').getAttribute('aria-hidden')).toBe('true');
  });
});
