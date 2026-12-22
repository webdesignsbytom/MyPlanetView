import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import ShareLinkBox from '@/components/common/ShareLinkBox';
import { INPUT_SURFACE_CLASS } from '@/components/ui/TextInput';
import { trackShare } from '@/utils/analytics/siteActions';

vi.mock('@/utils/analytics/siteActions', () => ({ trackShare: vi.fn() }));

const LINK = 'https://myplanetview.me/shared/ABCD-EFGH-JKMN';
let writeText;

beforeEach(() => {
  vi.clearAllMocks();
  writeText = vi.fn().mockResolvedValue();
  Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText } });
});
afterEach(() => vi.useRealTimers());

describe('ShareLinkBox', () => {
  it('shows the link, copies it from the icon in the field, ticks it for a moment, and tells analytics a plain word', async () => {
    vi.useFakeTimers();
    render(<ShareLinkBox link={LINK} contentType='map' details={<p>Share code ABCD-EFGH-JKMN</p>} />);
    expect(screen.getByLabelText('Share link').value).toBe(LINK);
    expect(screen.getByText('Share code ABCD-EFGH-JKMN')).toBeTruthy();
    const copy = screen.getByLabelText('Copy link');
    await act(async () => fireEvent.click(copy));
    expect(writeText).toHaveBeenCalledWith(LINK);
    expect(copy.getAttribute('data-copied')).toBe('true');
    expect(copy.getAttribute('data-share-link-copy')).toBe('copied');
    // Screen readers hear it
    expect(screen.getByText('Copied.').className).toBe('sr-only');
    expect(trackShare).toHaveBeenCalledWith({ method: 'copy', contentType: 'map' });
    act(() => {
      vi.advanceTimersByTime(2500);
    });
    expect(copy.getAttribute('data-copied')).toBe('false');
  });

  it('names its buttons for what the link is to, says what to do once copied, and opens it in a new tab', async () => {
    render(<ShareLinkBox link={LINK} label='Link to Paris and Rome' name='Paris and Rome' copiedNote='Copied: paste it to whoever you like.' openable />);
    await act(async () => fireEvent.click(screen.getByLabelText('Copy the link to Paris and Rome')));
    expect(screen.getByText('Copied: paste it to whoever you like.').className).toBe('text-sm');
    expect(screen.getByLabelText('Share Paris and Rome')).toBeTruthy();
    const open = screen.getByLabelText('Open Paris and Rome (opens in a new tab)');
    expect(open.getAttribute('href')).toBe(LINK);
    expect(open.getAttribute('target')).toBe('_blank');
  });

  // 9 Dec 2026, the user's wish: the field as every other field, never square-cornered, and the
  // buttons small with icons, not two big ones stretched across; 21 Dec 2026, the user's wish: the
  // copy icon inside every share link's field, at its right, site wide
  it('draws the link as a text field with the copy icon inside it at its right, and small buttons with icons beside it', () => {
    render(<ShareLinkBox link={LINK} label='Link to your postcard' name='your postcard' openable />);
    const field = document.querySelector('[data-share-link-field]');
    const input = field.querySelector('input');
    expect(input.className).toContain(INPUT_SURFACE_CLASS);
    expect(input.value).toBe(LINK);
    // Room on the field's right for the icon
    expect(input.className).toContain('pr-12!');
    const copy = field.querySelector('button[data-share-link-copy]');
    expect(copy.getAttribute('aria-label')).toBe('Copy the link to your postcard');
    expect(copy.className).toContain('absolute');
    expect(copy.className).toContain('right-1');
    expect(copy.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    const row = document.querySelector('[data-share-link-row]');
    expect(row.className).toContain('sm:grid-cols-[minmax(0,1fr)_auto]');
    // Only Share and Open it are buttons, side by side on phones, under the field
    const actions = row.querySelector('[data-share-link-actions]');
    const buttons = [...actions.querySelectorAll('button, a')];
    expect(buttons.map((b) => b.textContent)).toEqual(['Share', 'Open it']);
    for (const button of buttons) {
      expect(button.className).toContain('btn-paper');
      expect(button.className).toContain('[--btn-pad-y:0.25rem]');
      expect(button.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    }
    expect(actions.className).toContain('grid-cols-2');
  });

  it('without an openable link leaves Share alone, the whole width on a phone', () => {
    render(<ShareLinkBox link={LINK} />);
    const actions = document.querySelector('[data-share-link-actions]');
    expect([...actions.querySelectorAll('button, a')].map((b) => b.textContent)).toEqual(['Share']);
    expect(actions.className).toContain('grid-cols-1');
  });

  it('puts more buttons on a row of their own, under the link’s', () => {
    render(
      <ShareLinkBox link={LINK}>
        <button type='button'>Delete</button>
      </ShareLinkBox>,
    );
    const actions = document.querySelector('[data-share-link-actions]');
    expect(actions.className).toContain('grid-cols-1');
    expect(actions.contains(screen.getByText('Delete'))).toBe(false);
    expect(document.querySelector('[data-share-link-row]').contains(screen.getByText('Delete'))).toBe(false);
  });

  it('says so when it can’t copy', async () => {
    writeText.mockRejectedValueOnce(new Error('denied'));
    render(<ShareLinkBox link={LINK} />);
    await act(async () => fireEvent.click(screen.getByLabelText('Copy link')));
    expect(screen.getByLabelText('Copy link').getAttribute('data-copied')).toBe('false');
    expect(screen.getByText('It couldn’t be copied here: select the link and copy it yourself.')).toBeTruthy();
    expect(trackShare).not.toHaveBeenCalled();
  });

  it('can leave the field out (its copy then a Copy link button), put its data on the field, and take more buttons', async () => {
    const { rerender } = render(
      <ShareLinkBox link={LINK} field={false}>
        <button type='button'>Delete</button>
      </ShareLinkBox>,
    );
    expect(screen.queryByLabelText('Share link')).toBeNull();
    expect(document.querySelector('[data-share-link-copy]')).toBeNull();
    const actions = document.querySelector('[data-share-link-actions]');
    expect([...actions.querySelectorAll('button')].map((b) => b.textContent)).toEqual(['Copy link', 'Share']);
    await act(async () => fireEvent.click(screen.getByText('Copy link')));
    expect(writeText).toHaveBeenCalledWith(LINK);
    expect(screen.getByText('Copied')).toBeTruthy();
    expect(screen.getByText('Delete')).toBeTruthy();
    rerender(<ShareLinkBox link={LINK} label='Your invite link' fieldProps={{ 'data-invite-link': '' }} />);
    expect(screen.getByLabelText('Your invite link').hasAttribute('data-invite-link')).toBe(true);
  });

  it('asks before making a new link, and keeps asking when it failed', async () => {
    const onConfirm = vi.fn().mockResolvedValueOnce(false).mockResolvedValueOnce(undefined);
    render(<ShareLinkBox link={LINK} reset={{ label: 'Reset link', question: 'Make a new link? Anyone using the old one loses access.', busy: false, onConfirm }} />);
    fireEvent.click(screen.getByText('Reset link'));
    expect(screen.getByText(/Anyone using the old one loses access/)).toBeTruthy();
    fireEvent.click(screen.getByText('Keep this one'));
    expect(onConfirm).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Reset link'));
    // The question's own button: a failure keeps the question open
    await act(async () => fireEvent.click(screen.getByText('Reset link')));
    expect(screen.getByText('Keep this one')).toBeTruthy();
    await act(async () => fireEvent.click(screen.getByText('Reset link')));
    await waitFor(() => expect(screen.queryByText('Keep this one')).toBeNull());
    expect(onConfirm).toHaveBeenCalledTimes(2);
  });

  // 9 Dec 2026, the user's wish: the share code and "Reset link" on one row
  it('puts the details and the reset’s link on one row, its question under it', () => {
    render(<ShareLinkBox link={LINK} details={<p>Share code ABCD-EFGH-JKMN</p>} reset={{ label: 'Reset link', question: 'Make a new link?', busy: false, onConfirm: vi.fn() }} />);
    const foot = document.querySelector('[data-share-link-foot]');
    expect(foot.className).toContain('grid-cols-[minmax(0,1fr)_auto]');
    expect([...foot.children].map((child) => child.textContent)).toEqual(['Share code ABCD-EFGH-JKMN', 'Reset link']);
    fireEvent.click(screen.getByText('Reset link'));
    // The question replaces the link, under the row, which keeps the details alone
    expect(foot.contains(screen.getByText('Make a new link?'))).toBe(false);
    expect([...foot.children].map((child) => child.textContent)).toEqual(['Share code ABCD-EFGH-JKMN']);
    expect(foot.className).not.toContain('grid-cols-');
  });

  it('offers no new link without a reset', () => {
    render(<ShareLinkBox link={LINK} />);
    expect(screen.queryByText('Reset link')).toBeNull();
  });

  // 17 Dec 2026, the user's design for the share dialog; 21 Dec 2026, the copy an icon in the field
  it('as the share dialog’s own link: a link icon at the field’s left, the copy icon at its right, the burgundy Share beside it, the reset at the right', async () => {
    const onConfirm = vi.fn().mockResolvedValue();
    const { container } = render(
      <ShareLinkBox feature link={LINK} name='Our map' reset={{ label: 'Reset link', question: 'Make a new link?', onConfirm }} />,
    );
    expect(container.querySelector('[data-share-link-feature]')).toBeTruthy();
    const field = screen.getByLabelText('Share link');
    expect(field.value).toBe(LINK);
    expect(field.className).toContain('pl-10!');
    expect(field.className).toContain('pr-12!');
    // The link's icon sits in the field, hidden from screen readers
    expect(field.parentElement.querySelector(':scope > svg[aria-hidden="true"]')).toBeTruthy();
    // The copy is the icon inside the field at its right, no button of words
    const copy = screen.getByLabelText('Copy the link to Our map');
    expect(copy.closest('[data-share-link-field]')).toBe(field.parentElement);
    expect(copy.className).toContain('right-1');
    expect(screen.queryByText('Copy link')).toBeNull();
    // Share is the burgundy button with its icon and word (21 Dec 2026, the design lab's boarding
    // pass), still named for what it shares, beside the field on every screen
    const share = screen.getByLabelText('Share Our map');
    expect(share.textContent).toBe('Share');
    expect(share.querySelector('svg')).toBeTruthy();
    expect(share.className).toContain('btn-poster');
    const row = container.querySelector('[data-share-link-feature]');
    expect(row.className).toContain('grid-cols-[minmax(0,1fr)_auto]');
    expect(row.className).not.toContain('sm:grid-cols');
    // Reset link under them at the right
    const reset = screen.getByText('Reset link');
    expect(reset.className).toContain('justify-self-end');
    fireEvent.click(reset);
    fireEvent.click(screen.getByText('Reset link'));
    await waitFor(() => expect(onConfirm).toHaveBeenCalled());
    await act(async () => fireEvent.click(copy));
    expect(writeText).toHaveBeenCalledWith(LINK);
  });

  // 21 Dec 2026, the user's wish: "put make a new link on the top right on the same row as the
  // text 'share link'"
  it('with a title, names the field over it, the reset at the right of that row and not under it', async () => {
    const onConfirm = vi.fn();
    const { container } = render(
      <ShareLinkBox feature title='Share link' link={LINK} reset={{ label: 'Make a new link', question: 'Make a new link?', onConfirm }} />,
    );
    const row = container.querySelector('[data-share-link-title]');
    expect(row.querySelector('label').textContent).toBe('Share link');
    expect(row.querySelector('label').getAttribute('for')).toBe(screen.getByLabelText('Share link').id);
    expect(row.querySelector('button').textContent).toBe('Make a new link');
    expect(container.querySelector('[data-share-link-foot]')).toBeNull();
    // Asked first, under the link as before
    fireEvent.click(screen.getByText('Make a new link'));
    expect(row.querySelector('button')).toBeNull();
    expect(screen.getByText('Make a new link?')).toBeTruthy();
    fireEvent.click(screen.getByText('Make a new link'));
    await waitFor(() => expect(onConfirm).toHaveBeenCalled());
  });

  it('Share opens the share dialog with the place’s own message', async () => {
    render(<ShareLinkBox link={LINK} message='Have a look at my travel map on My Planet View:' subject='My map' />);
    fireEvent.click(screen.getByLabelText('Share the link'));
    const dialog = await screen.findByRole('dialog');
    expect(dialog.getAttribute('aria-labelledby')).toBeTruthy();
    expect(screen.getByLabelText('Your message').value).toBe('Have a look at my travel map on My Planet View:');
    fireEvent.click(screen.getByLabelText('Close'));
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull());
  });
});
