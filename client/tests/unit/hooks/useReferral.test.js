import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import useReferral, { keptReferral, preloadReferral } from '@/hooks/useReferral';
import { createReferral, getReferral } from '@/api/referralsApi';
import { clearPanelCache } from '@/utils/data/panelCache';
import { SIGN_UP_PAGE_URL } from '@/utils/constants/routes';

vi.mock('@/api/referralsApi', () => ({ getReferral: vi.fn(), createReferral: vi.fn() }));

// The member's invite link, kept for the visit (21 Dec 2026: Settings' "A free month from you"
// and the account page's "Invite a friend" both show it)
const REFERRAL = { code: 'CHARLIE2345', perYear: 12, friendsJoined: 1 };

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
});

describe('useReferral', () => {
  it('fetches the invite and gives its link on the sign-up page', async () => {
    getReferral.mockResolvedValue({ referral: REFERRAL });
    const { result } = renderHook(() => useReferral());
    expect(result.current.referral).toBeNull();
    expect(result.current.link).toBeNull();
    await waitFor(() => expect(result.current.referral).toEqual(REFERRAL));
    expect(result.current.link).toBe(`${window.location.origin}${SIGN_UP_PAGE_URL}?code=CHARLIE2345`);
    expect(keptReferral()).toEqual(REFERRAL);
  });

  it('shows what the map’s loading screen fetched at once, and asks again quietly', async () => {
    getReferral.mockResolvedValue({ referral: REFERRAL });
    await preloadReferral();
    expect(getReferral).toHaveBeenCalledTimes(1);
    getReferral.mockResolvedValue({ referral: { ...REFERRAL, friendsJoined: 2 } });
    const { result } = renderHook(() => useReferral());
    expect(result.current.referral).toEqual(REFERRAL);
    await waitFor(() => expect(result.current.referral.friendsJoined).toBe(2));
    expect(getReferral).toHaveBeenCalledTimes(2);
  });

  it('shares the fetch the loading screen has on its way', async () => {
    let answer;
    getReferral.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    preloadReferral();
    const { result } = renderHook(() => useReferral());
    await act(async () => answer({ referral: REFERRAL }));
    expect(result.current.referral).toEqual(REFERRAL);
    expect(getReferral).toHaveBeenCalledTimes(1);
  });

  it('makes the code, keeps it, and never lets an older answer take it away', async () => {
    let late;
    getReferral.mockReturnValue(new Promise((resolve) => (late = resolve)));
    createReferral.mockResolvedValue({ referral: REFERRAL });
    const { result } = renderHook(() => useReferral());
    await act(async () => result.current.make());
    expect(result.current.link).toContain('?code=CHARLIE2345');
    expect(result.current.busy).toBe(false);
    // The first read, from before the code, arrives late
    await act(async () => late({ referral: { code: null, perYear: 12 } }));
    expect(result.current.referral).toEqual(REFERRAL);
    expect(keptReferral()).toEqual(REFERRAL);
  });

  it('says what went wrong, but a quiet check that fails keeps the copy', async () => {
    getReferral.mockRejectedValue(new Error('x'));
    const { result, unmount } = renderHook(() => useReferral());
    await waitFor(() => expect(result.current.error).toBe('Your invite couldn’t be loaded.'));
    unmount();

    getReferral.mockResolvedValueOnce({ referral: REFERRAL });
    await preloadReferral();
    getReferral.mockRejectedValueOnce(new Error('x'));
    const again = renderHook(() => useReferral());
    await act(async () => {});
    expect(again.result.current.referral).toEqual(REFERRAL);
    expect(again.result.current.error).toBeNull();

    createReferral.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Verify your email first.' }));
    await act(async () => again.result.current.make());
    expect(again.result.current.error).toBe('Verify your email first.');
  });
});
