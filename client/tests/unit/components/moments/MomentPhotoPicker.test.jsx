// The map's photos chosen for a moment, a pin's visit or a One Shot's tick
import React, { useState } from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import MomentPhotoPicker from '@/components/moments/MomentPhotoPicker';
import usePhotoPage from '@/hooks/usePhotoPage';

vi.mock('@/hooks/usePhotoPage', () => ({ default: vi.fn() }));
// The photo album opened to choose from (its own tests: tests/unit/components/photos/album/)
vi.mock('@/components/photos/album/AlbumPickerDialog', () => ({
  default: (props) => (
    <div data-stub-picker={JSON.stringify({ source: props.source, max: props.max, photosOnly: props.photosOnly, fullText: props.fullText, trips: props.trips })}>
      <button type='button' onClick={() => props.onChange([...props.chosen, { id: 'p3', thumbUrl: '/p3.webp' }])}>
        Choose Third
      </button>
      <button type='button' onClick={props.onClose}>
        Done choosing
      </button>
    </div>
  ),
}));

const PHOTOS = [
  { id: 'p1', kind: 'PHOTO', caption: 'First', thumbUrl: '/p1.webp' },
  { id: 'v1', kind: 'VIDEO', caption: 'A clip', thumbUrl: '/v1.webp', durationS: 12, videoState: 'READY' },
  { id: 'p2', kind: 'PHOTO', caption: 'Second', thumbUrl: '/p2.webp' },
  { id: 'p3', kind: 'PHOTO', caption: 'Third', thumbUrl: '/p3.webp' },
];

// The picker as a form holds it: `chosen` kept in state, every change seen by `onChange`
function Held({ start = [], onChange = () => {}, ...props }) {
  const [chosen, setChosen] = useState(start);
  return (
    <MomentPhotoPicker
      idPrefix='pick'
      source={{ mapId: 'm1' }}
      chosen={chosen}
      onChange={(next) => {
        setChosen(next);
        onChange(next);
      }}
      {...props}
    />
  );
}

beforeEach(() => {
  vi.clearAllMocks();
  usePhotoPage.mockReturnValue({ photos: PHOTOS, loading: false, error: null, nextCursor: null, loadMore: vi.fn() });
});

