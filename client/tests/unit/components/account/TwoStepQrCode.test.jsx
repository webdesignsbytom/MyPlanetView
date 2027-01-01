import React from 'react';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { afterEach, describe, expect, it } from 'vitest';
import { cleanup, render, waitFor } from '@testing-library/react';
import TwoStepQrCode from '@/components/account/TwoStepQrCode';

afterEach(cleanup);

const URI = 'otpauth://totp/My%20Planet%20View%3Aa%40b.co?secret=JBSWY3DPEHPK3PXP&issuer=My%20Planet%20View';

describe('TwoStepQrCode', () => {
  it('shows the stamp loader, then draws the link as one SVG path, black on the photos’ white', async () => {
    const { container } = render(<TwoStepQrCode uri={URI} />);
    // The library loads first: the stamp loader in its square, never a spinner
    expect(container.querySelector('[data-two-step-qr]')).toBeNull();
    expect(container.querySelector('.animate-spin')).toBeNull();
    const svg = await waitFor(() => {
      const drawn = container.querySelector('svg[data-two-step-qr]');
      expect(drawn).toBeTruthy();
      return drawn;
    });
    expect(svg.getAttribute('role')).toBe('img');
    expect(svg.getAttribute('aria-label')).toBe('QR code to scan with your authenticator app');
    expect(svg.getAttribute('class')).toContain('bg-photo-white');
    // photo-ink, never poster-ink, which the atlas cards turn cream (the browser test run's
    // finding 44, 1 Jan 2027)
    expect(svg.getAttribute('class')).toContain('text-photo-ink');
    expect(svg.getAttribute('class')).not.toContain('poster-ink');
    // A square drawing with a quiet border of four squares round the code
    const [, , width, height] = svg.getAttribute('viewBox').split(' ').map(Number);
    expect(width).toBe(height);
    expect(width).toBeGreaterThan(21 + 8);
    const path = svg.querySelector('path');
    expect(path.getAttribute('fill')).toBe('currentColor');
    expect(path.getAttribute('d')).toMatch(/^M4 4h7v1h-7z/);
    // No image file or data address anywhere
    expect(container.querySelector('img')).toBeNull();
  });

  it('draws its squares in an ink no card or mode repoints, so they stay black on white', () => {
    // The browser test run's finding 44 (1 Jan 2027): inside the navy card poster-ink is cream,
    // so the code's ink must be one every token set in index.css leaves black
    const css = readFileSync(resolve(import.meta.dirname, '../../../../src/styles/index.css'), 'utf8');
    const values = [...css.matchAll(/--photo-ink:\s*([^;]+);/g)].map((m) => m[1].trim());
    expect(values.length).toBeGreaterThan(0);
    expect(new Set(values)).toEqual(new Set(['#000000']));
    const themed = [...css.matchAll(/--color-photo-ink:\s*([^;]+);/g)].map((m) => m[1].trim());
    expect(themed).toEqual(['var(--photo-ink)']);
    // And the white behind it is never repointed either
    expect([...css.matchAll(/--color-photo-white:\s*([^;]+);/g)].map((m) => m[1].trim())).toEqual([
      'var(--photo-white)',
    ]);
  });
});
