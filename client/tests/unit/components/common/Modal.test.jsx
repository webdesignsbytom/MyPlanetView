import React, { useState } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import Modal from '@/components/common/Modal';
import { SiteLookContext } from '@/components/site/siteLook';
import { lockBodyScroll } from '@/utils/layout/bodyScrollLock';

const open = (props = {}) => {
  const onClose = vi.fn();
  const view = render(
    <Modal title='Travel Desk' onClose={onClose} {...props}>
      <button type='button'>First</button>
      <button type='button'>Second</button>
    </Modal>,
  );
  const dialog = document.querySelector('[role="dialog"]');
  return { onClose, dialog, backdrop: dialog.parentElement, ...view };
};

afterEach(() => {
  document.body.style.overflow = '';
});

describe('Modal', () => {
  it('is a modal dialog named by its title strip', () => {
    const { dialog } = open();
    expect(dialog.getAttribute('aria-modal')).toBe('true');
    const heading = document.getElementById(dialog.getAttribute('aria-labelledby'));
    expect(heading.textContent).toBe('Travel Desk');
    expect(heading.tagName).toBe('H2');
  });

  // The photo viewer (15 Dec 2026, the user's wish: "get rid of the top row entirely")
  it('bare: no title strip, the title for screen readers, the close stamp alone in the corner and focused first', () => {
    const { dialog, onClose } = open({ bare: true });
    expect(dialog.querySelector('header')).toBeNull();
    const heading = document.getElementById(dialog.getAttribute('aria-labelledby'));
    expect(heading.textContent).toBe('Travel Desk');
    expect(heading.className).toContain('sr-only');
    expect(dialog.className).toContain('relative');
    expect(dialog.className).toContain('grid-rows-[minmax(0,1fr)]');
    const corner = dialog.querySelector('[data-modal-close]');
    expect(corner.className).toContain('absolute');
    expect(corner.className).toContain('right-4 top-4');
    expect(document.activeElement).toBe(corner.querySelector('button'));
    fireEvent.click(corner.querySelector('button'));
    expect(onClose).toHaveBeenCalled();
  });

  // Life's One Shots' dialog (18 Dec 2026, the user's design: the photo across the top, its name on it)
  it('hero: no title strip, the body starts with the hero edge to edge, its title the dialog’s name, the close stamp over it, fixed in its corner, and focused first', () => {
    const hero = vi.fn((titleId) => (
      <div data-test-hero=''>
        <h2 id={titleId}>On the photo</h2>
      </div>
    ));
    const { dialog, onClose } = open({ hero });
    expect(dialog.querySelector('header')).toBeNull();
    expect(dialog.className).toContain('grid-rows-[minmax(0,1fr)]');
    // The hero's own heading names the dialog, and there's no second, hidden title
    expect(hero).toHaveBeenCalledWith(dialog.getAttribute('aria-labelledby'));
    expect(document.getElementById(dialog.getAttribute('aria-labelledby')).textContent).toBe('On the photo');
    expect(dialog.querySelectorAll('h2')).toHaveLength(1);
    // First in the body, out over its padding at both sides, with no room above it
    const body = dialog.querySelector('[data-modal-body]');
    const wrap = body.firstElementChild;
    expect(wrap.hasAttribute('data-modal-hero')).toBe(true);
    expect(wrap.className.split(' ')).toContain('-mx-5');
    expect(body.className.split(' ')).toEqual(expect.arrayContaining(['px-5', 'pt-0']));
    expect(body.className).not.toContain('sideways:pt-3');
    expect(wrap.querySelector('[data-test-hero]')).toBeTruthy();
    // The close stamp in the dialog's top right corner, over the hero, never in the body that
    // scrolls, so it stays put (18 Dec 2026, the user's wish); first in the dialog
    expect(wrap.querySelector('[data-modal-close]')).toBeNull();
    const corner = dialog.firstElementChild;
    expect(corner.hasAttribute('data-modal-close')).toBe(true);
    expect(corner.className).toContain('absolute right-3 top-3 z-10');
    expect(body.contains(corner)).toBe(false);
    expect(document.activeElement).toBe(corner.querySelector('button'));
    fireEvent.click(corner.querySelector('button'));
    expect(onClose).toHaveBeenCalled();
  });

  // The year in travel (29 Dec 2026, the user's wish): the whole screen on a phone; other fill dialogs keep their room
  it('phoneFull: on a phone the whole screen, square-cornered, with room round it beyond', () => {
    const full = open({ phoneFull: true, fill: true });
    expect(full.backdrop.className.split(' ')).toEqual(expect.arrayContaining(['nophone:px-4', 'nophone:py-6']));
    expect(full.backdrop.className.split(' ')).not.toContain('p-3');
    expect(full.dialog.className.split(' ')).toEqual(expect.arrayContaining(['phone:rounded-none', 'phone:h-full']));
    full.unmount();
    const usual = open({ fill: true });
    expect(usual.backdrop.className.split(' ')).toContain('p-3');
    expect(usual.dialog.className).not.toContain('rounded-none');
  });

  // The photo viewer (17 Dec 2026, the user's wishes: "we need to stop having all this empty space",
  // "the buttons are not evenly aligned vertically")
  it('fit: no width of its own, as big as what is in it, 1rem inside all round, its close stamp in the photo area’s corner', () => {
    const { dialog, backdrop } = open({ fit: true, bare: true });
    expect(dialog.className.split(' ')).not.toContain('w-full');
    expect(dialog.className).not.toMatch(/max-w-(lg|2xl|4xl|6xl)/);
    expect(dialog.className).toContain('max-w-full');
    expect(dialog.className).toContain('max-h-full');
    // On a phone the whole screen, square-cornered, nothing round it (29 Dec 2026); room round it beyond
    const room = backdrop.className.split(' ');
    expect(room).toEqual(expect.arrayContaining(['nophone:px-4', 'nophone:py-6']));
    expect(room).not.toContain('p-3');
    expect(dialog.className.split(' ')).toContain('phone:rounded-none');
    // As much room under the last row as over the first, and at the sides
    const body = dialog.querySelector('[data-modal-body]').className.split(' ');
    for (const name of ['px-4', 'pt-4', 'pb-4', 'sideways:pt-3', 'sideways:pb-3']) expect(body).toContain(name);
    expect(body).not.toContain('pb-6');
    // 0.5rem in from the photo area's corner (1rem in; 0.75rem down on a phone held sideways)
    expect(dialog.querySelector('[data-modal-close]').className).toContain('right-6 top-6 sideways:top-5');
  });

  // 22 Dec 2026, the user's wish: the year in travel's Back and Next at the bottom on a phone
  it('stretchBody: on a phone, the body’s content at least as tall as the body; not otherwise', () => {
    const bodyOf = (view) => view.dialog.querySelector('[data-modal-body]').className.split(' ');
    const stretched = open({ fill: true, stretchBody: true });
    expect(bodyOf(stretched)).toContain('phone:grid-rows-[1fr]');
    stretched.unmount();
    expect(bodyOf(open({ fill: true }))).not.toContain('phone:grid-rows-[1fr]');
  });

  it('comes in five widths', () => {
    for (const [props, width] of [
      // The trip planner's narrow card (19 Dec 2026, the user's design)
      [{ narrow: true }, 'max-w-md'],
      [{}, 'max-w-lg'],
      [{ roomy: true }, 'max-w-2xl'],
      [{ wide: true }, 'max-w-4xl'],
      [{ widest: true }, 'max-w-6xl'],
    ]) {
      const { dialog, unmount } = open(props);
      expect(dialog.className).toContain(width);
      unmount();
    }
  });

  it('is never taller than the screen: the title stays and the body scrolls inside', () => {
    const { dialog, backdrop } = open();
    expect(dialog.className).toContain('max-h-full');
    expect(dialog.className).toContain('overflow-hidden');
    expect(dialog.className).toContain('grid-rows-[auto_minmax(0,1fr)]');
    const body = dialog.children[1];
    expect(body.className).toContain('overflow-y-auto');
    expect(body.className).toContain('overscroll-contain');
    // the dimmed page behind it doesn't scroll (a press on its scrollbar closed the dialog)
    expect(backdrop.className).not.toContain('overflow-y-auto');
    expect(backdrop.className).toContain('fixed');
    expect(backdrop.className).toContain('bg-scrim');
  });

  // 17 Dec 2026, the user's wish: the share dialog's loading box as big as the open dialog
  it('fixedBody: the body is one row of the given size that never scrolls', () => {
    const { dialog, unmount } = open({ fixedBody: 'grid-rows-[minmax(0,20rem)]' });
    const body = dialog.querySelector('[data-modal-body]');
    expect(body.className).toContain('grid-rows-[minmax(0,20rem)]');
    expect(body.className).toContain('overflow-hidden');
    expect(body.className).not.toContain('overflow-y-auto');
    expect(body.className).not.toContain('content-start');
    unmount();
    const plain = open().dialog.querySelector('[data-modal-body]');
    expect(plain.className).toContain('overflow-y-auto');
    expect(plain.className).toContain('content-start');
  });

  it('is narrow by default, wide when asked, and fills a phone with `fill`', () => {
    expect(open().dialog.className).toContain('max-w-lg');
    document.body.innerHTML = '';
    const wide = open({ wide: true, fill: true });
    expect(wide.dialog.className).toContain('max-w-4xl');
    expect(wide.dialog.className).toContain('phone:h-full');
    expect(wide.backdrop.className).toContain('p-3');
  });

  it('focuses its first control when it opens', () => {
    open();
    // the close stamp comes first, in the title strip
    expect(document.activeElement.getAttribute('aria-label')).toBe('Close');
  });

  it('closes on Escape, on its close stamp and on a press on the dimmed page, never on one inside', () => {
    const { onClose, dialog, backdrop } = open();
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(onClose).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByLabelText('Close'));
    expect(onClose).toHaveBeenCalledTimes(2);
    fireEvent.mouseDown(backdrop);
    expect(onClose).toHaveBeenCalledTimes(3);
    fireEvent.mouseDown(dialog);
    fireEvent.mouseDown(screen.getByText('First'));
    expect(onClose).toHaveBeenCalledTimes(3);
  });

  it('with `closeOutside` false, a press on the dimmed page leaves it open; Escape and the stamp still close it', () => {
    const { onClose, backdrop } = open({ closeOutside: false });
    fireEvent.mouseDown(backdrop);
    expect(onClose).not.toHaveBeenCalled();
    fireEvent.keyDown(document, { key: 'Escape' });
    fireEvent.click(screen.getByLabelText('Close'));
    expect(onClose).toHaveBeenCalledTimes(2);
  });

  it('keeps Tab inside the dialog', () => {
    open();
    const second = screen.getByText('Second');
    second.focus();
    fireEvent.keyDown(document, { key: 'Tab' });
    expect(document.activeElement.getAttribute('aria-label')).toBe('Close');
    fireEvent.keyDown(document, { key: 'Tab', shiftKey: true });
    expect(document.activeElement).toBe(second);
  });

  it('locks the page behind it and lets it go when it closes', () => {
    document.body.style.overflow = 'auto';
    const { unmount } = open();
    expect(document.body.style.overflow).toBe('hidden');
    unmount();
    expect(document.body.style.overflow).toBe('auto');
  });

  it('hands focus back to what opened it', () => {
    function Opener() {
      const [shown, setShown] = useState(false);
      return (
        <>
          <button type='button' onClick={() => setShown(true)}>
            Open it
          </button>
          {shown ? (
            <Modal title='Box' onClose={() => setShown(false)}>
              <p>Inside</p>
            </Modal>
          ) : null}
        </>
      );
    }
    render(<Opener />);
    const opener = screen.getByText('Open it');
    opener.focus();
    fireEvent.click(opener);
    expect(document.activeElement).not.toBe(opener);
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(document.activeElement).toBe(opener);
  });

  it('answers Escape only in the newest of two open dialogs', () => {
    const outer = vi.fn();
    const inner = vi.fn();
    render(
      <>
        <Modal title='Share' onClose={outer}>
          <p>Share</p>
        </Modal>
        <Modal title='Make owner' onClose={inner}>
          <p>Sure?</p>
        </Modal>
      </>,
    );
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(inner).toHaveBeenCalledTimes(1);
    expect(outer).not.toHaveBeenCalled();
  });
});