describe('MomentPhotoPicker', () => {
  // 15 Dec 2026, the user's wish: "2 containers designed the same for choose from albums and
  // one for upload images"
  it('opens its two ways in from two boxes drawn the same, one at a time', () => {
    const { container } = render(<Held upload={<p>The uploader</p>} />);
    const row = container.querySelector('[data-photo-picker-actions]');
    expect(row.className).toContain('sm:grid-cols-2');
    const boxes = [...row.children];
    expect(boxes.map((el) => el.getAttribute('data-photo-source'))).toEqual(['albums', 'upload']);
    // The same look, the same parts: an icon's well, a name and a line under it
    expect(boxes[0].className).toBe(boxes[1].className);
    const albums = screen.getByRole('button', { name: 'Choose from your albums' });
    const upload = screen.getByRole('button', { name: 'Upload new photos' });
    expect(albums.getAttribute('aria-describedby')).toBeTruthy();
    expect(document.getElementById(albums.getAttribute('aria-describedby')).textContent).toBe('0 of 20 chosen');
    expect(document.getElementById(upload.getAttribute('aria-describedby')).textContent).toBe('From your phone or computer');
    // Neither is a text link: no underline for a focus ring to box in
    expect(albums.className).not.toContain('underline');

    fireEvent.click(albums);
    expect(albums.getAttribute('aria-expanded')).toBe('true');
    expect(albums.getAttribute('aria-controls')).toBe('pick-albums');
    expect(container.querySelector('#pick-albums')).toBeTruthy();
    expect(screen.queryByText('The uploader')).toBeNull();

    fireEvent.click(upload);
    expect(upload.getAttribute('aria-expanded')).toBe('true');
    expect(albums.getAttribute('aria-expanded')).toBe('false');
    expect(container.querySelector('#pick-albums')).toBeNull();
    expect(within(container.querySelector('#pick-upload')).getByText('The uploader')).toBeTruthy();

    // Pressed again, it closes
    fireEvent.click(upload);
    expect(upload.getAttribute('aria-expanded')).toBe('false');
  });

  // The user's report: "the button got this annoying square border around it"
  it('shows no focus ring on a box after a press, until it loses focus', () => {
    render(<Held upload={<p>The uploader</p>} />);
    const albums = screen.getByRole('button', { name: 'Choose from your albums' });
    expect(albums.className).toContain('data-[pointer-focus]:outline-none!');
    fireEvent.pointerDown(albums);
    expect(albums.hasAttribute('data-pointer-focus')).toBe(true);
    fireEvent.blur(albums);
    expect(albums.hasAttribute('data-pointer-focus')).toBe(false);
  });

  it('keeps the uploader mounted, hidden, while the albums show, so an upload carries on', () => {
    const { container } = render(<Held upload={<p>The uploader</p>} />);
    fireEvent.click(screen.getByRole('button', { name: 'Upload new photos' }));
    const part = container.querySelector('#pick-upload');
    fireEvent.click(screen.getByRole('button', { name: 'Choose from your albums' }));
    expect(container.querySelector('#pick-upload')).toBe(part);
    expect(part.hidden).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Upload new photos' }));
    expect(part.hidden).toBe(false);
  });

  // Life's One Shots' dialog (18 Dec 2026, the user's design: "Your photos · 0/5", then "Albums"
  // and "Upload" side by side)
  it('compact: two buttons side by side on every screen, blue, the count by the legend', () => {
    const { container } = render(<Held compact max={5} legend='Your photos' upload={<p>The uploader</p>} />);
    const group = screen.getByRole('group', { name: 'Your photos' });
    expect(group.querySelector('legend').textContent).toBe('Your photos · 0/5');
    expect(within(group).getByText('0 of 5 chosen').getAttribute('aria-live')).toBe('polite');
    const row = container.querySelector('[data-photo-picker-actions]');
    expect(row.className.split(' ')).toEqual(expect.arrayContaining(['grid', 'grid-cols-2']));
    expect(row.className).not.toContain('sm:grid-cols-2');
    expect([...row.children].map((el) => el.getAttribute('data-photo-source'))).toEqual(['albums', 'upload']);
    // No boxes: the site's buttons, named in full, their words short
    expect(container.querySelector('[aria-describedby]')).toBeNull();
    const albums = screen.getByRole('button', { name: 'Choose from your albums' });
    const upload = screen.getByRole('button', { name: 'Upload new photos' });
    expect(albums.textContent).toBe('Albums');
    expect(upload.textContent).toBe('Upload');
    for (const button of [albums, upload]) expect(button.className).toContain('btn-paper');
    // Shaped as the form's fields: rounded rectangles, as tall (the user's wish)
    for (const box of row.children) expect(box.className).toContain('[&>button]:rounded-md! [&>button]:[--btn-pad-y:0.5rem]');

  });

  // 18 Dec 2026, the user's wish: "when i click upload instead of opening it below. can we have a
  // new container over the top, where you can upload 1 or 5 images at once"
  it('compact: “Upload” opens the uploader in a dialog of its own over the form, saying how many are chosen', () => {
    const { container } = render(
      <Held compact max={5} legend='Your photos' fullText='Five at most.' start={[{ id: 'p1', thumbUrl: '/p1.webp' }]} upload={<p>The uploader</p>} />,
    );
    const upload = screen.getByRole('button', { name: 'Upload new photos' });
    expect(upload.hasAttribute('aria-expanded')).toBe(false);
    fireEvent.click(upload);
    const dialog = screen.getByRole('dialog', { name: 'Upload photos' });
    expect(container.contains(dialog)).toBe(false);
    expect(container.querySelector('[data-photo-source-part]')).toBeNull();
    expect(within(dialog).getByText('The uploader')).toBeTruthy();
    expect(within(dialog).getByRole('status').textContent).toBe('1 of 5 chosen');
    expect(within(dialog).queryByText('Five at most.')).toBeNull();
    // Still blue: a dialog, not a part that opens below
    expect(upload.className).toContain('btn-paper');
    fireEvent.click(within(dialog).getByRole('button', { name: 'Done' }));
    expect(screen.queryByRole('dialog', { name: 'Upload photos' })).toBeNull();
  });

  it('compact: the upload dialog says so once every photo it can have is chosen', () => {
    const five = [1, 2, 3, 4, 5].map((n) => ({ id: `p${n}`, thumbUrl: `/p${n}.webp` }));
    render(<Held compact max={5} legend='Your photos' fullText='Five at most.' start={five} upload={<p>The uploader</p>} />);
    fireEvent.click(screen.getByRole('button', { name: 'Upload new photos' }));
    const dialog = screen.getByRole('dialog', { name: 'Upload photos' });
    expect(within(dialog).getByRole('status').textContent).toBe('5 of 5 chosen');
    expect(within(dialog).getByText('Five at most.')).toBeTruthy();
    fireEvent.click(within(dialog).getByRole('button', { name: 'Close' }));
    expect(screen.queryByRole('dialog', { name: 'Upload photos' })).toBeNull();
  });

  // 18 Dec 2026, the user's wish: "can it open albums in a new container. if it can open the album
  // container we already have in the menu bar that would be great"
  it('compact: “Albums” opens the photo album over the form to choose in, never a list of its own', async () => {
    const onChange = vi.fn();
    const { container } = render(
      <Held compact max={5} legend='Your photos' photosOnly fullText='Five at most.' trips={[{ id: 't1' }]} onChange={onChange} upload={<p>The uploader</p>} />,
    );
    fireEvent.click(screen.getByRole('button', { name: 'Choose from your albums' }));
    const picker = await screen.findByRole('button', { name: 'Choose Third' });
    expect(JSON.parse(picker.parentElement.getAttribute('data-stub-picker'))).toEqual({ source: { mapId: 'm1' }, max: 5, photosOnly: true, fullText: 'Five at most.', trips: [{ id: 't1' }] });
    expect(container.querySelector('#pick-albums')).toBeNull();
    expect(usePhotoPage).not.toHaveBeenCalledWith(expect.objectContaining({ enabled: true }));
    fireEvent.click(picker);
    expect(onChange).toHaveBeenLastCalledWith([{ id: 'p3', thumbUrl: '/p3.webp' }]);
    expect(screen.getByRole('group', { name: 'Your photos' }).querySelector('legend').textContent).toBe('Your photos · 1/5');
    fireEvent.click(screen.getByRole('button', { name: 'Done choosing' }));
    expect(screen.queryByRole('button', { name: 'Choose Third' })).toBeNull();
  });

  it('has only the albums’ box without an uploader', () => {
    const { container } = render(<Held />);
    const row = container.querySelector('[data-photo-picker-actions]');
    expect(row.className).not.toContain('sm:grid-cols-2');
    expect([...row.children].map((el) => el.getAttribute('data-photo-source'))).toEqual(['albums']);
    expect(screen.queryByRole('button', { name: 'Upload new photos' })).toBeNull();
  });

  it('offers the map’s photos and videos, up to its most', () => {
    const onChange = vi.fn();
    render(<Held onChange={onChange} max={2} fullText='Two at most.' />);
    expect(screen.getByRole('group', { name: 'Photos' })).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Choose from your albums' }));
    expect(screen.getAllByRole('button', { pressed: false })).toHaveLength(4);
    fireEvent.click(screen.getByRole('button', { name: 'First' }));
    fireEvent.click(screen.getByRole('button', { name: /A clip/ }));
    expect(onChange).toHaveBeenLastCalledWith([expect.objectContaining({ id: 'p1' }), expect.objectContaining({ id: 'v1' })]);
    expect(screen.getByText('2 of 2 chosen')).toBeTruthy();
    expect(screen.getByRole('button', { name: 'Second' }).disabled).toBe(true);
    expect(screen.getByText('Two at most.')).toBeTruthy();
  });

  // 21 Dec 2026, the user's wish: "The border for all photos is white"
  it('frames every photo in white, a chosen one and the card’s cover with a white ring, never gold, never cream or red', () => {
    const white = (tile) => {
      expect(tile.className.split(' ')).toEqual(expect.arrayContaining(['border-4', 'border-photo-white', 'bg-photo-white']));
      expect(tile.className).not.toMatch(/border-poster|bg-poster-cream/);
    };
    render(<Held start={[{ id: 'p1', thumbUrl: '/p1.webp' }, { id: 'p2', thumbUrl: '/p2.webp' }]} coverLabel='On the card' />);
    // The chosen strip, the card's cover ringed
    const strip = screen.getByRole('list', { name: 'Chosen photos' });
    const cover = strip.querySelector('[data-cover-photo]');
    const second = screen.getByRole('button', { name: 'Put photo 2 on the card' });
    white(cover);
    white(second);
    expect(cover.className.split(' ')).toContain('ring-photo-white');
    expect(second.className.split(' ')).not.toContain('ring-photo-white');
    // The album's photos to choose, a chosen one ringed
    fireEvent.click(screen.getByRole('button', { name: 'Choose from your albums' }));
    const chosen = screen.getByRole('button', { name: 'First' });
    const open = screen.getByRole('button', { name: 'Third' });
    white(chosen);
    white(open);
    expect(chosen.className.split(' ')).toContain('ring-photo-white');
    expect(open.className).not.toContain('ring-2');
  });

  // Life's One Shots (26 Nov 2026): photos of you with it, the first on its card
  it('can leave videos out, name the set, and put any chosen photo first, on the card', () => {
    const onChange = vi.fn();
    const { container } = render(
      <Held
        onChange={onChange}
        start={[
          { id: 'p1', thumbUrl: '/p1.webp' },
          { id: 'p2', thumbUrl: '/p2.webp' },
          { id: 'p3', thumbUrl: '/p3.webp' },
        ]}
        photosOnly
        coverLabel='On the card'
        legend='Photos of you with it'
      />,
    );
    expect(screen.getByRole('group', { name: 'Photos of you with it' })).toBeTruthy();
    const strip = screen.getByRole('list', { name: 'Chosen photos' });
    expect(strip.querySelector('[data-cover-photo]').textContent).toBe('On the card');
    expect(strip.querySelector('[data-cover-photo] img').getAttribute('src')).toBe('/p1.webp');
    fireEvent.click(screen.getByRole('button', { name: 'Put photo 3 on the card' }));
    expect(onChange).toHaveBeenLastCalledWith([{ id: 'p3', thumbUrl: '/p3.webp' }, { id: 'p1', thumbUrl: '/p1.webp' }, { id: 'p2', thumbUrl: '/p2.webp' }]);
    expect(container.querySelector('[data-cover-photo] img').getAttribute('src')).toBe('/p3.webp');

    fireEvent.click(screen.getByRole('button', { name: 'Choose from your albums' }));
    expect(screen.queryByRole('button', { name: /A clip/ })).toBeNull();
    expect(screen.getAllByRole('button', { pressed: true })).toHaveLength(3);
  });

  // 19 Dec 2026, the user's report: "The image added is tiny. Has the wrong colour background. And
  // i dont see why we need that text saying on the card"
  it('compact (Life’s One Shots), shows the chosen photos bigger in white frames, “On the card” for screen readers only', () => {
    const onChange = vi.fn();
    render(
      <Held
        onChange={onChange}
        start={[
          { id: 'p1', thumbUrl: '/p1.webp' },
          { id: 'p2', thumbUrl: '/p2.webp' },
        ]}
        photosOnly
        coverLabel='On the card'
        legend='Your photos'
        compact
        max={5}
      />,
    );
    const strip = screen.getByRole('list', { name: 'Chosen photos' });
    // Three to a row, as the dialog's own list of them
    expect(strip.className).toContain('grid-cols-3');
    expect(strip.className).not.toContain('grid-cols-5');
    const cover = strip.querySelector('[data-cover-photo]');
    const other = screen.getByRole('button', { name: 'Put photo 2 on the card' });
    for (const tile of [cover, other]) {
      expect(tile.className).toContain('border-photo-white');
      expect(tile.className).not.toContain('bg-poster-cream');
      expect(tile.className).not.toContain('border-poster-red');
    }
    // The words are there, but not to see
    const words = within(cover).getByText('On the card');
    expect(words.className).toBe('sr-only');
    expect(strip.querySelector('.bg-poster-red')).toBeNull();
    // A press still puts another first
    fireEvent.click(other);
    expect(onChange).toHaveBeenLastCalledWith([{ id: 'p2', thumbUrl: '/p2.webp' }, { id: 'p1', thumbUrl: '/p1.webp' }]);
  });
});
