import React from 'react';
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
    expect(svg.getAttribute('class')).toContain('text-poster-ink');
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
});