describe('the counted scroll lock, as dialogs use it', () => {
  it('keeps the page locked until the last of two dialogs closes, whichever closes first', () => {
    document.body.style.overflow = 'scroll';
    const first = lockBodyScroll();
    const second = lockBodyScroll();
    expect(document.body.style.overflow).toBe('hidden');
    // the outer one's clean-up ran first (the share dialog and its confirmation)
    first();
    expect(document.body.style.overflow).toBe('hidden');
    second();
    expect(document.body.style.overflow).toBe('scroll');
  });

  it('counts a release only once', () => {
    document.body.style.overflow = '';
    const first = lockBodyScroll();
    const second = lockBodyScroll();
    first();
    first();
    expect(document.body.style.overflow).toBe('hidden');
    second();
    expect(document.body.style.overflow).toBe('');
  });

  it('leaves the page scrollable when two modals close together', () => {
    document.body.style.overflow = 'visible';
    function Pair() {
      const [shown, setShown] = useState(true);
      return shown ? (
        <>
          <Modal title='Share' onClose={() => setShown(false)}>
            <p>Outer</p>
          </Modal>
          <Modal title='Confirm' onClose={() => setShown(false)}>
            <p>Inner</p>
          </Modal>
        </>
      ) : null;
    }
    render(<Pair />);
    expect(document.body.style.overflow).toBe('hidden');
    act(() => {
      fireEvent.keyDown(document, { key: 'Escape' });
    });
    expect(document.querySelector('[role="dialog"]')).toBeNull();
    expect(document.body.style.overflow).toBe('visible');
  });
});

// Every page's dialogs in the site's atlas look, the map's too (4 Dec 2026, the user's wish)
describe('Modal in the atlas look', () => {
  it('is the atlas card, its title in gold capitals over a gold rule', () => {
    render(
      <SiteLookContext.Provider value='atlas'>
        <Modal title='Travel Desk' onClose={() => {}}>
          <p>Body</p>
        </Modal>
      </SiteLookContext.Provider>,
    );
    const dialog = document.querySelector('[role="dialog"]');
    expect(dialog.hasAttribute('data-atlas-card')).toBe(true);
    expect(dialog.className).toContain('atlas-card');
    expect(dialog.className).not.toContain('ticket-edge');
    expect(dialog.querySelector('header .atlas-rule')).toBeTruthy();
    expect(document.getElementById(dialog.getAttribute('aria-labelledby')).textContent).toBe('Travel Desk');
  });

  it('is the poster look’s paperwork anywhere else', () => {
    const { dialog } = open();
    expect(dialog.hasAttribute('data-atlas-card')).toBe(false);
    expect(dialog.className).toContain('ticket-edge');
  });
});
