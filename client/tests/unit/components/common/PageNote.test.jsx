import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { FaThumbsUp } from 'react-icons/fa';
import PageNote from '@/components/common/PageNote';
import { SiteLookContext } from '@/components/site/siteLook';

// 1 Jan 2027, the user's report: the gifts page's thanks was navy words on a navy card (a bare
// `ticket-edge bg-paper-cream` in the atlas look); then a thumbs up on its left
describe('PageNote', () => {
  const draw = (look, props = {}) =>
    render(
      <SiteLookContext.Provider value={look}>
        <PageNote role='status' data-note='' {...props}>
          Thank you.
        </PageNote>
      </SiteLookContext.Provider>,
    );

  it('is the atlas card, which brings its own ink, in the atlas look', () => {
    const note = draw('atlas').container.querySelector('[data-note]');
    expect(note.className).toContain('atlas-card');
    expect(note.className).not.toContain('bg-paper-cream');
    expect(note.getAttribute('role')).toBe('status');
    expect(note.textContent).toBe('Thank you.');
  });

  it('is the paper ticket in the poster look', () => {
    const note = draw('poster').container.querySelector('[data-note]');
    expect(note.className).toContain('ticket-edge bg-paper-cream');
    expect(note.className).not.toContain('atlas-card');
  });

  it('keeps its own classes beside the box', () => {
    const note = draw('atlas', { className: 'font-medium' }).container.querySelector('[data-note]');
    expect(note.className).toContain('font-medium');
    expect(note.className).toContain('px-6 py-4');
  });

  it('puts an icon in gold on the left, hidden from screen readers, with the words beside it', () => {
    const note = draw('atlas', { icon: <FaThumbsUp /> }).container.querySelector('[data-note]');
    expect(note.className).toContain('grid-cols-[auto_1fr]');
    const icon = note.querySelector('[data-page-note-icon]');
    expect(icon).toBe(note.firstElementChild);
    expect(icon.getAttribute('aria-hidden')).toBe('true');
    expect(icon.className).toContain('text-atlas-gold');
    expect(icon.querySelector('svg')).not.toBeNull();
    expect(note.textContent).toBe('Thank you.');
  });

  it('has no icon or grid without one', () => {
    const note = draw('atlas').container.querySelector('[data-note]');
    expect(note.querySelector('[data-page-note-icon]')).toBeNull();
    expect(note.className).not.toContain('grid-cols');
  });
});
