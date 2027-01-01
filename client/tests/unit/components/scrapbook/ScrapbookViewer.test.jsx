// One scrapbook page open, turning to the next or the one before (components/scrapbook/
// ScrapbookViewer.jsx; 24 Dec 2026, the user's wish: "click next and previous to see the other ones
// in the list and have a page turning animation like in the passport on the passport page").
import React, { useState } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import ScrapbookViewer from '@/components/scrapbook/ScrapbookViewer';
import { downloadPageImage } from '@/utils/scrapbook/pageImage';

// The picture's drawing is the library's (tests/unit/utils/scrapbook/pageImage.test.js has its rules)
vi.mock('@/utils/scrapbook/pageImage', () => ({ downloadPageImage: vi.fn(async () => {}) }));

const SIGHTS = [
  { id: 'a', name: 'Alhambra' },
  { id: 'b', name: 'Big Ben' },
  { id: 'c', name: 'Colosseum' },
];
const renderPage = (page) => <article data-page={page.id}>{page.name}</article>;

function Viewer({ start = 1, onBack = () => {} }) {
  const [index, setIndex] = useState(start);
  return <ScrapbookViewer pages={SIGHTS} index={index} onIndex={setIndex} onBack={onBack} renderPage={renderPage} />;
}

const pages = () => [...document.querySelectorAll('[data-page]')].map((p) => p.getAttribute('data-page'));
const stage = () => document.querySelector('.scrap-turn-stage');
const at = () => document.querySelector('[data-scrapbook-at]').textContent;

// The device's settings: reduced motion, and a phone (or a touch screen)
function device({ reduced = false, phone = false } = {}) {
  window.matchMedia = vi.fn((query) => ({ matches: query.includes('reduced-motion') ? reduced : phone, media: query }));
}

afterEach(() => {
  delete window.matchMedia;
  vi.useRealTimers();
  downloadPageImage.mockReset();
});

describe('ScrapbookViewer', () => {
  it('downloads the page open as a picture, named after it', async () => {
    render(<Viewer />);
    await act(async () => fireEvent.click(screen.getByText('Download page')));
    await vi.waitFor(() => expect(downloadPageImage).toHaveBeenCalledTimes(1));
    const [sheet, name] = downloadPageImage.mock.calls[0];
    expect(sheet.getAttribute('data-page')).toBe('b');
    expect(name).toBe('Big Ben');
    await vi.waitFor(() => expect(screen.getByText('Download page').closest('button').disabled).toBe(false));
    expect(document.querySelector('[data-scrapbook-viewer] [role="alert"]')).toBeNull();
  });

  it('says when the picture couldn’t be made, till the page is turned', async () => {
    downloadPageImage.mockRejectedValueOnce(new Error('No picture'));
    render(<Viewer />);
    await act(async () => fireEvent.click(screen.getByText('Download page')));
    await vi.waitFor(() => expect(screen.getByText('The picture of this page couldn’t be made. Try again.')).toBeTruthy());
    fireEvent.click(screen.getAllByText('Next page')[0]);
    expect(screen.queryByText('The picture of this page couldn’t be made. Try again.')).toBeNull();
  });

  it('shows the page open, where it is in the list, and is focused as it opens', () => {
    render(<Viewer />);
    expect(pages()).toEqual(['b']);
    expect(at()).toBe('Page 2 of 3: Big Ben');
    expect(document.activeElement).toBe(document.querySelector('[data-scrapbook-viewer]'));
    expect(screen.getByRole('navigation', { name: 'Scrapbook pages' })).toBeTruthy();
  });

  it('turns no further than the first page or the last', () => {
    render(<Viewer start={0} />);
    for (const button of screen.getAllByText('Previous page')) expect(button.closest('button').disabled).toBe(true);
    fireEvent.click(screen.getAllByText('Next page')[0]);
    fireEvent.click(screen.getAllByText('Next page')[1]);
    expect(at()).toBe('Page 3 of 3: Colosseum');
    for (const button of screen.getAllByText('Next page')) expect(button.closest('button').disabled).toBe(true);
  });

  it('goes back to the cards from the top or the foot', () => {
    const onBack = vi.fn();
    render(<Viewer onBack={onBack} />);
    const backs = screen.getAllByText('Back to all pages');
    expect(backs).toHaveLength(2);
    fireEvent.click(backs[0]);
    fireEvent.click(backs[1]);
    expect(onBack).toHaveBeenCalledTimes(2);
  });

  it('turns a page over on a wide screen: the page left turns away over the next, then is gone', () => {
    vi.useFakeTimers();
    device();
    render(<Viewer />);
    fireEvent.click(screen.getAllByText('Next page')[0]);
    expect(stage().getAttribute('data-turn')).toBe('turn');
    expect(stage().getAttribute('data-dir')).toBe('next');
    // The new page under, the page left on top turning away, hidden from screen readers
    expect(pages()).toEqual(['c', 'b']);
    const left = document.querySelector('[data-page="b"]').parentElement;
    expect(left.getAttribute('data-role')).toBe('sheet');
    expect(left.getAttribute('aria-hidden')).toBe('true');
    expect(left.hasAttribute('inert')).toBe(true);
    expect(document.querySelector('[data-page="c"]').parentElement.getAttribute('data-role')).toBe('under');
    act(() => vi.advanceTimersByTime(700));
    expect(pages()).toEqual(['c']);
    expect(stage().hasAttribute('data-turn')).toBe(false);
  });

  it('turns back with the page before turning in over the one left', () => {
    vi.useFakeTimers();
    device();
    render(<Viewer />);
    fireEvent.click(screen.getAllByText('Previous page')[0]);
    expect(stage().getAttribute('data-dir')).toBe('previous');
    expect(document.querySelector('[data-page="a"]').parentElement.getAttribute('data-role')).toBe('sheet');
    expect(document.querySelector('[data-page="b"]').parentElement.getAttribute('data-role')).toBe('under');
    act(() => vi.advanceTimersByTime(700));
    expect(pages()).toEqual(['a']);
  });

  it('slides on a phone, and just changes the page with reduced motion', () => {
    device({ phone: true });
    const { unmount } = render(<Viewer />);
    fireEvent.click(screen.getAllByText('Next page')[0]);
    expect(stage().getAttribute('data-turn')).toBe('slide');
    unmount();
    device({ reduced: true });
    render(<Viewer />);
    fireEvent.click(screen.getAllByText('Next page')[0]);
    expect(stage().hasAttribute('data-turn')).toBe(false);
    expect(pages()).toEqual(['c']);
  });

  it('turns with the arrow keys, but not from a field or while a photo is open full screen', () => {
    render(
      <>
        <Viewer />
        <input aria-label='A field' />
      </>,
    );
    fireEvent.keyDown(document.body, { key: 'ArrowRight' });
    expect(at()).toBe('Page 3 of 3: Colosseum');
    fireEvent.keyDown(screen.getByLabelText('A field'), { key: 'ArrowLeft' });
    expect(at()).toBe('Page 3 of 3: Colosseum');
    const dialog = document.createElement('div');
    dialog.setAttribute('aria-modal', 'true');
    document.body.append(dialog);
    fireEvent.keyDown(document.body, { key: 'ArrowLeft' });
    expect(at()).toBe('Page 3 of 3: Colosseum');
    dialog.remove();
    fireEvent.keyDown(document.body, { key: 'ArrowLeft' });
    expect(at()).toBe('Page 2 of 3: Big Ben');
  });
});
