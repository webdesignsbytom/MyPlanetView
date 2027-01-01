import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import MaintenancePage from '@/pages/maintenance/MaintenancePage';
import { tryAgainAfterMaintenance } from '@/utils/navigation/tryAgain';
import { MAINTENANCE_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage } from '../renderPage';

vi.mock('@/utils/navigation/tryAgain', () => ({ tryAgainAfterMaintenance: vi.fn() }));

describe('MaintenancePage', () => {
  it('has one main, labelled by its h1 "Grounded" and described by its message', () => {
    renderPage(<MaintenancePage />, { path: MAINTENANCE_PAGE_URL });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('maintenance-heading');
    expect(main.getAttribute('aria-describedby')).toBe('maintenance-message');
    expect(headings()).toEqual(['Grounded']);
    expect(document.getElementById('maintenance-message').textContent).toBe('The site is down for maintenance for a little while.');
    expect(main.textContent).toContain('Ground crew');
    expect(main.textContent).toContain('your map and photos are safe');
  });

  it('is the error screen’s card: the lit maintenance sign, the plane parked under it', () => {
    renderPage(<MaintenancePage />, { path: MAINTENANCE_PAGE_URL });
    const card = document.querySelector('[data-maintenance]');
    expect(card.className).toContain('atlas-card');
    const sign = card.querySelector('[data-cabin-sign]');
    expect(sign.dataset.cabinSign).toBe('maintenance');
    expect(sign.getAttribute('aria-hidden')).toBe('true');
    expect(sign.textContent).toBe('Maintenancein progress');
    const path = sign.querySelector('[data-flight-path]');
    expect(path.dataset.flightPath).toBe('parked');
    expect(sign.hasAttribute('data-keep-navy')).toBe(true);
    // "Maintenance" can't wrap: the pictogram sits over the words below a 386px screen, beside them from it
    const row = sign.querySelector('[data-sign-row]').className.split(/\s+/);
    expect(row).toContain('min-[386px]:grid-cols-[auto_auto]');
    expect(row).not.toContain('grid-cols-[auto_auto]');
    // Parked: the plane doesn't move
    expect(path.querySelector('[class*="animate-"]')).toBeNull();
    // In the middle of the screen, as the error screens
    expect(onlyMain().main.className.split(/\s+/)).toContain('place-items-center');
  });

  it('offers only "Try again", with no bar or footer (none of their pages would open)', () => {
    renderPage(<MaintenancePage />, { path: MAINTENANCE_PAGE_URL });
    expect(document.querySelector('footer')).toBeNull();
    expect(document.querySelector('header')).toBeNull();
    expect(document.querySelectorAll('main a').length).toBe(0);
    const button = screen.getByText('Try again');
    expect(button.tagName).toBe('BUTTON');
    fireEvent.click(button);
    expect(tryAgainAfterMaintenance).toHaveBeenCalledTimes(1);
  });

  it('is never indexed', async () => {
    renderPage(<MaintenancePage />, { path: MAINTENANCE_PAGE_URL });
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toBe('noindex,nofollow'));
  });
});
