import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import ShareCardDialog from '@/components/shareCard/ShareCardDialog';
import ShareLinkChoices from '@/components/shareCard/ShareLinkChoices';
import { openAddress } from '@/utils/sharing/shareTargets';
import { trackShare } from '@/utils/analytics/siteActions';
import { drawShareCard } from '@/utils/shareCard/drawShareCard';

vi.mock('@/utils/analytics/siteActions', () => ({ trackShare: vi.fn() }));
vi.mock('@/utils/sharing/shareTargets', async (importOriginal) => ({ ...(await importOriginal()), openAddress: vi.fn() }));
vi.mock('@/utils/shareCard/drawShareCard', () => ({ drawShareCard: vi.fn() }));

const URL_ = 'https://myplanetview.me/challenges/join/CHA2-YR5R-DTRP';
const MESSAGE = 'Charlie challenges you to Two years on the road. Try and beat Charlie on My Planet View:';
const buttons = () => [...document.querySelectorAll('[data-send-via]')].map((b) => b.getAttribute('data-send-via'));
const touchScreen = (touch) => {
  window.matchMedia = vi.fn((query) => ({ matches: touch && query === '(pointer: coarse)', addEventListener: () => {}, removeEventListener: () => {} }));
};

beforeEach(() => {
  vi.clearAllMocks();
  touchScreen(false);
});
afterEach(() => {
  delete window.matchMedia;
  delete navigator.share;
});

