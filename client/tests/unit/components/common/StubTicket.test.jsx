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

  it('draws the stub with no icon when given none', () => {
    const { container } = show({ icon: null });
    expect(container.querySelector('[data-tear-off] svg')).toBeNull();
  });
});
