// The one question before an upload about photos already on the map (2 Jan 2027, the browser test
// run's finding 33; src/components/photos/DuplicatePhotosAsk.jsx, src/hooks/useDuplicateAsk.js):
// the site's confirm box, answered once, "Add them anyway" or "Skip them" (Escape too).
import React, { useEffect } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import DuplicatePhotosAsk from '@/components/photos/DuplicatePhotosAsk';
import useDuplicateAsk from '@/hooks/useDuplicateAsk';

afterEach(cleanup);

// Asks as soon as it's shown, and hands the answer on
function Asker({ count, total, onAnswer }) {
  const { ask, asking } = useDuplicateAsk();
  useEffect(() => {
    ask(count, total).then(onAnswer);
  }, [ask, count, total, onAnswer]);
  return <DuplicatePhotosAsk asking={asking} />;
}

const dialog = () => document.querySelector('[role="dialog"]');

describe('DuplicatePhotosAsk', () => {
  it('asks in the site’s confirm box, over the page, with "Skip them" focused first', async () => {
    render(<Asker count={3} total={12} onAnswer={() => {}} />);
    await vi.waitFor(() => expect(dialog()).toBeTruthy());
    expect(dialog().getAttribute('aria-modal')).toBe('true');
    // In the page's <body>, whatever it was opened from
    expect(dialog().closest('body')).toBe(document.body);
    expect(screen.getByText('Already on this map')).toBeTruthy();
    expect(screen.getByText('3 of these 12 photos are already on this map. Add them again?')).toBeTruthy();
    expect(document.querySelector('[data-duplicates-others]').textContent).toBe('The other 9 upload either way.');
    await vi.waitFor(() => expect(document.activeElement?.textContent).toBe('Skip them'));
    expect(screen.getByText('Add them anyway')).toBeTruthy();
  });

  it('answers true for "Add them anyway", once, and closes', async () => {
    const onAnswer = vi.fn();
    render(<Asker count={2} total={2} onAnswer={onAnswer} />);
    fireEvent.click(await screen.findByText('Add them anyway'));
    await vi.waitFor(() => expect(onAnswer).toHaveBeenCalledTimes(1));
    expect(onAnswer).toHaveBeenCalledWith(true);
    expect(dialog()).toBeNull();
  });

  it('answers false for "Skip them"', async () => {
    const onAnswer = vi.fn();
    render(<Asker count={2} total={5} onAnswer={onAnswer} />);
    fireEvent.click(await screen.findByText('Skip them'));
    await vi.waitFor(() => expect(onAnswer).toHaveBeenCalledWith(false));
    expect(dialog()).toBeNull();
  });

  it('answers false for Escape, and says "it" for one photo', async () => {
    const onAnswer = vi.fn();
    render(<Asker count={1} total={1} onAnswer={onAnswer} />);
    expect(await screen.findByText('This photo is already on this map. Add it again?')).toBeTruthy();
    expect(screen.getByText('Add it anyway')).toBeTruthy();
    fireEvent.keyDown(document, { key: 'Escape' });
    await vi.waitFor(() => expect(onAnswer).toHaveBeenCalledWith(false));
  });

  it('takes a question left open as "Skip them" when the uploader goes, so nothing waits for ever', async () => {
    const onAnswer = vi.fn();
    const { unmount } = render(<Asker count={1} total={3} onAnswer={onAnswer} />);
    await vi.waitFor(() => expect(dialog()).toBeTruthy());
    unmount();
    await vi.waitFor(() => expect(onAnswer).toHaveBeenCalledWith(false));
  });
});
