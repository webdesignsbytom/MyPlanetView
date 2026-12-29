import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { render } from '@testing-library/react';
import useTravelDeskShown from '@/hooks/useTravelDeskShown';
import useOffers from '@/hooks/useOffers';

vi.mock('@/hooks/useOffers', () => ({ default: vi.fn() }));

const offer = (over) => ({ id: over.id, placements: ['TRAVEL_DESK'], weight: 1, kind: 'HOTEL', countryCode: null, ...over });

function Probe({ codes, enabled }) {
  return <i data-shown={String(useTravelDeskShown(codes, enabled === undefined ? undefined : { enabled }))} />;
}
const shown = (offers, codes, enabled) => {
  useOffers.mockReturnValue({ offers, loading: false, error: null });
  return render(<Probe codes={codes} enabled={enabled} />).container.querySelector('i').getAttribute('data-shown');
};

// 29 Dec 2026, the user's wish: the partners' desk hidden until there are real partners
describe('useTravelDeskShown', () => {
  it('is false with no offers, or none the desk would show for the place', () => {
    expect(shown([], ['FR'])).toBe('false');
    expect(shown([offer({ id: 'it', countryCode: 'IT' }), offer({ id: 'g', placements: ['GALLERY'] })], ['FR'])).toBe('false');
  });

  it('is true for an offer of the place’s own, or a general one', () => {
    expect(shown([offer({ id: 'fr', countryCode: 'FR' })], ['FR'])).toBe('true');
    expect(shown([offer({ id: 'any' })], ['JP', 'KR'])).toBe('true');
    // A UK nation's offers are the UK's
    expect(shown([offer({ id: 'gb', countryCode: 'GB' })], ['GB-SCT'])).toBe('true');
  });

  it('asks for the offers only while enabled, and is false until then', () => {
    expect(shown([offer({ id: 'any' })], ['FR'], false)).toBe('false');
    expect(useOffers).toHaveBeenLastCalledWith({ enabled: false });
    shown([], ['FR']);
    expect(useOffers).toHaveBeenLastCalledWith({ enabled: true });
  });
});
