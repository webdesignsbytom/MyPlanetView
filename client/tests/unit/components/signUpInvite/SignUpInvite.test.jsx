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
    expect(screen.getByText('Charlie gives you your first month of Business or First Class free.')).toBeTruthy();
    expect(screen.getByText('Make my map').getAttribute('href')).toBe('/sign-up?code=CHARLIE2345&utm_source=shared&utm_medium=map');
  });

  it('without a code, has its first two sentences only', () => {
    const { container } = card({ code: null, kind: 'trip' });
    expect(container.querySelector('aside').getAttribute('data-signup-invite')).toBe('');
    expect(container.querySelectorAll('aside p')).toHaveLength(1);
    expect(screen.getByText('Like Charlie’s trip?')).toBeTruthy();
    expect(screen.getByText('Make my map').getAttribute('href')).toBe('/sign-up?utm_source=shared&utm_medium=trip');
  });

  it('counts as its turn for the visit as it shows, and “Not now” closes it', () => {
    const onClose = vi.fn();
    card({ onClose });
    expect(sessionStorage.getItem('mpv:signUpInvite')).toBe('1');
    fireEvent.click(screen.getByText('Not now'));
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
});
