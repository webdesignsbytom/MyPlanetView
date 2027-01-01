import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { holdScrollOnOpen, holdScrollWhileOpen } from '@/utils/layout/holdScrollWhileOpen';

// 2 Jan 2027, the browser test run's finding 9: opening the country ticket's "Been there?" scrolled
// the ticket, cutting its title off. jsdom lays nothing out, so each box gets a scroll of its own
const scrollable = (box) => {
  let top = 0;
  let left = 0;
  Object.defineProperty(box, 'scrollTop', { configurable: true, get: () => top, set: (value) => { top = value; } });
  Object.defineProperty(box, 'scrollLeft', { configurable: true, get: () => left, set: (value) => { left = value; } });
  return box;
};
// What the browser does as the list's option takes the focus: scrolls the box, then says so
const browserScrolls = (box, top, left = 0) => {
  box.scrollTop = top;
  box.scrollLeft = left;
  box.dispatchEvent(new Event('scroll'));
};

let ticket;
let stub;
let select;
let option;
let elsewhere;
let releases;
beforeEach(() => {
  document.body.innerHTML = `
    <section data-ticket>
      <aside data-stub>
        <div data-controls>
          <select><option value="">Not yet</option><option value="VISITED">Visited</option></select>
        </div>
      </aside>
    </section>
    <button type="button" data-elsewhere>Elsewhere</button>`;
  ticket = scrollable(document.querySelector('[data-ticket]'));
  stub = scrollable(document.querySelector('[data-stub]'));
  select = document.querySelector('select');
  option = select.querySelector('option[value="VISITED"]');
  elsewhere = document.querySelector('[data-elsewhere]');
  releases = [];
});

afterEach(() => {
  releases.forEach((release) => release());
  document.body.innerHTML = '';
});

const hold = () => {
  const release = holdScrollWhileOpen(select);
  releases.push(release);
  return release;
};

describe('holdScrollWhileOpen', () => {
  it('puts every box round the dropdown back where it was, the ticket’s frame and the stub alike', () => {
    stub.scrollTop = 12;
    hold();
    browserScrolls(ticket, 40, 3);
    browserScrolls(stub, 90);
    expect(ticket.scrollTop).toBe(0);
    expect(ticket.scrollLeft).toBe(0);
    expect(stub.scrollTop).toBe(12);
  });

  it('lets go once a choice is made', () => {
    hold();
    select.dispatchEvent(new Event('change'));
    browserScrolls(ticket, 40);
    expect(ticket.scrollTop).toBe(40);
  });

  it('lets go when the person scrolls or presses elsewhere, not within the list', () => {
    hold();
    option.dispatchEvent(new Event('wheel', { bubbles: true }));
    browserScrolls(ticket, 40);
    expect(ticket.scrollTop).toBe(0);
    elsewhere.dispatchEvent(new Event('wheel', { bubbles: true }));
    browserScrolls(ticket, 40);
    expect(ticket.scrollTop).toBe(40);

    ticket.scrollTop = 0;
    hold();
    option.dispatchEvent(new Event('pointerdown', { bubbles: true }));
    browserScrolls(ticket, 20);
    expect(ticket.scrollTop).toBe(0);
    elsewhere.dispatchEvent(new Event('pointerdown', { bubbles: true }));
    browserScrolls(ticket, 20);
    expect(ticket.scrollTop).toBe(20);

    ticket.scrollTop = 0;
    hold();
    elsewhere.dispatchEvent(new Event('touchmove', { bubbles: true }));
    browserScrolls(ticket, 30);
    expect(ticket.scrollTop).toBe(30);
  });

  it('holds while the focus moves into its list, and lets go once it leaves', async () => {
    hold();
    select.dispatchEvent(new FocusEvent('focusout', { relatedTarget: option }));
    browserScrolls(ticket, 40);
    expect(ticket.scrollTop).toBe(0);
    select.dispatchEvent(new FocusEvent('focusout', { relatedTarget: elsewhere }));
    browserScrolls(ticket, 40);
    expect(ticket.scrollTop).toBe(40);
  });

  it('with focus gone nowhere it can see, lets go a moment later once it isn’t back', async () => {
    hold();
    elsewhere.focus();
    select.dispatchEvent(new FocusEvent('focusout', { relatedTarget: null }));
    // Still held straight away, as a browser's list can take the focus unannounced
    browserScrolls(ticket, 40);
    expect(ticket.scrollTop).toBe(0);
    await vi.waitFor(() => {
      browserScrolls(ticket, 40);
      expect(ticket.scrollTop).toBe(40);
    });
  });

  it('keeps the first places when asked again while it holds', () => {
    const first = hold();
    ticket.scrollTop = 25;
    expect(holdScrollWhileOpen(select)).toBe(first);
    browserScrolls(ticket, 60);
    expect(ticket.scrollTop).toBe(0);
  });
});

describe('holdScrollOnOpen', () => {
  const press = (target, extra = {}) => holdScrollOnOpen({ type: 'pointerdown', button: 0, target, ...extra });
  const key = (target, value) => holdScrollOnOpen({ type: 'keydown', key: value, target });
  const moved = () => {
    browserScrolls(ticket, 40);
    const was = ticket.scrollTop;
    ticket.scrollTop = 0;
    return was !== 0;
  };
  afterEach(() => select.dispatchEvent(new Event('change')));

  it('holds on a press on the dropdown, or on its list', () => {
    press(select);
    expect(moved()).toBe(false);
    select.dispatchEvent(new Event('change'));
    press(option);
    expect(moved()).toBe(false);
  });

  it('holds on the keys that open the list, and on no other', () => {
    key(select, 'a');
    expect(moved()).toBe(true);
    for (const opening of [' ', 'Enter', 'ArrowDown', 'ArrowUp', 'F4']) {
      key(select, opening);
      expect(moved()).toBe(false);
      select.dispatchEvent(new Event('change'));
    }
  });

  it('does nothing for a press beside it, another button, or a locked dropdown', () => {
    press(document.querySelector('[data-controls]'));
    expect(moved()).toBe(true);
    press(select, { button: 2 });
    expect(moved()).toBe(true);
    select.disabled = true;
    press(select);
    expect(moved()).toBe(true);
  });
});
