import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { FaGift } from 'react-icons/fa';
import PageLoading from '@/components/common/PageLoading';
import { SiteLookContext } from '@/components/site/siteLook';

// 21 Dec 2026, the user's wish: no plain spinner outside a button; a page still loading shows
// the album's loading stamp, with the icon of what's coming, in the site's card
describe('PageLoading', () => {
  const draw = (props = {}) =>
    render(
      <SiteLookContext.Provider value='atlas'>
        <PageLoading icon={<FaGift data-icon='' />} title='Loading your gifts…' data-gifts-loading='' {...props} />
      </SiteLookContext.Provider>,
    );

  it('is the loading stamp in the gold-edged card, a status saying what’s loading', () => {
    const { container } = draw();
    const card = container.querySelector('[data-gifts-loading]');
    expect(card.className).toContain('atlas-card');
    const status = card.querySelector('[role="status"]');
    expect(status.hasAttribute('data-panel-busy')).toBe(true);
    expect(status.getAttribute('data-shape')).toBe('page');
    expect(status.textContent).toContain('Loading your gifts…');
    expect(card.querySelector('[data-busy-ring]')).not.toBeNull();
    expect(card.querySelector('[data-icon]')).not.toBeNull();
    expect(card.querySelector('.animate-spin')).toBeNull();
  });

  it('takes a smaller shape', () => {
    const { container } = draw({ shape: 'card' });
    expect(container.querySelector('[role="status"]').getAttribute('data-shape')).toBe('card');
  });

  it('is the poster look’s ticket off an atlas page', () => {
    const { container } = render(<PageLoading icon={<FaGift />} title='Loading…' data-plain='' />);
    expect(container.querySelector('[data-plain]').className).toContain('ticket-edge');
  });
});
