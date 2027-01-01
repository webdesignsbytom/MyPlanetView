// The Pricing page's currency and its picker (docs/API.md "Prices in your currency"; job 5):
// src/hooks/useAccountCurrency.js and src/components/plans/CurrencyPicker.jsx
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, renderHook, screen, waitFor } from '@testing-library/react';
import useAccountCurrency from '@/hooks/useAccountCurrency';
import CurrencyPicker from '@/components/plans/CurrencyPicker';
import { useAuth } from '@/auth/AuthContext';
import { getBilling, saveCurrency } from '@/api/plansApi';
import { CURRENCY_KEY } from '@/utils/plans/currency';

vi.mock('@/auth/AuthContext', () => ({ useAuth: vi.fn() }));
vi.mock('@/api/plansApi', () => ({ getBilling: vi.fn(), saveCurrency: vi.fn() }));

const signedInAs = (id) => useAuth.mockReturnValue({ user: id ? { id } : null });

beforeEach(() => {
  vi.clearAllMocks();
  getBilling.mockResolvedValue({ currency: 'CAD', currencyFixed: false });
  saveCurrency.mockImplementation((currency) => Promise.resolve({ currency, fixed: false }));
});

describe('useAccountCurrency', () => {
  it('signed out, is this browser’s pick, and a pick stays in the browser alone', () => {
    signedInAs(null);
    const { result } = renderHook(() => useAccountCurrency());
    expect(result.current).toMatchObject({ currency: 'GBP', fixed: false });
    act(() => result.current.pick('EUR'));
    expect(result.current.currency).toBe('EUR');
    expect(localStorage.getItem(CURRENCY_KEY)).toBe('EUR');
    expect(getBilling).not.toHaveBeenCalled();
    expect(saveCurrency).not.toHaveBeenCalled();
  });

  it('signed in, is the account’s, and a pick is kept on the account too', async () => {
    signedInAs('u1');
    const { result } = renderHook(() => useAccountCurrency());
    await waitFor(() => expect(result.current.currency).toBe('CAD'));
    act(() => result.current.pick('AUD'));
    expect(result.current.currency).toBe('AUD');
    expect(saveCurrency).toHaveBeenCalledWith('AUD');
    expect(localStorage.getItem(CURRENCY_KEY)).toBe('AUD');
  });

  it('once the account is billed in one, it’s fixed and a pick changes nothing', async () => {
    signedInAs('u1');
    getBilling.mockResolvedValue({ currency: 'USD', currencyFixed: true });
    const { result } = renderHook(() => useAccountCurrency());
    await waitFor(() => expect(result.current).toMatchObject({ currency: 'USD', fixed: true }));
    act(() => result.current.pick('GBP'));
    expect(result.current.currency).toBe('USD');
    expect(saveCurrency).not.toHaveBeenCalled();
  });

  it('signed in, this browser follows the account’s currency, so the next page shows it from the start', async () => {
    signedInAs('u1');
    getBilling.mockResolvedValue({ currency: 'GBP', currencyFixed: true });
    // A browser with no pick (tests/unit/setup.js gives each test one)
    localStorage.removeItem(CURRENCY_KEY);
    const { result } = renderHook(() => useAccountCurrency());
    await waitFor(() => expect(result.current).toMatchObject({ currency: 'GBP', fixed: true }));
    expect(localStorage.getItem(CURRENCY_KEY)).toBe('GBP');
    // The account's saved pick: the same
    localStorage.setItem(CURRENCY_KEY, 'USD');
    getBilling.mockResolvedValue({ currency: 'CAD', currencyFixed: false });
    const again = renderHook(() => useAccountCurrency());
    await waitFor(() => expect(again.result.current.currency).toBe('CAD'));
    expect(localStorage.getItem(CURRENCY_KEY)).toBe('CAD');
    expect(saveCurrency).not.toHaveBeenCalled();
  });

  it('keeps this browser’s currency when GET /billing doesn’t answer', async () => {
    signedInAs('u1');
    getBilling.mockRejectedValue(new Error('offline'));
    const { result } = renderHook(() => useAccountCurrency());
    await waitFor(() => expect(getBilling).toHaveBeenCalled());
    expect(result.current.currency).toBe('GBP');
  });
});

describe('CurrencyPicker', () => {
  it('is the site’s dropdown of the five currencies, and says the one picked', () => {
    const onPick = vi.fn();
    const { container } = render(<CurrencyPicker currency='GBP' onPick={onPick} />);
    const select = screen.getByLabelText('Prices in');
    expect(select.classList.contains('app-select')).toBe(true);
    expect([...select.options].map((option) => option.value)).toEqual(['GBP', 'USD', 'EUR', 'CAD', 'AUD']);
    fireEvent.change(select, { target: { value: 'USD' } });
    expect(onPick).toHaveBeenCalledWith('USD');
    expect(container.querySelector('[data-currency-picker]').dataset.currencyPicker).toBe('GBP');
  });

  // 19 Dec 2026, the user's wish: no line saying which currency the account pays in
  it('shows nothing once the account is billed in a currency', () => {
    const { container } = render(<CurrencyPicker currency='USD' fixed />);
    expect(container.innerHTML).toBe('');
  });
});