describe('ShareLinkChoices', () => {
  it('starts with the ready-made message and shows the link that goes after it', () => {
    render(<ShareLinkChoices url={URL_} message={MESSAGE} subject='Charlie challenges you' contentType='challenge' />);
    expect(screen.getByLabelText('Your message').value).toBe(MESSAGE);
    expect(screen.getByLabelText('The link goes after it').value).toBe(URL_);
  });

  it('draws each way as its mark alone on a gold circle, named for screen readers and in a tooltip, listed as "Send it with" under a rule', () => {
    render(<ShareLinkChoices url={URL_} message={MESSAGE} />);
    const list = screen.getByRole('list', { name: 'Send it with' });
    const whatsapp = list.querySelector('[data-send-via="whatsapp"]');
    expect(whatsapp.getAttribute('aria-label')).toBe('WhatsApp');
    expect(whatsapp.getAttribute('title')).toBe('WhatsApp');
    expect(whatsapp.className).toContain('rounded-full');
    expect(whatsapp.className).toContain('bg-(--atlas-gold)');
    expect(whatsapp.querySelector('svg')).toBeTruthy();
    // No words beside the marks
    expect(whatsapp.textContent).toBe('');
    expect(list.textContent).toBe('');
    // As many to a row as fit, spread from edge to edge
    expect(list.className).toContain('grid-cols-[repeat(auto-fill,3.5rem)]');
    expect(list.className).toContain('justify-between');
    expect(document.querySelector('[data-send-rule]')).toBeTruthy();
  });

  it('puts each copy inside its field, at its right: no copy buttons beside the fields', () => {
    render(<ShareLinkChoices url={URL_} message={MESSAGE} />);
    const message = document.querySelector('[data-copy-field="message"]');
    expect(message.querySelector('textarea').id).toBe(screen.getByLabelText('Your message').id);
    expect(message.querySelector('button').getAttribute('aria-label')).toBe('Copy the message and link');
    const link = document.querySelector('[data-copy-field="link"]');
    expect(link.querySelector('input').value).toBe(URL_);
    expect(link.querySelector('button').getAttribute('aria-label')).toBe('Copy link');
    expect(screen.queryByText('Copy message')).toBeNull();
    expect(screen.queryByText('Copy link')).toBeNull();
  });

  it('a computer gets chat apps, email and social sites, each named for its app', () => {
    render(<ShareLinkChoices url={URL_} message={MESSAGE} />);
    expect(buttons()).toEqual(['whatsapp', 'telegram', 'email', 'facebook', 'x']);
    expect(screen.getByRole('button', { name: 'WhatsApp' })).toBeTruthy();
    expect(screen.getByRole('button', { name: 'Email' })).toBeTruthy();
  });

  it('a phone adds texts and Messenger, and More where it has a share sheet', () => {
    touchScreen(true);
    navigator.share = vi.fn().mockResolvedValue();
    render(<ShareLinkChoices url={URL_} message={MESSAGE} />);
    expect(buttons()).toEqual(['whatsapp', 'telegram', 'messenger', 'text', 'email', 'facebook', 'x', 'sheet']);
    expect(screen.getByRole('button', { name: 'Text message' })).toBeTruthy();
  });

  it('sends the message as changed, opening the app’s address, and tells analytics which way', () => {
    render(<ShareLinkChoices url={URL_} message={MESSAGE} subject='Charlie challenges you' contentType='challenge' />);
    fireEvent.change(screen.getByLabelText('Your message'), { target: { value: 'Race you!' } });
    fireEvent.click(screen.getByRole('button', { name: 'WhatsApp' }));
    expect(openAddress).toHaveBeenCalledWith(`https://wa.me/?text=${encodeURIComponent(`Race you! ${URL_}`)}`);
    expect(trackShare).toHaveBeenCalledWith({ method: 'whatsapp', contentType: 'challenge' });
    // Email: the sender's own email app, never sent by us
    fireEvent.click(screen.getByRole('button', { name: 'Email' }));
    expect(openAddress).toHaveBeenLastCalledWith(
      `mailto:?subject=${encodeURIComponent('Charlie challenges you')}&body=${encodeURIComponent(`Race you!\n\n${URL_}`)}`,
    );
  });

  it('More hands the words and link to the share sheet', async () => {
    navigator.share = vi.fn().mockResolvedValue();
    render(<ShareLinkChoices url={URL_} message={MESSAGE} subject='Charlie challenges you' contentType='challenge' />);
    await act(async () => fireEvent.click(screen.getByRole('button', { name: 'More' })));
    expect(navigator.share).toHaveBeenCalledWith({ title: 'Charlie challenges you', text: MESSAGE, url: URL_ });
    expect(trackShare).toHaveBeenCalledWith({ method: 'sheet', contentType: 'challenge' });
  });

  it('copies the link, or the message with the link, the icon ticked, and says when it can’t', async () => {
    const writeText = vi.fn().mockResolvedValue();
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText } });
    render(<ShareLinkChoices url={URL_} message={MESSAGE} />);
    const copyLink = screen.getByRole('button', { name: 'Copy link' });
    const copyMessage = screen.getByRole('button', { name: 'Copy the message and link' });
    await act(async () => fireEvent.click(copyLink));
    expect(writeText).toHaveBeenLastCalledWith(URL_);
    expect(screen.getByText('The link is copied.').className).toBe('sr-only');
    expect(copyLink.getAttribute('data-copied')).toBe('true');
    await act(async () => fireEvent.click(copyMessage));
    expect(writeText).toHaveBeenLastCalledWith(`${MESSAGE} ${URL_}`);
    expect(screen.getByText('The message and link are copied.')).toBeTruthy();
    // Only the icon last pressed is ticked
    expect(copyMessage.getAttribute('data-copied')).toBe('true');
    expect(copyLink.getAttribute('data-copied')).toBe('false');
    writeText.mockRejectedValueOnce(new Error('denied'));
    await act(async () => fireEvent.click(copyLink));
    expect(screen.getByText('It couldn’t be copied here: select it and copy it yourself.').className).toBe('text-sm');
    expect(document.querySelectorAll('[data-copied="true"]')).toHaveLength(0);
  });

  it('ticks the copy icon for a moment only', async () => {
    vi.useFakeTimers();
    try {
      Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: vi.fn().mockResolvedValue() } });
      render(<ShareLinkChoices url={URL_} message={MESSAGE} />);
      const copyLink = screen.getByRole('button', { name: 'Copy link' });
      await act(async () => fireEvent.click(copyLink));
      expect(copyLink.getAttribute('data-copied')).toBe('true');
      act(() => vi.advanceTimersByTime(2500));
      expect(copyLink.getAttribute('data-copied')).toBe('false');
    } finally {
      vi.useRealTimers();
    }
  });
});

describe('ShareCardDialog with a link', () => {
  it('is the share dialog for a link alone: its title and a line on what to do on the lighter strip, and never the picture’s drawing', async () => {
    render(<ShareCardDialog link={{ url: URL_, message: MESSAGE, subject: 'S', contentType: 'challenge' }} title='Share the link' onClose={() => {}} />);
    const dialog = screen.getByRole('dialog');
    expect(dialog.getAttribute('aria-labelledby')).toBe(screen.getByRole('heading', { name: 'Share the link' }).id);
    const heading = document.querySelector('[data-share-heading]');
    expect(heading.textContent).toContain('Share the link');
    expect(heading.textContent).toContain('Choose how to send it. You can change the message first.');
    expect(screen.getByLabelText('Your message').value).toBe(MESSAGE);
    expect(drawShareCard).not.toHaveBeenCalled();
  });
});
