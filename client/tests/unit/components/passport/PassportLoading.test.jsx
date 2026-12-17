import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import PassportLoading from '@/components/passport/PassportLoading';
import { SiteLookContext } from '@/components/site/siteLook';

// 16 Dec 2026, the user's wishes: the passport page loads in "a passport shaped loading
// container" like the photo album's, with "the extra borders around the passport one as well"
describe('PassportLoading', () => {
  const draw = () =>
    render(
      <SiteLookContext.Provider value='atlas'>
        <PassportLoading />
      </SiteLookContext.Provider>,
    ).container;

  it('is the album’s loading page in a passport’s shape, saying what’s opening', () => {
    const container = draw();
    const status = container.querySelector('[role="status"]');
    expect(status.textContent).toContain('Opening the passport…');
    expect(status.getAttribute('data-shape')).toBe('passport');
    expect(status.querySelector('[data-busy-ring]')).not.toBeNull();
    expect(status.querySelector('svg')).not.toBeNull();
  });

  it('sits in the gold-edged card the album’s panel has, in the middle of its column', () => {
    const card = draw().querySelector('[data-passport-loading]');
    expect(card.className).toContain('atlas-card');
    expect(card.className).not.toContain('ticket-edge');
    expect(card.className).toContain('justify-self-center');
    expect(card.className).toContain('max-w-[22rem]');
    expect(card.querySelector('[data-panel-busy]')).not.toBeNull();
  });
});
