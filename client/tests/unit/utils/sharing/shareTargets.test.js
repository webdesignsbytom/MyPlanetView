// @vitest-environment node
import { afterEach, describe, expect, it, vi } from 'vitest';
import { SHARE_TARGETS, openAddress, opensInTab, targetsFor, withLink } from '@/utils/sharing/shareTargets';

const URL_ = 'https://myplanetview.com/challenges/join/CHA2-YR5R-DTRP';
const WORDS = 'Charlie challenges you to Most new countries this year. Try and beat Charlie on My Planet View:';
const hrefOf = (id, words = WORDS, subject = 'Charlie challenges you') => SHARE_TARGETS.find((t) => t.id === id).href({ words, url: URL_, subject });

afterEach(() => vi.unstubAllGlobals());

describe('withLink', () => {
  it('puts the link after the words, or sends the link alone', () => {
    expect(withLink('  Have a look:  ', URL_)).toBe(`Have a look: ${URL_}`);
    expect(withLink('', URL_)).toBe(URL_);
    expect(withLink(null, URL_)).toBe(URL_);
  });
});

describe('each way to send', () => {
  it('WhatsApp and a text take the words with the link, encoded', () => {
    expect(hrefOf('whatsapp')).toBe(`https://wa.me/?text=${encodeURIComponent(`${WORDS} ${URL_}`)}`);
    // The form both iPhones and Android phones read
    expect(hrefOf('text')).toBe(`sms:?&body=${encodeURIComponent(`${WORDS} ${URL_}`)}`);
  });

  it('Telegram and X take the link and the words apart, and leave out empty words', () => {
    expect(hrefOf('telegram')).toBe(`https://t.me/share/url?url=${encodeURIComponent(URL_)}&text=${encodeURIComponent(WORDS)}`);
    expect(hrefOf('telegram', '  ')).toBe(`https://t.me/share/url?url=${encodeURIComponent(URL_)}`);
    expect(hrefOf('x')).toBe(`https://x.com/intent/post?text=${encodeURIComponent(WORDS)}&url=${encodeURIComponent(URL_)}`);
    expect(hrefOf('x', '')).toBe(`https://x.com/intent/post?url=${encodeURIComponent(URL_)}`);
  });

  it('email opens the sender’s own email app, with a subject and the link under the words', () => {
    expect(hrefOf('email')).toBe(
      `mailto:?subject=${encodeURIComponent('Charlie challenges you')}&body=${encodeURIComponent(`${WORDS}\n\n${URL_}`)}`,
    );
    expect(hrefOf('email', 'Hi', '')).toBe(`mailto:?body=${encodeURIComponent(`Hi\n\n${URL_}`)}`);
  });

  it('Facebook and Messenger take the link alone', () => {
    expect(hrefOf('facebook')).toBe(`https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(URL_)}`);
    expect(hrefOf('messenger')).toBe(`fb-messenger://share/?link=${encodeURIComponent(URL_)}`);
  });

  it('words with symbols in them never break the address', () => {
    const href = hrefOf('whatsapp', 'Paris & Rome? 100% #travel');
    expect(new URL(href).searchParams.get('text')).toBe(`Paris & Rome? 100% #travel ${URL_}`);
  });
});

describe('targetsFor', () => {
  it('leaves texts and Messenger off a computer, and offers them on a touch screen', () => {
    expect(targetsFor().map((t) => t.id)).toEqual(['whatsapp', 'telegram', 'email', 'facebook', 'x']);
    expect(targetsFor({ touch: true }).map((t) => t.id)).toEqual(['whatsapp', 'telegram', 'messenger', 'text', 'email', 'facebook', 'x']);
  });
});

describe('opening one', () => {
  it('opens a website in a new tab, and an app’s address where it is', () => {
    expect(opensInTab('https://wa.me/?text=x')).toBe(true);
    expect(opensInTab('mailto:?body=x')).toBe(false);
    expect(opensInTab('sms:?&body=x')).toBe(false);
    expect(opensInTab('fb-messenger://share/?link=x')).toBe(false);
    const open = vi.fn();
    const assign = vi.fn();
    vi.stubGlobal('window', { open, location: { assign } });
    openAddress('https://wa.me/?text=x');
    expect(open).toHaveBeenCalledWith('https://wa.me/?text=x', '_blank', 'noopener,noreferrer');
    openAddress('mailto:?body=x');
    expect(assign).toHaveBeenCalledWith('mailto:?body=x');
  });
});
