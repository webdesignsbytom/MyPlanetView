import React, { useEffect, useState } from 'react';
import { describe, expect, it } from 'vitest';
import { act, fireEvent, render } from '@testing-library/react';
import MapTagStack from '@/components/map/MapTagStack';
import useNoteClose from '@/hooks/useNoteClose';

// A note that shows (or not) as its owner says, as the map's tags decide for themselves, its
// close stamp through useNoteClose as theirs; `closed` counts its own close running
function Note({ name, show = true, later = false, arrive = false, closeable = false, closed = null }) {
  const [here, setHere] = useState(show && !later);
  useEffect(() => {
    if (!later) return undefined;
    const timer = setTimeout(() => setHere(true), 0);
    return () => clearTimeout(timer);
  }, [later]);
  // Its data arriving when the test says
  useEffect(() => {
    if (arrive) setHere(true);
  }, [arrive]);
  const close = () => {
    if (!here) return;
    if (closed) closed.push(name);
    setHere(false);
  };
  const closeNotes = useNoteClose(close);
  if (!here) return null;
  return (
    <section aria-label={name} data-note={name}>
      {name}
      {closeable ? (
        <button type='button' onClick={closeNotes}>
          Close {name}
        </button>
      ) : null}
    </section>
  );
}

const pressClose = (container, name) => fireEvent.click([...container.querySelectorAll('button')].find((b) => b.textContent === `Close ${name}`));

const visibleNotes = (container) =>
  [...container.querySelectorAll('[data-tag-slot]')].filter((slot) => !slot.className.split(/\s+/).includes('hidden')).map((slot) => slot.querySelector('[data-note]')?.dataset.note);
const stepper = (container) => container.querySelector('[data-tag-stepper]');
const press = (container, name) => fireEvent.click(container.querySelector(`button[aria-label="${name}"]`));

