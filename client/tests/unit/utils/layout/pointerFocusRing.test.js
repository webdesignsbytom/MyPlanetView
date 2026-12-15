import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { installPointerFocusRing, isTextEntry, POINTER_FOCUS_ATTRIBUTE } from '@/utils/layout/pointerFocusRing';

// No focus ring after a click or a tap, anywhere (15 Dec 2026, the user's wish)

const press = (el) => el.dispatchEvent(new Event('pointerdown', { bubbles: true }));
const key = (k) => document.dispatchEvent(new KeyboardEvent('keydown', { key: k, bubbles: true }));
const marked = (el) => el.hasAttribute(POINTER_FOCUS_ATTRIBUTE);

describe('installPointerFocusRing', () => {
  let stop;
  let first;
  let second;

  beforeEach(() => {
    document.body.innerHTML = `
      <button id='first'>First</button>
      <button id='second'>Second</button>
      <input id='name' type='text' />
      <input id='tick' type='checkbox' />
      <textarea id='note'></textarea>`;
    first = document.getElementById('first');
    second = document.getElementById('second');
    stop = installPointerFocusRing(document);
  });

  afterEach(() => {
    stop();
    document.body.innerHTML = '';
  });

  it('marks what a press focuses, until it loses focus', () => {
    press(first);
    first.focus();
    expect(marked(first)).toBe(true);
    first.blur();
    expect(marked(first)).toBe(false);
  });

  it('keeps the mark when a key that doesn’t move focus is pressed after the click', () => {
    press(first);
    first.focus();
    for (const k of ['s', 'Shift', 'Enter', ' ', 'Escape']) key(k);
    expect(marked(first)).toBe(true);
    // Focus moved by the code after those keys (a dialog handing it back) is still the press's
    second.focus();
    expect(marked(second)).toBe(true);
  });

  it('marks nothing the keyboard moves to, so its ring shows', () => {
    press(first);
    first.focus();
    for (const k of ['Tab', 'ArrowDown', 'Home', 'PageDown']) {
      key(k);
      second.focus();
      expect(marked(second)).toBe(false);
      press(first);
      first.focus();
    }
  });

  it('never marks a text field, but does a checkbox', () => {
    const name = document.getElementById('name');
    const note = document.getElementById('note');
    const tick = document.getElementById('tick');
    press(name);
    name.focus();
    expect(marked(name)).toBe(false);
    press(note);
    note.focus();
    expect(marked(note)).toBe(false);
    press(tick);
    tick.focus();
    expect(marked(tick)).toBe(true);
  });

  it('starts as the keyboard, and stops watching when told', () => {
    first.focus();
    expect(marked(first)).toBe(false);
    first.blur();
    stop();
    press(second);
    second.focus();
    expect(marked(second)).toBe(false);
  });
});

describe('isTextEntry', () => {
  const el = (html) => {
    const box = document.createElement('div');
    box.innerHTML = html;
    return box.firstElementChild;
  };

  it('is true for somewhere to type', () => {
    for (const html of ['<input>', "<input type='email'>", "<input type='search'>", "<input type='date'>", '<textarea></textarea>']) expect(isTextEntry(el(html))).toBe(true);
  });

  it('is false for buttons, links, ticks and sliders', () => {
    for (const html of ['<button></button>', "<a href='/'>x</a>", "<input type='checkbox'>", "<input type='radio'>", "<input type='range'>", "<input type='submit'>", '<select></select>']) {
      expect(isTextEntry(el(html))).toBe(false);
    }
    expect(isTextEntry(null)).toBe(false);
  });
});
