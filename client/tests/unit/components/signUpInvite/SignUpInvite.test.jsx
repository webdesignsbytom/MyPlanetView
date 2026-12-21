// "Make your own map" on shared maps and trips (docs/API.md "Where sign-ups come from"): the card
// and the tag.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import SignUpInviteCard from '@/components/signUpInvite/SignUpInviteCard';
import MakeYourOwnTag from '@/components/signUpInvite/MakeYourOwnTag';

beforeEach(() => sessionStorage.clear());

const card = (props = {}) => render(<SignUpInviteCard from='Charlie' code='CHARLIE2345' onClose={vi.fn()} {...props} />, { wrapper: MemoryRouter });

describe('SignUpInviteCard', () => {
  it('offers the owner’s free month, with their code on the way to sign-up', () => {
    const { container } = card();
    const aside = container.querySelector('aside[data-signup-invite="code"]');
    expect(aside.getAttribute('aria-labelledby')).toBe(screen.getByRole('heading', { level: 2 }).id);
    expect(screen.getByText('Like Charlie’s map?')).toBeTruthy();
    // The free month on its dashed ticket with a gift
    expect(aside.querySelector('[data-signup-invite-offer]').textContent).toBe('Charlie gives you your first month of Business or First Class free.');
    expect(screen.getByRole('link', { name: 'Make my map' }).getAttribute('href')).toBe('/sign-up?code=CHARLIE2345&utm_source=shared&utm_medium=map');
  });

  it('is headed as the site’s panels: the title on the lighter strip, the close stamp at its right, the gold world map by its first line', () => {
    const { container } = card();
    const strip = container.querySelector('[data-signup-invite-header] .paper-aged');
    expect(strip.querySelector('h2').textContent).toBe('Like Charlie’s map?');
    expect(strip.lastElementChild).toBe(screen.getByRole('button', { name: 'Not now' }));
    expect(container.querySelector('[data-signup-invite-header] .atlas-rule')).toBeTruthy();
    expect(container.querySelector('[data-world-map-icon]')).toBeTruthy();
    // No "Not now" button at the foot: the cross is the way to close it
    expect(screen.queryByText('Not now')).toBeNull();
    expect(screen.getAllByRole('button')).toHaveLength(1);
  });

  it('without a code, has its first two sentences only', () => {
    const { container } = card({ code: null, kind: 'trip' });
    expect(container.querySelector('aside').getAttribute('data-signup-invite')).toBe('');
    expect(container.querySelectorAll('aside p')).toHaveLength(1);
    expect(container.querySelector('[data-signup-invite-offer]')).toBeNull();
    expect(screen.getByText('Like Charlie’s trip?')).toBeTruthy();
    expect(screen.getByRole('link', { name: 'Make my map' }).getAttribute('href')).toBe('/sign-up?utm_source=shared&utm_medium=trip');
  });

  it('counts as its turn for the visit as it shows, and its close stamp (“Not now”) closes it', () => {
    const onClose = vi.fn();
    card({ onClose });
    expect(sessionStorage.getItem('mpv:signUpInvite')).toBe('1');
    fireEvent.click(screen.getByRole('button', { name: 'Not now' }));
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it('takes no focus: it’s no dialog', () => {
    const { container } = card();
    expect(container.querySelector('[role="dialog"]')).toBeNull();
    expect(document.activeElement).toBe(document.body);
  });
});

describe('MakeYourOwnTag', () => {
  it('goes to sign-up tagged as a shared map’s, with the owner’s code when there is one', () => {
    const { container } = render(<MakeYourOwnTag kind='map' code='SAM2345' />, { wrapper: MemoryRouter });
    const tag = container.querySelector('a[data-make-your-own="map"]');
    expect(tag.textContent).toBe('Make your own travel map, free');
    expect(tag.getAttribute('href')).toBe('/sign-up?code=SAM2345&utm_source=shared&utm_medium=map');
  });

  it('has no close stamp unless asked (a shared trip’s)', () => {
    render(<MakeYourOwnTag kind='trip' />, { wrapper: MemoryRouter });
    expect(screen.queryByRole('button')).toBeNull();
  });

  // 21 Dec 2026, the user's report: on a shared map it couldn't be closed
  it('closable, its close stamp puts it away for the visit', () => {
    const { container, unmount } = render(<MakeYourOwnTag kind='map' code='SAM2345' closable />, { wrapper: MemoryRouter });
    const tag = container.querySelector('[data-make-your-own-tag="map"]');
    expect(tag.querySelector('a[data-make-your-own="map"]').getAttribute('href')).toBe('/sign-up?code=SAM2345&utm_source=shared&utm_medium=map');

    fireEvent.click(screen.getByRole('button', { name: 'Close: Make your own travel map, free' }));
    expect(container.querySelector('[data-make-your-own-tag]')).toBeNull();
    expect(sessionStorage.getItem('mpv:makeYourOwnClosed')).toBe('1');
    unmount();

    // Not again this visit
    const again = render(<MakeYourOwnTag kind='map' closable />, { wrapper: MemoryRouter });
    expect(again.container.querySelector('[data-make-your-own]')).toBeNull();
  });
});