describe('MapTagStack', () => {
  it('shows one note at a time, the first in order, with arrows and a count between them', () => {
    const { container } = render(
      <MapTagStack>
        <Note key='home' name='Welcome home' />
        <Note key='anniversary' name='On this day' />
        <Note key='countdown' name='Your next trip' />
      </MapTagStack>,
    );
    expect(visibleNotes(container)).toEqual(['Welcome home']);
    expect(stepper(container).getAttribute('role')).toBe('group');
    expect(stepper(container).textContent).toBe('1 of 3');
    press(container, 'Next note');
    expect(visibleNotes(container)).toEqual(['On this day']);
    expect(stepper(container).textContent).toBe('2 of 3');
    press(container, 'Next note');
    press(container, 'Next note');
    // Round again to the first
    expect(visibleNotes(container)).toEqual(['Welcome home']);
    press(container, 'Previous note');
    expect(visibleNotes(container)).toEqual(['Your next trip']);
    expect(stepper(container).textContent).toBe('3 of 3');
  });

  it('counts only the notes that show, with no arrows for one, and nothing at all for none', () => {
    const one = render(
      <MapTagStack>
        <Note key='home' name='Welcome home' show={false} />
        {null}
        <Note key='countdown' name='Your next trip' />
      </MapTagStack>,
    );
    expect(visibleNotes(one.container)).toEqual(['Your next trip']);
    expect(stepper(one.container)).toBeNull();
    one.unmount();
    const none = render(
      <MapTagStack>
        <Note key='home' name='Welcome home' show={false} />
      </MapTagStack>,
    );
    expect(none.container.querySelector('[data-map-tag-stack]').className).toBe('hidden');
  });

  it('puts the whole stack away while hidden, keeping the note the viewer moved to', () => {
    const notes = (hidden) => (
      <MapTagStack hidden={hidden}>
        <Note key='home' name='Welcome home' />
        <Note key='countdown' name='Your next trip' />
      </MapTagStack>
    );
    const { container, rerender } = render(notes(false));
    press(container, 'Next note');
    expect(visibleNotes(container)).toEqual(['Your next trip']);
    rerender(notes(true));
    const stack = container.querySelector('[data-map-tag-stack]');
    expect(stack.className).toBe('hidden');
    // Still there, only put away
    expect(stack.getAttribute('data-map-tag-stack')).toBe('2');
    rerender(notes(false));
    expect(stack.className).not.toBe('hidden');
    expect(visibleNotes(container)).toEqual(['Your next trip']);
  });

  it('keeps the note the viewer moved to when another arrives', async () => {
    const { container } = render(
      <MapTagStack>
        <Note key='home' name='Welcome home' later />
        <Note key='anniversary' name='On this day' />
        <Note key='countdown' name='Your next trip' />
      </MapTagStack>,
    );
    expect(visibleNotes(container)).toEqual(['On this day']);
    press(container, 'Next note');
    expect(visibleNotes(container)).toEqual(['Your next trip']);
    // "Welcome home" arrives: first in order, but the viewer's choice stays
    await act(async () => {
      await new Promise((resolve) => setTimeout(resolve, 0));
    });
    expect(visibleNotes(container)).toEqual(['Your next trip']);
    expect(stepper(container).textContent).toBe('3 of 3');
    press(container, 'Previous note');
    expect(visibleNotes(container)).toEqual(['On this day']);
  });

  // 16 Dec 2026, the user's wish: closing the recap showed the next note, "both should close"
  it('closes every note when one is closed, each in its own way, and stays away', async () => {
    const closed = [];
    const notes = (arrive) => (
      <MapTagStack>
        <Note key='home' name='Welcome home' closeable closed={closed} />
        <Note key='anniversary' name='On this day' show={false} closed={closed} />
        <Note key='recap' name='Your year' closeable closed={closed} />
        <Note key='countdown' name='Your next trip' show={false} arrive={arrive} closed={closed} />
      </MapTagStack>
    );
    const { container, rerender } = render(notes(false));
    expect(visibleNotes(container)).toEqual(['Welcome home']);
    expect(stepper(container).textContent).toBe('1 of 2');
    press(container, 'Next note');
    pressClose(container, 'Your year');
    await act(async () => {});
    // Both notes that showed ran their own close; the one with nothing to show didn't record one
    expect(closed.sort()).toEqual(['Welcome home', 'Your year']);
    expect(container.querySelector('[data-note]')).toBeNull();
    const stack = container.querySelector('[data-map-tag-stack]');
    expect(stack.className).toBe('hidden');
    expect(stack.hasAttribute('data-notes-closed')).toBe(true);
    // A note arriving afterwards doesn't bring the stack back
    rerender(notes(true));
    await act(async () => {});
    expect(container.querySelector('[data-note]')?.dataset.note).toBe('Your next trip');
    expect(stack.className).toBe('hidden');
  });

  it('closes just the one note outside a stack', () => {
    const closed = [];
    const { container } = render(<Note name='Welcome home' closeable closed={closed} />);
    pressClose(container, 'Welcome home');
    expect(closed).toEqual(['Welcome home']);
    expect(container.querySelector('[data-note]')).toBeNull();
  });

  it('spaces the note and the arrows as the map’s notes column is spaced', () => {
    const { container } = render(
      <MapTagStack>
        <Note key='home' name='Welcome home' />
        <Note key='countdown' name='Your next trip' />
      </MapTagStack>,
    );
    expect(container.querySelector('[data-map-tag-stack]').className.split(/\s+/)).toContain('gap-2');
  });

  // 19 Dec 2026, the user's wish: on a phone a note takes the goal flag's place, which steps aside
  // while the stack says it shows
  it('says when it shows, and takes its place only then', async () => {
    const closed = [];
    const { container, rerender } = render(
      <MapTagStack className='phone:order-first'>
        <Note key='recap' name='Your year' closeable closed={closed} />
      </MapTagStack>,
    );
    const stack = container.querySelector('[data-map-tag-stack]');
    expect(stack.hasAttribute('data-notes-showing')).toBe(true);
    expect(stack.className.split(/\s+/)).toContain('phone:order-first');
    // Put away (a country's own map open): not showing
    rerender(
      <MapTagStack className='phone:order-first' hidden>
        <Note key='recap' name='Your year' closeable closed={closed} />
      </MapTagStack>,
    );
    expect(stack.hasAttribute('data-notes-showing')).toBe(false);
    expect(stack.className).toBe('hidden');
    rerender(
      <MapTagStack className='phone:order-first'>
        <Note key='recap' name='Your year' closeable closed={closed} />
      </MapTagStack>,
    );
    expect(stack.hasAttribute('data-notes-showing')).toBe(true);
    // Closed: not showing, so the flag comes back
    pressClose(container, 'Your year');
    await act(async () => {});
    expect(stack.hasAttribute('data-notes-showing')).toBe(false);
    expect(stack.className).toBe('hidden');
  });

  it('never says it shows with no note in it', () => {
    const { container } = render(
      <MapTagStack className='phone:order-first'>
        <Note key='recap' name='Your year' show={false} />
      </MapTagStack>,
    );
    const stack = container.querySelector('[data-map-tag-stack]');
    expect(stack.hasAttribute('data-notes-showing')).toBe(false);
    expect(stack.className).toBe('hidden');
  });
});
