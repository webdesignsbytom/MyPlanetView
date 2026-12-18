import React, { useState } from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import PhotoTagList from '@/components/photos/PhotoTagList';
import PhotoTagFields from '@/components/photos/PhotoTagFields';

const tagNames = () => [...document.querySelectorAll('[data-photo-tag]')].map((li) => li.getAttribute('data-photo-tag'));

// 15 Dec 2026, the user's wish: in the photo viewer, "display and image tags and allow people to add new tags"
describe('PhotoTagList (to read)', () => {
  it('shows the tags with nothing to change, and nothing at all when there are none', () => {
    const { container, rerender } = render(<PhotoTagList photo={{ id: 'p1', tags: ['sunset', 'boat trip'] }} />);
    expect(screen.getByRole('heading', { name: 'Tags' })).toBeTruthy();
    expect(tagNames()).toEqual(['sunset', 'boat trip']);
    expect(container.querySelector('input')).toBeNull();
    expect(container.querySelector('button')).toBeNull();
    rerender(<PhotoTagList photo={{ id: 'p1', tags: [] }} />);
    expect(container.querySelector('[data-photo-tags]')).toBeNull();
  });
});

// The edit form's tags (19 Dec 2026, the user's wishes): nothing saved here, Save sends them; several
// typed at once, parted by commas
describe('PhotoTagFields', () => {
  // The form keeps the list and what's being typed
  function Fields({ start = [] }) {
    const [tags, setTags] = useState(start);
    const [typing, setTyping] = useState('');
    return (
      <>
        <PhotoTagFields photoId='p1' tags={tags} onTags={setTags} typing={typing} onTyping={setTyping} />
        <output data-kept={tags.join('|')} data-typing={typing} />
      </>
    );
  }
  const kept = () => document.querySelector('[data-kept]');
  const box = () => screen.getByLabelText('Add tags, separated by commas');

  it('turns each comma into a tag as it’s typed, the rest still being typed', () => {
    render(<Fields />);
    expect(box().getAttribute('placeholder')).toBe('Add tags, separated by commas');
    fireEvent.change(box(), { target: { value: 'beach' } });
    expect(kept().getAttribute('data-kept')).toBe('');
    fireEvent.change(box(), { target: { value: 'beach,' } });
    expect(kept().getAttribute('data-kept')).toBe('beach');
    expect(box().value).toBe('');
    // A list pasted in one go
    fireEvent.change(box(), { target: { value: 'tag, #othertag,  boat trip, sun' } });
    expect(kept().getAttribute('data-kept')).toBe('beach|tag|othertag|boat trip');
    expect(box().value).toBe('sun');
    expect(tagNames()).toEqual(['beach', 'tag', 'othertag', 'boat trip']);
  });

  it('drops the space typed after a comma, keeping the ones inside a tag', () => {
    render(<Fields />);
    fireEvent.change(box(), { target: { value: 'sunset,' } });
    fireEvent.change(box(), { target: { value: ' ' } });
    expect(box().value).toBe('');
    fireEvent.change(box(), { target: { value: ' boat trip' } });
    expect(box().value).toBe('boat trip');
    expect(kept().getAttribute('data-typing')).toBe('boat trip');
  });

  it('makes the rest a tag with Enter, never twice whatever its capitals, and never sends the form', () => {
    let sent = 0;
    render(
      <form
        onSubmit={(e) => {
          e.preventDefault();
          sent += 1;
        }}
      >
        <Fields start={['Sunset']} />
      </form>,
    );
    fireEvent.change(box(), { target: { value: 'sunset, harbour' } });
    fireEvent.keyDown(box(), { key: 'Enter' });
    expect(kept().getAttribute('data-kept')).toBe('Sunset|harbour');
    expect(box().value).toBe('');
    expect(sent).toBe(0);
  });

  it('takes a tag off with its cross, saving nothing', () => {
    render(<Fields start={['sunset', 'boat trip']} />);
    fireEvent.click(screen.getByLabelText('Take the tag sunset off'));
    expect(kept().getAttribute('data-kept')).toBe('boat trip');
  });

  it('says “No tags yet.” on the heading’s row, at its far right, and nothing there once it has some', () => {
    const { container } = render(<Fields />);
    const note = container.querySelector('[data-no-photo-tags]');
    expect(note.textContent).toBe('No tags yet.');
    expect(note.className).toContain('text-right');
    expect(note.parentElement).toBe(screen.getByRole('heading', { name: 'Tags' }).parentElement);
    fireEvent.change(box(), { target: { value: 'sunset,' } });
    expect(container.querySelector('[data-no-photo-tags]')).toBeNull();
  });

  it('takes no more once it has 20', () => {
    render(<Fields start={Array.from({ length: 20 }, (_, i) => `t${i}`)} />);
    expect(screen.queryByLabelText('Add tags, separated by commas')).toBeNull();
    expect(screen.getByText('That’s 20, the most one photo can have.')).toBeTruthy();
  });

  it('has no plus button: the form’s Save adds them', () => {
    render(<Fields />);
    expect(screen.queryByLabelText('Add this tag')).toBeNull();
    expect(document.querySelectorAll('button')).toHaveLength(0);
  });
});
