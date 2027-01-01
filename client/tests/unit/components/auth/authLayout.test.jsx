import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import AuthPageLayout from '@/components/auth/AuthPageLayout';
import TravelTicket from '@/components/auth/TravelTicket';
import TicketStub from '@/components/auth/TicketStub';
import { CompanyName } from '@/utils/constants/constants';
import { renderPage } from '../../pages/renderPage';

describe('AuthPageLayout', () => {
  // In the atlas look since 3 Dec 2026, as the login page
  it('is an atlas page: the site’s bar, then the page’s one main, with its props, centring its pass', () => {
    renderPage(
      <AuthPageLayout mainProps={{ 'aria-labelledby': 'h' }}>
        <TravelTicket kicker='New passport' title='Join' headingId='h' />
      </AuthPageLayout>,
    );
    const mains = document.querySelectorAll('main');
    expect(mains.length).toBe(1);
    expect(mains[0].id).toBe('main-content');
    expect(mains[0].getAttribute('tabindex')).toBe('-1');
    expect(mains[0].getAttribute('aria-labelledby')).toBe('h');
    expect(mains[0].className).toContain('justify-items-center');
    expect(mains[0].closest('[data-site-page]').querySelector('[data-site-bar]')).toBeTruthy();
    // its ticket is the atlas look's pass
    expect(mains[0].querySelector('[data-boarding-pass]')).toBeTruthy();
    // the slim footer line, never the footer band (26 Dec 2026, the user's pick)
    const footers = document.querySelectorAll('footer');
    expect(footers.length).toBe(1);
    expect(footers[0].hasAttribute('data-slim-footer')).toBe(true);
  });
});

describe('TravelTicket', () => {
  it('shows the kicker, the page’s h1, its subtitle and route, then the form and stub', () => {
    render(
      <TravelTicket
        kicker='Sign in'
        title='Welcome back'
        headingId='ticket-title'
        subtitle='Log in to your map.'
        subtitleId='ticket-sub'
        route={{ from: 'Home', to: 'Your map' }}
        stub={['Gate 7', 'Seat 1A']}
        stamp={['Boarding', 'now']}
      >
        <form data-test-form />
      </TravelTicket>,
    );
    expect(screen.getByText(`${CompanyName} · Sign in`)).toBeTruthy();
    const heading = document.getElementById('ticket-title');
    expect(heading.tagName).toBe('H1');
    expect(heading.textContent).toBe('Welcome back');
    expect(document.getElementById('ticket-sub').textContent).toBe('Log in to your map.');
    const terms = [...document.querySelectorAll('dt')].map((dt) => dt.textContent);
    expect(terms).toEqual(['From', 'To']);
    expect([...document.querySelectorAll('dd')].map((dd) => dd.textContent)).toEqual(['Home', 'Your map']);
    expect(document.querySelector('[data-test-form]')).toBeTruthy();
    const stub = document.querySelector('aside');
    expect(stub.getAttribute('aria-hidden')).toBe('true');
    expect(stub.textContent).toContain('Gate 7');
    expect(stub.textContent).toContain('Boarding');
    expect(document.querySelector('article').className).toContain('lg:max-w-2xl');
  });

  it('leaves out what it isn’t given, and fills when asked', () => {
    render(
      <TravelTicket kicker='Invite' title='Join' widthClassName=''>
        <p>Body</p>
      </TravelTicket>,
    );
    expect(document.querySelector('dl')).toBeNull();
    expect(document.querySelectorAll('header p').length).toBe(1);
    expect(document.querySelector('article').className).not.toContain('max-w-2xl');
    // the stub's default stamp
    expect(document.querySelector('aside').textContent).toContain('Admitone');
  });
});

describe('TicketStub', () => {
  it('is a decorative stub with its stamp and lines', () => {
    const { container } = render(<TicketStub lines={['Class Economy']} stamp={['Valid']} />);
    const stub = container.querySelector('aside');
    expect(stub.getAttribute('aria-hidden')).toBe('true');
    expect([...stub.querySelectorAll('li')].map((li) => li.textContent)).toEqual(['Class Economy']);
    expect(stub.textContent).toContain('Valid');
  });
});
