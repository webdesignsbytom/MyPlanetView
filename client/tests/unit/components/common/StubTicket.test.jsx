import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { FiMap } from 'react-icons/fi';
import StubTicket from '@/components/common/StubTicket';

const show = (props = {}) =>
  render(
    <ul>
      <StubTicket icon={FiMap} number={3} data-thing='map' className='lg:col-span-2' {...props}>
        <h3>A title</h3>
        <p>Its words.</p>
      </StubTicket>
    </ul>,
  );

describe('StubTicket', () => {
  it('is a list item drawn as a ticket, taking its data-* and grid place', () => {
    const { container } = show();
    const card = container.querySelector('li');
    expect(card.dataset.thing).toBe('map');
    expect(card.className).toContain('stub-ticket');
    expect(card.className).toContain('lg:col-span-2');
  });

  it('starts with a stub hidden from screen readers: the icon stamped, its number and a barcode, punched at both ends', () => {
    const { container } = show();
    const card = container.querySelector('li');
    const stub = card.querySelector('[data-tear-off]');
    expect(card.firstElementChild).toBe(stub);
    expect(stub.getAttribute('aria-hidden')).toBe('true');
    expect(stub.querySelector('.border-double svg')).toBeTruthy();
    expect(stub.textContent).toBe('No. 03');
    expect(stub.querySelector('[data-barcode]')).toBeTruthy();
    expect(stub.querySelectorAll('.atlas-leather')).toHaveLength(2);
  });

  it('puts its children in the body, after the stub', () => {
    const { container } = show();
    const body = container.querySelector('li').lastElementChild;
    expect(body.querySelector('h3').textContent).toBe('A title');
    expect(body.textContent).toContain('Its words.');
  });

  it('is another element when asked, for a ticket on its own', () => {
    const { container } = render(
      <StubTicket as='div' icon={FiMap} number={1} data-thing='alone'>
        <p>Its words.</p>
      </StubTicket>,
    );
    expect(container.querySelector('li')).toBeNull();
    const card = container.querySelector('div[data-thing="alone"]');
    expect(card.className).toContain('stub-ticket');
    expect(card.querySelector('[data-tear-off]').textContent).toBe('No. 01');
  });

  // 24 Dec 2026: a challenge's medal in the middle of the phone's strip, before the barcode
  it('puts a mark in the middle of the phone’s strip, before the barcode, hidden from sm', () => {
    const { container } = show({ mark: <img alt='' data-the-mark='' /> });
    const stub = container.querySelector('[data-tear-off]');
    const mark = stub.querySelector('[data-stub-mark]');
    expect(mark.querySelector('[data-the-mark]')).toBeTruthy();
    expect(mark.className).toContain('sm:hidden');
    expect(mark.nextElementSibling.hasAttribute('data-barcode')).toBe(true);
    // Stamp, number, mark, a space as wide as the number's and the barcode: the mark centred
    expect(stub.className).toContain('grid-cols-[auto_1fr_auto_1fr_auto]');
    expect(stub.querySelector('[data-barcode]').className).toContain('col-start-5');
    expect(stub.querySelector('[data-barcode]').className).toContain('sm:col-start-auto');
    // Still no words but its number, which never wraps
    expect(stub.textContent).toBe('No. 03');
    expect(stub.children[1].className).toContain('whitespace-nowrap');
  });

  it('keeps the plain strip with no mark', () => {
    const { container } = show();
    const stub = container.querySelector('[data-tear-off]');
    expect(stub.querySelector('[data-stub-mark]')).toBeNull();
    expect(stub.className).toContain('grid-cols-[auto_minmax(0,1fr)_auto]');
    expect(stub.querySelector('[data-barcode]').className).not.toContain('col-start-5');
  });

  it('draws the stub with no icon when given none', () => {
    const { container } = show({ icon: null });
    expect(container.querySelector('[data-tear-off] svg')).toBeNull();
  });
});
