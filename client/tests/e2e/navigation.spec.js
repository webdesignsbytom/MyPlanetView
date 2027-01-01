import { test, expect } from '@playwright/test';

// The site's nav, on a page that has it: the home page has its own bar (29 Nov 2026)

test.describe('Navbar', () => {
  test('skip-to-content link is the first focusable element and moves focus to main', async ({
    page,
  }) => {
    await page.goto('/about');
    // Wait for client render (main may be zero-height)
    await page.locator('#main-content').waitFor({ state: 'attached' });
    await page.keyboard.press('Tab');

    const skipLink = page.getByRole('link', { name: 'Skip to main content' });
    await expect(skipLink).toBeFocused();

    await skipLink.click();
    await expect(page.locator('#main-content')).toBeFocused();
  });

  test('mobile menu toggle reflects open/closed state via aria-expanded', async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 800 });
    await page.goto('/about');

    // The site header's burger (components/site/SiteHeader.jsx): named "Menu", a cross while open
    const toggle = page.getByRole('button', { name: 'Menu', exact: true });
    await expect(toggle).toHaveAttribute('aria-expanded', 'false');
    await expect(toggle).toHaveAttribute('data-menu-icon', 'burger');

    await toggle.click();
    await expect(toggle).toHaveAttribute('aria-expanded', 'true');
    await expect(toggle).toHaveAttribute('data-menu-icon', 'cross');
    await expect(page.locator('#site-nav')).toHaveAttribute('data-open', 'true');

    await toggle.click();
    await expect(toggle).toHaveAttribute('aria-expanded', 'false');
  });

  test('desktop dropdown (if any nav item has one) opens on click and closes on Escape', async ({
    page,
  }) => {
    await page.setViewportSize({ width: 1280, height: 900 });
    await page.goto('/about');

    const dropdownTrigger = page.locator('button[aria-haspopup="true"]').first();
    const count = await dropdownTrigger.count();
    test.skip(count === 0, 'No nav items with subpages configured.');

    await expect(dropdownTrigger).toHaveAttribute('aria-expanded', 'false');
    await dropdownTrigger.click();
    await expect(dropdownTrigger).toHaveAttribute('aria-expanded', 'true');

    await page.keyboard.press('Escape');
    await expect(dropdownTrigger).toHaveAttribute('aria-expanded', 'false');
  });

  test('current page link is marked aria-current (regression test for the broken NavLink aria-current prop)', async ({
    page,
  }) => {
    await page.goto('/faq');
    // Desktop + mobile nav both in DOM; check first match
    await expect(
      page.locator('nav a[href="/faq"][aria-current="page"]').first()
    ).toBeVisible();
  });
});
