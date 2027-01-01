import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import AdminCreatorsMainContainer from '@/components/admin/creators/AdminCreatorsMainContainer';
import CreatorPayoutItem from '@/components/admin/creators/CreatorPayoutItem';
import { cancelBounty, getCreatorPayouts, markBountiesPaid, releaseBounty } from '@/api/creatorPayoutsApi';
import { downloadCsv } from '@/utils/admin/creatorPayouts';

vi.mock('@/api/creatorPayoutsApi', () => ({
  getCreatorPayouts: vi.fn(),
  markBountiesPaid: vi.fn(),
  releaseBounty: vi.fn(),
  cancelBounty: vi.fn(),
}));
vi.mock('@/utils/admin/creatorPayouts', async (importOriginal) => ({ ...(await importOriginal()), downloadCsv: vi.fn() }));

const RULES = { cents: { REGULAR: 500, PREMIUM: 1000 }, currency: 'usd', monthlyPayments: 2, yearlyPayments: 1, refundDays: 14 };
const bounty = (id, follower, status, fields = {}) => ({
  id,
  follower,
  status,
  plan: 'REGULAR',
  amountCents: 500,
  currency: 'usd',
  monthlyPayments: 2,
  yearlyPayments: 0,
  earnedAt: '2026-11-20T10:00:00Z',
  payableAt: '2026-12-04T10:00:00Z',
  ...fields,
});
const SAM = {
  id: 'p1',
  code: 'SAMTRAVELS',
  label: 'Sam’s Travels on YouTube',
  active: true,
  creator: { name: 'Sam Rivers', email: 'sam@example.test' },
  signUps: 40,
  paying: 6,
  payableCents: 1500,
  paidCents: 500,
  counts: {},
  bounties: [
    bounty('b-paid', 'Ana Silva', 'PAID', { paidAt: '2026-11-14T10:00:00Z', paidNote: 'PayPal 5HT8' }),
    bounty('b-riley', 'Riley Shaw', 'PAYABLE', { plan: 'PREMIUM', amountCents: 1000 }),
    bounty('b-held', 'Ben Silva', 'HELD', { holdReason: 'SAME_CARD' }),
    bounty('b-noor', 'Noor Haddad', 'PAYABLE'),
    bounty('b-ola', null, 'EARNING', { monthlyPayments: 1, earnedAt: null, payableAt: null }),
  ],
};
const TALK = { id: 'p2', code: 'TRAVELTALK', label: 'Podcast', active: false, creator: null, signUps: 2, paying: 0, payableCents: 0, paidCents: 0, counts: {}, bounties: [] };

const byId = (id) => document.getElementById(id);
const press = async (el) => {
  await act(async () => {
    fireEvent.click(el);
  });
};
const renderPage = async () => {
  await act(async () => {
    render(
      <MemoryRouter>
        <AdminCreatorsMainContainer />
      </MemoryRouter>,
    );
  });
};

beforeEach(() => {
  for (const fn of [getCreatorPayouts, markBountiesPaid, releaseBounty, cancelBounty, downloadCsv]) fn.mockReset();
  vi.spyOn(console, 'error').mockImplementation(() => {});
});

describe('CreatorPayoutItem', () => {
  it('shows the code, the creator’s account, its totals, and held and payable followers first', () => {
    render(<CreatorPayoutItem creator={SAM} rules={RULES} busyId={null} onMarkPaid={() => {}} onRelease={() => {}} onCancel={() => {}} />);
    const card = document.querySelector('[data-creator-payout="SAMTRAVELS"]');
    expect(byId('creator-p1-heading').textContent).toBe('SAMTRAVELS');
    expect(card.querySelector('[data-creator-account]').textContent).toBe('Sam Rivers (sam@example.test)');
    expect(card.querySelector('[data-creator-total="Payable now"]').textContent).toBe('$15.00');
    expect(card.querySelector('[data-creator-total="Paid so far"]').textContent).toBe('$5.00');
    const rows = [...card.querySelectorAll('[data-bounty-status]')];
    expect(rows.map((row) => row.getAttribute('data-bounty-status'))).toEqual(['HELD', 'PAYABLE', 'PAYABLE', 'EARNING', 'PAID']);
    expect(rows[1].textContent).toContain('Riley Shaw · First Class, $10.00');
    expect(rows[3].textContent).toContain('An account since deleted');
    expect(rows[3].textContent).toContain('1 of 2 monthly payments so far');
    expect(rows[4].textContent).toContain('PayPal 5HT8');
    expect(screen.getByLabelText('Mark $15.00 paid to SAMTRAVELS')).toBeTruthy();
  });

  it('has nothing to pay, and says so, for a code with no paying follower', () => {
    render(<CreatorPayoutItem creator={TALK} rules={RULES} busyId={null} onMarkPaid={() => {}} onRelease={() => {}} onCancel={() => {}} />);
    expect(screen.getByText('No follower has paid yet.')).toBeTruthy();
    expect(screen.getByText('No account linked')).toBeTruthy();
    expect(screen.getByText('Off')).toBeTruthy();
    expect(screen.queryByText(/^Mark /)).toBeNull();
  });

  it('shows ten followers, then all of them', async () => {
    const many = { ...TALK, bounties: Array.from({ length: 12 }, (_, i) => bounty(`b${i}`, `Follower ${i}`, 'WAITING')) };
    render(<CreatorPayoutItem creator={many} rules={RULES} busyId={null} onMarkPaid={() => {}} onRelease={() => {}} onCancel={() => {}} />);
    expect(document.querySelectorAll('[data-bounty-status]')).toHaveLength(10);
    await press(screen.getByText('Show all 12'));
    expect(document.querySelectorAll('[data-bounty-status]')).toHaveLength(12);
  });
});

