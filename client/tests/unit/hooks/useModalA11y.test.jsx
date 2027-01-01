import React, { useState } from 'react';
import { describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render } from '@testing-library/react';
import useModalA11y from '@/hooks/useModalA11y';

function Dialog({ name, onClose, open = true, children }) {
  const ref = useModalA11y(onClose, { open });
  if (!open) return null;
  return (
    <div ref={ref} role='dialog' aria-label={name}>
      <button>{`${name} first`}</button>
      <button disabled>{`${name} off`}</button>
      <button aria-hidden='true'>{`${name} hidden`}</button>
      {children}
      <button>{`${name} last`}</button>
    </div>
  );
}

const key = (k, extra = {}) => fireEvent.keyDown(document.activeElement || document.body, { key: k, ...extra });

describe('useModalA11y', () => {
  it('focuses the first control and locks the page behind', () => {
    const { getByText, unmount } = render(<Dialog name='Share' onClose={() => {}} />);
    expect(document.activeElement).toBe(getByText('Share first'));
    expect(document.body.style.overflow).toBe('hidden');
    unmount();
    expect(document.body.style.overflow).toBe('');
  });

  it('closes on Escape', () => {
    const onClose = vi.fn();
    render(<Dialog name='Share' onClose={onClose} />);
    key('Escape');
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it('keeps Tab inside, skipping disabled and hidden controls', () => {
    const { getByText } = render(<Dialog name='Share' onClose={() => {}} />);
    getByText('Share last').focus();
    key('Tab');
    expect(document.activeElement).toBe(getByText('Share first'));
    key('Tab', { shiftKey: true });
    expect(document.activeElement).toBe(getByText('Share last'));
  });

  // The browser test run's finding 47 (1 Jan 2027): the share dialog's folded-up rows held its
  // last controls, so Tab from its real last one went out through the map page behind
  describe('skips what Tab can never land on, at both ends', () => {
    function Folded({ children }) {
      const ref = useModalA11y(() => {});
      return (
        <>
          <button>Behind</button>
          <div ref={ref} role='dialog' aria-label='Share'>
            {children}
          </div>
        </>
      );
    }

    // Tab from `last` wraps to `first`, Shift+Tab from `first` to `last`
    const wraps = (getByText, first, last) => {
      getByText(last).focus();
      key('Tab');
      expect(document.activeElement).toBe(getByText(first));
      key('Tab', { shiftKey: true });
      expect(document.activeElement).toBe(getByText(last));
    };

    it('a folded-up row’s body (hidden), as the share dialog’s', () => {
      const { getByText } = render(
        <Folded>
          <div hidden>
            <button>Folded first</button>
          </div>
          <button>Website</button>
          <button>Slideshows</button>
          <div hidden>
            <a href='/x'>Open Europe highlights</a>
            <button>Delete Europe highlights</button>
          </div>
        </Folded>,
      );
      // Opens on the first control that can take the focus, not the folded one before it
      expect(document.activeElement).toBe(getByText('Website'));
      wraps(getByText, 'Website', 'Slideshows');
    });

    it('a closed details’ contents, but not its own summary', () => {
      const { getByText } = render(
        <Folded>
          <button>Top</button>
          <details>
            <summary>Put it on your website</summary>
            <button>Copy the code</button>
            <details open>
              <summary>Inner</summary>
              <button>Deep</button>
            </details>
          </details>
        </Folded>,
      );
      wraps(getByText, 'Top', 'Put it on your website');
    });

    it('an open details’ contents are in', () => {
      const { getByText } = render(
        <Folded>
          <details open>
            <summary>Slideshows</summary>
            <button>Delete Europe highlights</button>
          </details>
        </Folded>,
      );
      wraps(getByText, 'Slideshows', 'Delete Europe highlights');
    });

    it('inside inert or aria-hidden, or out of the tab order', () => {
      const { getByText } = render(
        <Folded>
          <div aria-hidden='true'>
            <button>Drawn only</button>
          </div>
          <button>Start</button>
          <button>End</button>
          <div inert>
            <button>Asleep</button>
          </div>
          <button tabIndex={-2}>Off the order</button>
          <input type='hidden' name='kept' />
        </Folded>,
      );
      expect(document.activeElement).toBe(getByText('Start'));
      wraps(getByText, 'Start', 'End');
    });

    it('switched off, one by one or in a disabled fieldset', () => {
      const { getByText } = render(
        <Folded>
          <button>On</button>
          <button>Also on</button>
          <fieldset disabled>
            <button>Off with its fieldset</button>
          </fieldset>
          <button disabled>Off</button>
        </Folded>,
      );
      wraps(getByText, 'On', 'Also on');
    });

    it('display: none and visibility: hidden, on it or round it', () => {
      const { getByText } = render(
        <Folded>
          <div style={{ display: 'none' }}>
            <button>Gone</button>
          </div>
          <button>Seen</button>
          <button>Seen too</button>
          <div style={{ visibility: 'hidden' }}>
            <button>Invisible</button>
          </div>
          <button style={{ display: 'none' }}>Gone too</button>
        </Folded>,
      );
      expect(document.activeElement).toBe(getByText('Seen'));
      wraps(getByText, 'Seen', 'Seen too');
    });

    it('looks at the controls as they are now, as a row folds open and shut', () => {
      function Rows() {
        const [open, setOpen] = useState(false);
        const ref = useModalA11y(() => {});
        return (
          <div ref={ref} role='dialog' aria-label='Share'>
            <button>Close</button>
            <button onClick={() => setOpen((was) => !was)}>Slideshows</button>
            <div hidden={!open}>
              <button>Delete Europe highlights</button>
            </div>
          </div>
        );
      }
      const { getByText } = render(<Rows />);
      wraps(getByText, 'Close', 'Slideshows');
      act(() => getByText('Slideshows').click());
      wraps(getByText, 'Close', 'Delete Europe highlights');
      act(() => getByText('Slideshows').click());
      wraps(getByText, 'Close', 'Slideshows');
    });

    it('leaves Tab to the browser in the middle, and does nothing with no control to land on', () => {
      const { getByText, rerender } = render(
        <Folded>
          <button>One</button>
          <button>Two</button>
          <button>Three</button>
        </Folded>,
      );
      getByText('Two').focus();
      // Not an end: the browser moves the focus itself, so the key isn't stopped
      expect(fireEvent.keyDown(document.activeElement, { key: 'Tab' })).toBe(true);
      expect(document.activeElement).toBe(getByText('Two'));
      rerender(
        <Folded>
          <div hidden>
            <button>Folded</button>
          </div>
        </Folded>,
      );
      getByText('Behind').focus();
      expect(fireEvent.keyDown(document.activeElement, { key: 'Tab' })).toBe(true);
      expect(document.activeElement).toBe(getByText('Behind'));
    });
  });

  it('only the newest dialog answers Escape and Tab', () => {
    const outerClose = vi.fn();
    const innerClose = vi.fn();
    let setInner;
    function Page() {
      const [inner, set] = useState(false);
      setInner = set;
      return (
        <Dialog name='Share' onClose={outerClose}>
          {inner && <Dialog name='Make owner' onClose={innerClose} />}
        </Dialog>
      );
    }
    const { getByText } = render(<Page />);
    // The confirmation opens from inside the open dialog
    act(() => setInner(true));
    expect(document.activeElement).toBe(getByText('Make owner first'));
    key('Escape');
    expect(innerClose).toHaveBeenCalledTimes(1);
    expect(outerClose).not.toHaveBeenCalled();
    // Tab wraps inside the newest dialog only
    getByText('Make owner last').focus();
    key('Tab');
    expect(document.activeElement).toBe(getByText('Make owner first'));
    act(() => setInner(false));
    key('Escape');
    expect(outerClose).toHaveBeenCalledTimes(1);
    expect(innerClose).toHaveBeenCalledTimes(1);
  });

  it('keeps the page locked until the last dialog closes', () => {
    let setBoth;
    function Page() {
      const [open, set] = useState({ a: true, b: true });
      setBoth = set;
      return (
        <>
          {open.a && <Dialog name='A' onClose={() => {}} />}
          {open.b && <Dialog name='B' onClose={() => {}} />}
        </>
      );
    }
    render(<Page />);
    act(() => setBoth({ a: false, b: true }));
    expect(document.body.style.overflow).toBe('hidden');
    act(() => setBoth({ a: false, b: false }));
    expect(document.body.style.overflow).toBe('');
  });

  it('hands focus back to what opened it, when that is still on the page', () => {
    let setOpen;
    function Page() {
      const [open, set] = useState(false);
      setOpen = set;
      return (
        <>
          <button>Open</button>
          <Dialog name='Share' open={open} onClose={() => {}} />
        </>
      );
    }
    const { getByText } = render(<Page />);
    getByText('Open').focus();
    act(() => setOpen(true));
    expect(document.activeElement).toBe(getByText('Share first'));
    act(() => setOpen(false));
    expect(document.activeElement).toBe(getByText('Open'));
  });

  it('does nothing while closed', () => {
    const onClose = vi.fn();
    render(<Dialog name='Share' open={false} onClose={onClose} />);
    key('Escape');
    expect(onClose).not.toHaveBeenCalled();
    expect(document.body.style.overflow).toBe('');
  });

  it('uses the newest onClose it was given', () => {
    const first = vi.fn();
    const second = vi.fn();
    const { rerender } = render(<Dialog name='Share' onClose={first} />);
    rerender(<Dialog name='Share' onClose={second} />);
    key('Escape');
    expect(first).not.toHaveBeenCalled();
    expect(second).toHaveBeenCalledTimes(1);
  });
});
