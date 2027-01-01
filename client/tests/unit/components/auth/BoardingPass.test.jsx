import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import BoardingPass from '@/components/auth/BoardingPass';
import BoardingPassStub from '@/components/auth/BoardingPassStub';
import TravelTicket from '@/components/auth/TravelTicket';
import { SiteLookContext } from '@/components/site/siteLook';
import { CompanyName } from '@/utils/constants/constants';

// The sign-in pages' pass in the atlas look (3 Dec 2026; the login page first)
describe('BoardingPass', () => {
  it('shows the kicker, the page’s h1, its subtitle and route, then the form in the look’s fields, and the stub', () => {
    render(
      <BoardingPass
        kicker='Boarding pass'
        title='Welcome back'
        headingId='pass-title'
        subtitle='Sign in to open your map.'
        subtitleId='pass-sub'
        route={{ from: 'Wherever you are', to: 'Your map' }}
        stub={['Return trip', 'Gate: World']}
        stamp={['Boarding', 'now']}
      >
        <form data-test-form />
      </BoardingPass>,
    );
    const pass = document.querySelector('[data-boarding-pass]');
    expect(pass.className).toContain('atlas-card');
    expect(pass.className).toContain('lg:max-w-3xl');
    expect(screen.getByText(`${CompanyName} · Boarding pass`)).toBeTruthy();
    const heading = document.getElementById('pass-title');
    expect(heading.tagName).toBe('H1');
    expect(heading.textContent).toBe('Welcome back');
    expect(document.getElementById('pass-sub').textContent).toBe('Sign in to open your map.');
    // each end of the route its own term and place, the plane between them decorative
    expect([...document.querySelectorAll('dt')].map((dt) => dt.textContent)).toEqual(['From', 'To']);
    expect([...document.querySelectorAll('dd')].map((dd) => dd.textContent)).toEqual(['Wherever you are', 'Your map']);
    expect(document.querySelector('svg').closest('[aria-hidden="true"]')).toBeTruthy();
    // the form sits in the look's fields
    expect(document.querySelector('[data-test-form]').parentElement.className).toContain('atlas-fields');
    const stub = document.querySelector('aside');
    expect(stub.getAttribute('aria-hidden')).toBe('true');
    expect(stub.textContent).toContain('Gate: World');
    expect(stub.textContent).toContain('Boarding');
  });

  it('leaves out what it isn’t given, and fills when asked', () => {
    render(
      <BoardingPass kicker='Invite' title='Join' widthClassName=''>
        <p>Body</p>
      </BoardingPass>,
    );
    expect(document.querySelector('dl')).toBeNull();
    expect(document.querySelectorAll('header p').length).toBe(1);
    expect(document.querySelector('[data-boarding-pass]').className).not.toContain('max-w-3xl');
    // the stub's default stamp
    expect(document.querySelector('aside').textContent).toContain('Admitone');
  });
});

describe('TravelTicket', () => {
  const ticket = <TravelTicket kicker='Postcard' title='Contact us' headingId='t' stub={['Air mail']} />;

  it('is the atlas look’s pass on an atlas page', () => {
    render(<SiteLookContext.Provider value='atlas'>{ticket}</SiteLookContext.Provider>);
    expect(document.querySelector('[data-boarding-pass]')).toBeTruthy();
    expect(document.getElementById('t').textContent).toBe('Contact us');
  });

  it('is the poster look’s ticket anywhere else', () => {
    render(ticket);
    expect(document.querySelector('[data-boarding-pass]')).toBeNull();
    expect(document.querySelector('article').className).toContain('ticket-edge');
    expect(document.getElementById('t').className).toContain('text-stroke-poster');
  });
});

describe('BoardingPassStub', () => {
  it('is a decorative stub with its stamp, lines and barcode', () => {
    const { container } = render(<BoardingPassStub lines={['Seat: Window']} stamp={['Valid']} />);
    const stub = container.querySelector('aside');
    expect(stub.getAttribute('aria-hidden')).toBe('true');
    expect([...stub.querySelectorAll('li')].map((li) => li.textContent)).toEqual(['Seat: Window']);
    expect(stub.textContent).toContain('Valid');
    expect(stub.querySelector('[data-barcode]').className).toContain('atlas-barcode');
  });

  // 3 Dec 2026, the user's wish: the punched notches are holes through to the page, so they show
  // the page's own ground (atlas-navy: the cream paper in light mode, the navy in dark)
  it('punches its two notches through to the page', () => {
    const { container } = render(<BoardingPassStub />);
    const notches = [...container.querySelectorAll('aside > span.rounded-full.absolute')];
    expect(notches).toHaveLength(2);
    for (const notch of notches) {
      expect(notch.className).toContain('atlas-navy');
      expect(notch.className).not.toContain('bg-atlas-night');
    }
  });
});