describe('AdminCreatorsMainContainer', () => {
  it('states the rule and what’s due, and downloads it', async () => {
    getCreatorPayouts.mockResolvedValue({ creators: [SAM, TALK], rules: RULES });
    await renderPage();
    expect(screen.getByText(/A creator earns \$5\.00 for each follower who pays for Business and \$10\.00 for First Class/)).toBeTruthy();
    expect(document.querySelector('[data-creators-due]').textContent).toBe('$15.00 payable now, to one creator.');
    expect(screen.getByRole('link', { name: 'promo codes page' }).getAttribute('href')).toBe('/admin/promo-codes');
    await press(screen.getByText('Download what’s due (.csv)'));
    expect(downloadCsv).toHaveBeenCalledTimes(1);
    expect(downloadCsv.mock.calls[0][0]).toContain('SAMTRAVELS');
    expect(downloadCsv.mock.calls[0][1]).toMatch(/^creator-payouts-due-\d{4}-\d{2}-\d{2}\.csv$/);
  });

  it('says when nothing is due, or when the list can’t load', async () => {
    getCreatorPayouts.mockResolvedValueOnce({ creators: [TALK], rules: RULES });
    await renderPage();
    expect(document.querySelector('[data-creators-due]').textContent).toBe('Nothing is payable now.');
    expect(screen.getByText('Download what’s due (.csv)').closest('button').disabled).toBe(true);
    getCreatorPayouts.mockRejectedValueOnce(new Error('x'));
    await press(screen.getByLabelText('Reload the creator payouts'));
    expect(screen.getByText('The payouts couldn’t be loaded.').getAttribute('role')).toBe('alert');
  });

  it('marks a creator’s payable bounties paid with the payment’s reference', async () => {
    getCreatorPayouts.mockResolvedValue({ creators: [SAM, TALK], rules: RULES });
    markBountiesPaid.mockResolvedValue({ paid: { count: 2, cents: 1500 } });
    await renderPage();
    await press(screen.getByLabelText('Mark $15.00 paid to SAMTRAVELS'));
    const dialog = screen.getByRole('dialog');
    expect(within(dialog).getByText('Mark $15.00 paid to SAMTRAVELS')).toBeTruthy();
    expect(dialog.textContent).toContain('Send Sam Rivers $15.00 by PayPal or Wise first, for 2 followers.');
    await press(within(dialog).getByText('Mark paid'));
    expect(byId('mark-paid-note-error').textContent).toBe('Add the payment’s reference, so it can be found later.');
    expect(markBountiesPaid).not.toHaveBeenCalled();
    fireEvent.change(byId('mark-paid-note'), { target: { value: ' PayPal 7XK2 ' } });
    await press(within(dialog).getByText('Mark paid'));
    expect(markBountiesPaid).toHaveBeenCalledWith(['b-riley', 'b-noor'], 'PayPal 7XK2');
    expect(screen.queryByRole('dialog')).toBeNull();
    expect(screen.getByText('$15.00 marked paid to SAMTRAVELS.')).toBeTruthy();
    expect(getCreatorPayouts).toHaveBeenCalledTimes(2);
  });

  it('shows a refusal to mark paid in the dialog', async () => {
    getCreatorPayouts.mockResolvedValue({ creators: [SAM], rules: RULES });
    markBountiesPaid.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Some of these aren’t payable any more.' }));
    await renderPage();
    await press(screen.getByLabelText('Mark $15.00 paid to SAMTRAVELS'));
    fireEvent.change(byId('mark-paid-note'), { target: { value: 'Wise 1' } });
    await press(screen.getByText('Mark paid'));
    expect(within(screen.getByRole('dialog')).getByText('Some of these aren’t payable any more.')).toBeTruthy();
  });

  it('pays a held bounty, or cancels it after asking', async () => {
    getCreatorPayouts.mockResolvedValue({ creators: [SAM], rules: RULES });
    releaseBounty.mockResolvedValue({ bounty: { id: 'b-held', status: 'WAITING' } });
    cancelBounty.mockResolvedValue({ bounty: { id: 'b-held', status: 'CANCELLED' } });
    await renderPage();
    await press(screen.getByLabelText('Pay SAMTRAVELS for Ben Silva'));
    expect(releaseBounty).toHaveBeenCalledWith('b-held');
    expect(screen.getByText('The bounty for Ben Silva will be paid as any other.')).toBeTruthy();

    await press(screen.getByLabelText('Cancel SAMTRAVELS’s bounty for Ben Silva'));
    const dialog = screen.getByRole('dialog');
    expect(within(dialog).getByText('Cancel $5.00 for Ben Silva?')).toBeTruthy();
    await press(within(dialog).getByText('Keep it held'));
    expect(cancelBounty).not.toHaveBeenCalled();
    await press(screen.getByLabelText('Cancel SAMTRAVELS’s bounty for Ben Silva'));
    await press(within(screen.getByRole('dialog')).getByText('Cancel it'));
    expect(cancelBounty).toHaveBeenCalledWith('b-held');
    expect(screen.getByText('The bounty for Ben Silva is cancelled.')).toBeTruthy();
  });

  it('says when a held bounty can’t be paid', async () => {
    getCreatorPayouts.mockResolvedValue({ creators: [SAM], rules: RULES });
    releaseBounty.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'That bounty isn’t held any more.' }));
    await renderPage();
    await press(screen.getByLabelText('Pay SAMTRAVELS for Ben Silva'));
    expect(screen.getByText('That bounty isn’t held any more.').getAttribute('role')).toBe('alert');
  });
});
