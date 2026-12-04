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

const URL_ = 'https://myplanetview.com/challenges/join/CHA2-YR5R-DTRP';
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
    expect(screen.getByText(URL_)).toBeTruthy();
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

  it('copies the link, or the message with the link, and says when it can’t', async () => {
    const writeText = vi.fn().mockResolvedValue();
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText } });
    render(<ShareLinkChoices url={URL_} message={MESSAGE} />);
    await act(async () => fireEvent.click(screen.getByText('Copy link')));
    expect(writeText).toHaveBeenLastCalledWith(URL_);
    expect(screen.getByText('The link is copied.')).toBeTruthy();
    await act(async () => fireEvent.click(screen.getByText('Copy the message')));
    expect(writeText).toHaveBeenLastCalledWith(`${MESSAGE} ${URL_}`);
    expect(screen.getByText('The message and link are copied.')).toBeTruthy();
    writeText.mockRejectedValueOnce(new Error('denied'));
    await act(async () => fireEvent.click(screen.getByText('Copy link')));
    expect(screen.getByText('It couldn’t be copied here: select it and copy it yourself.')).toBeTruthy();
  });
});

describe('ShareCardDialog with a link', () => {
  it('is the share dialog for a link alone: its title, a line on what to do, and never the picture’s drawing', async () => {
    render(<ShareCardDialog link={{ url: URL_, message: MESSAGE, subject: 'S', contentType: 'challenge' }} title='Share the link' onClose={() => {}} />);
    expect(screen.getByRole('dialog')).toBeTruthy();
    expect(screen.getByText('Share the link')).toBeTruthy();
    expect(screen.getByText('Choose how to send it. You can change the message first.')).toBeTruthy();
    expect(screen.getByLabelText('Your message').value).toBe(MESSAGE);
    expect(drawShareCard).not.toHaveBeenCalled();
  });
});
