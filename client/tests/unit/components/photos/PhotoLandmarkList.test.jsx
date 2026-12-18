import React, { useState } from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import PhotoLandmarkList from '@/components/photos/PhotoLandmarkList';
import PhotoLandmarkFields from '@/components/photos/PhotoLandmarkFields';
import { NO_LANDMARK_CHANGES } from '@/utils/photos/photoEditDraft';
import useLandmarks from '@/hooks/useLandmarks';

vi.mock('@/hooks/useLandmarks', () => ({ default: vi.fn() }));
useLandmarks.mockReturnValue({
  landmarks: [
    { id: 'lm-eiffel', name: 'Eiffel Tower' },
    { id: 'lm-louvre', name: 'Louvre' },
    { id: 'lm-arc', name: 'Arc de Triomphe' },
  ],
});

const SUGGESTED = [
  { id: 'lm-eiffel', name: 'Eiffel Tower', confirmed: false, distanceM: 120 },
  { id: 'lm-versailles', name: 'Versailles', confirmed: false, distanceM: 2400 },
];
const CONFIRMED = [{ id: 'lm-louvre', name: 'Louvre', confirmed: true }];

describe('PhotoLandmarkList (to read)', () => {
  it('lists the matches, suggestions with how far off they are, with nothing to change', () => {
    const { container } = render(<PhotoLandmarkList photo={{ id: 'p1', landmarks: [...SUGGESTED, ...CONFIRMED] }} />);
    expect(screen.getByText('Eiffel Tower — suggested (120 m away)')).toBeTruthy();
    expect(screen.getByText('Versailles — suggested (2.4 km away)')).toBeTruthy();
    expect(screen.getByText('Louvre')).toBeTruthy();
    expect(container.querySelector('button, select')).toBeNull();
  });

  it('shows nothing when there are none', () => {
    const { container } = render(<PhotoLandmarkList photo={{ id: 'p1', landmarks: [] }} />);
    expect(container.innerHTML).toBe('');
  });
});

// The edit form's landmarks (19 Dec 2026, the user's wish: "having to press the + icon to save a
// landmark makes no sense … have the save button do all the saving"): changes only the draft
describe('PhotoLandmarkFields', () => {
  function Fields({ landmarks = SUGGESTED, countryCode = 'FR' }) {
    const [draft, setDraft] = useState(NO_LANDMARK_CHANGES);
    return (
      <>
        <PhotoLandmarkFields photoId='p1' landmarks={landmarks} draft={draft} onDraft={setDraft} countryCode={countryCode} />
        <output data-draft={JSON.stringify(draft)} />
      </>
    );
  }
  const draft = () => JSON.parse(document.querySelector('[data-draft]').getAttribute('data-draft'));

  it('lists suggestions with a tick and a cross, and the country’s others in the box, with no plus', () => {
    render(<Fields />);
    expect(screen.getByText('Eiffel Tower — suggested (120 m away)')).toBeTruthy();
    expect(screen.getByRole('button', { name: "That's right: Eiffel Tower" }).className).toContain('rounded-full');
    expect(screen.getByRole('button', { name: 'Remove Eiffel Tower' })).toBeTruthy();
    const options = [...screen.getByLabelText('Add a landmark').querySelectorAll('option')].map((o) => o.textContent);
    expect(options).toContain('Louvre');
    expect(options).not.toContain('Eiffel Tower');
    expect(screen.queryByRole('button', { name: 'Add' })).toBeNull();
    expect(useLandmarks).toHaveBeenCalledWith('FR', { enabled: true });
  });

  it('keeps a landmark chosen in the box in the draft, for Save', () => {
    render(<Fields />);
    fireEvent.change(screen.getByLabelText('Add a landmark'), { target: { value: 'lm-arc' } });
    expect(draft()).toEqual({ remove: [], confirm: [], add: 'lm-arc' });
    // Still there to change
    expect(screen.getByLabelText('Add a landmark').value).toBe('lm-arc');
  });

  it('marks a suggestion right: it shows as the photo’s landmark and the box goes, a photo being at one', () => {
    render(<Fields />);
    fireEvent.change(screen.getByLabelText('Add a landmark'), { target: { value: 'lm-arc' } });
    fireEvent.click(screen.getByRole('button', { name: "That's right: Eiffel Tower" }));
    expect(draft()).toEqual({ remove: [], confirm: ['lm-eiffel'], add: '' });
    expect(screen.getByText('Eiffel Tower')).toBeTruthy();
    expect(screen.queryByLabelText('Add a landmark')).toBeNull();
    // Taken off again, the box is back
    fireEvent.click(screen.getByRole('button', { name: 'Remove Eiffel Tower' }));
    expect(draft()).toEqual({ remove: ['lm-eiffel'], confirm: [], add: '' });
    expect(document.querySelector('[data-photo-landmark="lm-eiffel"]')).toBeNull();
    // The box is back, and offers it again
    expect([...screen.getByLabelText('Add a landmark').querySelectorAll('option')].map((o) => o.textContent)).toContain('Eiffel Tower');
  });

  // 19 Dec 2026, the user's wish: "you can only be at one landmark at once"
  it('offers none to add once the photo has its landmark, and offers them again when it comes off', () => {
    render(<Fields landmarks={CONFIRMED} />);
    expect(screen.getByText('Louvre')).toBeTruthy();
    expect(screen.queryByLabelText('Add a landmark')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'Remove Louvre' }));
    expect(screen.getByText('No landmarks matched yet.')).toBeTruthy();
    expect([...screen.getByLabelText('Add a landmark').querySelectorAll('option')].map((o) => o.textContent)).toContain('Louvre');
  });

  it('asks for no landmarks to choose from with no country', () => {
    render(<Fields landmarks={[]} countryCode='' />);
    expect(useLandmarks).toHaveBeenLastCalledWith('', { enabled: false });
  });
});
