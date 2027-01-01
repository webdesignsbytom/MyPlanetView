import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import AppErrorScreen from '@/components/utils/AppErrorScreen';
import AppPageHead from '@/components/utils/AppPageHead';
import BackToTopButton from '@/components/utils/BackToTopButton';
import CountrySelect from '@/components/utils/CountrySelect';
import { HelmetItem } from '@/components/utils/HelmetItem';
import LoadingScreen from '@/components/utils/LoadingScreen';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import OfflineNotice from '@/components/utils/OfflineNotice';
import { CompanyName, FULL_BUSINESS_URL } from '@/utils/constants/constants';
import { HOME_PAGE_URL, ACCOUNT_PAGE_URL } from '@/utils/constants/routes';
import { helmetData } from '@/utils/data/helmetData';
import { DEFAULT_SHARE_PICTURE, DEFAULT_SHARE_PICTURE_ALT } from '@/utils/seo/sharePictures';

vi.mock('@/components/nav/Navbar', () => ({ default: () => <nav data-test-nav>Nav</nav> }));
vi.mock('@/components/site/SiteHeader', () => ({ default: () => <header data-test-bar>Bar</header> }));
// react-head's tags need its provider and portal: stand-ins drawn where they are, to read back
vi.mock('react-head', () => ({
  Title: ({ children }) => <span data-head-title>{children}</span>,
  Meta: (props) => <meta data-head {...props} />,
  Link: (props) => <link data-head {...props} />,
}));
const HeadProvider = ({ children }) => children;

const offline = (value) => vi.spyOn(Navigator.prototype, 'onLine', 'get').mockReturnValue(!value);

afterEach(() => {
  vi.useRealTimers();
});

const headTitle = () => document.querySelector('[data-head-title]')?.textContent;

describe('AppErrorScreen', () => {
  it('says something went wrong under "Turbulence", focuses its heading and offers a reload and the home page', () => {
    offline(false);
    render(<AppErrorScreen />);
    const main = document.querySelector('main');
    expect(main.id).toBe('main-content');
    expect(document.querySelectorAll('main').length).toBe(1);
    const heading = document.getElementById('app-error-heading');
    expect(heading.tagName).toBe('H1');
    expect(heading.textContent).toBe('Turbulence');
    expect(main.getAttribute('aria-labelledby')).toBe('app-error-heading');
    // The words say what happened, for screen readers too
    expect(main.getAttribute('aria-describedby')).toBe('app-error-message');
    expect(document.getElementById('app-error-message').textContent).toBe('Something went wrong, and this page couldn’t be drawn.');
    expect(document.activeElement).toBe(heading);
    expect(screen.getByText(/Cabin announcement/)).toBeTruthy();
    expect(screen.getByText(/map and photos are safe/)).toBeTruthy();
    // The lit seat belt sign over a bumpy flight path, hidden from screen readers
    const sign = document.querySelector('[data-cabin-sign]');
    expect(sign.dataset.cabinSign).toBe('turbulence');
    expect(sign.getAttribute('aria-hidden')).toBe('true');
    expect(sign.textContent).toBe('Fastenseat belt');
    expect(sign.querySelector('[data-flight-path]').dataset.flightPath).toBe('bumpy');
    // Lit on its navy in dark mode too, where the card is cream (its words were the sign's navy)
    expect(sign.hasAttribute('data-keep-navy')).toBe(true);
    // The pictogram beside the words at every width
    expect(sign.querySelector('[data-sign-row]').className.split(/\s+/)).toContain('grid-cols-[auto_auto]');
    expect(document.querySelector('[data-app-error]').dataset.appError).toBe('turbulence');
    expect(screen.getByText('Reload the page').tagName).toBe('BUTTON');
    // a plain link: it sits outside the router
    expect(screen.getByText('Back to the home page').getAttribute('href')).toBe(HOME_PAGE_URL);
    // An atlas page with no bar: the bar needs the router and the sign-in, which it sits outside
    expect(main.closest('[data-site-page]').className).toContain('atlas-page');
    expect(document.querySelector('[data-test-bar]')).toBeNull();
    // Its card in the middle of the screen on phones too (20 Dec 2026, the user's report)
    expect(main.className.split(/\s+/)).toContain('place-items-center');
  });

  it('says so when offline, and reloads by itself once back online', () => {
    offline(true);
    const add = vi.spyOn(window, 'addEventListener');
    const { unmount } = render(<AppErrorScreen />);
    expect(document.getElementById('app-error-heading').textContent).toBe('Airplane mode');
    expect(document.getElementById('app-error-message').textContent).toBe('You’re offline, and this page needs a connection.');
    expect(screen.getByText(/open by itself as soon as you’re back online/)).toBeTruthy();
    // The lit "No signal" sign over a calm flight path
    const sign = document.querySelector('[data-cabin-sign]');
    expect(sign.dataset.cabinSign).toBe('offline');
    expect(sign.textContent).toBe('Nosignal');
    expect(sign.querySelector('[data-flight-path]').dataset.flightPath).toBe('calm');
    expect(screen.getByText('Reload the page').tagName).toBe('BUTTON');
    const call = add.mock.calls.find(([type]) => type === 'online');
    expect(call[2]).toEqual({ once: true });
    const remove = vi.spyOn(window, 'removeEventListener');
    unmount();
    expect(remove).toHaveBeenCalledWith('online', call[1]);
  });
});

describe('OfflineNotice', () => {
  it('shows nothing while online', () => {
    offline(false);
    const { container } = render(<OfflineNotice />);
    expect(container.innerHTML).toBe('');
  });

  it('says "You’re offline" as a status, and goes when the connection is back', () => {
    const spy = offline(true);
    render(<OfflineNotice />);
    expect(screen.getByRole('status').textContent).toContain('You’re offline.');
    spy.mockReturnValue(true);
    act(() => {
      window.dispatchEvent(new Event('online'));
    });
    expect(screen.queryByRole('status')).toBeNull();
  });
});

describe('BackToTopButton', () => {
  it('shows only once the page has scrolled, then scrolls up and focuses the main', () => {
    vi.useFakeTimers();
    const scrollTo = vi.fn();
    vi.stubGlobal('scrollTo', scrollTo);
    render(
      <>
        <main tabIndex={-1}>Page</main>
        <BackToTopButton />
      </>,
    );
    const button = screen.getByLabelText('Back to top of page');
    expect(button.className).toContain('opacity-0');
    act(() => {
      window.scrollY = 400;
      window.dispatchEvent(new Event('scroll'));
    });
    expect(button.className).toContain('opacity-100');
    fireEvent.click(button);
    expect(scrollTo).toHaveBeenCalledWith({ top: 0, behavior: 'smooth' });
    act(() => {
      vi.advanceTimersByTime(600);
    });
    expect(document.activeElement.tagName).toBe('MAIN');
    act(() => {
      window.scrollY = 0;
      window.dispatchEvent(new Event('scroll'));
    });
    expect(button.className).toContain('opacity-0');
  });
});

describe('CountrySelect', () => {
  it('offers the most chosen countries, then all of them', () => {
    vi.spyOn(console, 'error').mockImplementation(() => {});
    const onChange = vi.fn();
    render(<CountrySelect value='United Kingdom' onChange={onChange} required ariaInvalid ariaDescribedBy='e' />);
    const select = screen.getByLabelText('Select your country');
    expect(select.id).toBe('country');
    expect(select.name).toBe('country');
    expect([...select.querySelectorAll('optgroup')].map((g) => g.label)).toEqual(['Most chosen', 'All countries']);
    expect(select.querySelector('optgroup').textContent).toBe('United KingdomUnited States');
    expect(select.getAttribute('title')).toBe('United Kingdom');
    expect(select.required).toBe(true);
    expect(select.getAttribute('aria-invalid')).toBe('true');
    expect(select.getAttribute('aria-describedby')).toBe('e');
  });
});

describe('HelmetItem', () => {
  const meta = (key) =>
    document.querySelector(`meta[name="${key}"]`)?.getAttribute('content') ??
    document.querySelector(`meta[property="${key}"]`)?.getAttribute('content');

  it('writes the title, robots, description, canonical and social tags', () => {
    render(
      <HeadProvider>
        <HelmetItem PageName='About' desc='About us.' canonicalPath='/about/' />
      </HeadProvider>,
    );
    expect(headTitle()).toBe(`About | ${CompanyName}`);
    // Large picture previews allowed (the SEO review of 26 Dec 2026, section 2.1)
    expect(meta('robots')).toBe('index,follow,max-image-preview:large');
    expect(meta('description')).toBe('About us.');
    expect(document.querySelector('link[rel="canonical"]').getAttribute('href')).toBe(`${FULL_BUSINESS_URL}/about`);
    expect(meta('og:title')).toBe(`About | ${CompanyName}`);
    expect(meta('og:url')).toBe(`${FULL_BUSINESS_URL}/about`);
    expect(meta('og:site_name')).toBe(CompanyName);
    expect(meta('twitter:card')).toBe('summary_large_image');
  });

  it('a page with no description gets the home page’s, never the starter template’s', () => {
    render(
      <HeadProvider>
        <HelmetItem PageName='New page' canonicalPath='/new/' />
      </HeadProvider>,
    );
    expect(meta('description')).toBe(helmetData[HOME_PAGE_URL].desc);
    expect(meta('og:description')).toBe(helmetData[HOME_PAGE_URL].desc);
    expect(meta('description')).not.toMatch(/web development/i);
  });

  it('lets a full title, noindex, an image and its own social tags win, and adds structured data', () => {
    const { container } = render(
      <HeadProvider>
        <HelmetItem
          title='My Planet View: your travel map'
          indexing='noindex,nofollow'
          ogImage='https://img.example/og.jpg'
          additionalMeta={[{ property: 'og:type', content: 'article' }]}
          structuredData={[{ '@type': 'Organization' }, null]}
        />
      </HeadProvider>,
    );
    expect(headTitle()).toBe('My Planet View: your travel map');
    expect(meta('robots')).toBe('noindex,nofollow');
    expect(meta('og:image')).toBe('https://img.example/og.jpg');
    // A picture from elsewhere: no size claimed, and no words unless given
    expect(meta('og:image:width')).toBeUndefined();
    expect(meta('og:image:alt')).toBeUndefined();
    expect(document.querySelectorAll('meta[property="og:type"]').length).toBe(1);
    expect(meta('og:type')).toBe('article');
    const scripts = container.querySelectorAll('script[type="application/ld+json"]');
    expect(scripts.length).toBe(1);
    expect(JSON.parse(scripts[0].textContent)['@type']).toBe('Organization');
  });

  // The SEO review of 26 Dec 2026, section 2.2: the share picture's size and words come straight
  // after it, so a page's first share draws it
  const imageTags = () =>
    [...document.querySelectorAll('meta[data-head]')]
      .map((tag) => [tag.getAttribute('property') || tag.getAttribute('name'), tag.getAttribute('content')])
      .filter(([key]) => /image/.test(key));

  it('sends the default share picture with its size and what it shows', () => {
    render(<HelmetItem PageName='About' canonicalPath='/about' />);
    expect(imageTags()).toEqual([
      ['og:image', DEFAULT_SHARE_PICTURE],
      ['og:image:width', '1200'],
      ['og:image:height', '630'],
      ['og:image:alt', DEFAULT_SHARE_PICTURE_ALT],
      ['twitter:image', DEFAULT_SHARE_PICTURE],
      ['twitter:image:alt', DEFAULT_SHARE_PICTURE_ALT],
    ]);
    expect(DEFAULT_SHARE_PICTURE).toBe(`${FULL_BUSINESS_URL}/brand/og-default.jpg`);
    expect(DEFAULT_SHARE_PICTURE_ALT).toBe(`The ${CompanyName} logo: a round gold passport office stamp with a globe, on navy`);
  });

  it('gives a page’s own picture its own words, and keeps a picture set in its tags in its place', () => {
    const japan = `${FULL_BUSINESS_URL}/brand/countries/japan.jpg`;
    const { unmount } = render(<HelmetItem PageName='Japan' ogImage={japan} ogImageAlt='Travel poster of Japan' />);
    expect(imageTags()).toEqual([
      ['og:image', japan],
      ['og:image:width', '1200'],
      ['og:image:height', '630'],
      ['og:image:alt', 'Travel poster of Japan'],
      ['twitter:image', japan],
      ['twitter:image:alt', 'Travel poster of Japan'],
    ]);
    unmount();
    // The 404 page's picture, set in its tags: first, as it isn't 1200 × 630, with no size or words
    const notFound = `${FULL_BUSINESS_URL}/pages/404-preview.webp`;
    render(
      <HelmetItem
        PageName='Not found'
        indexing='noindex,follow'
        additionalMeta={[
          { property: 'og:image', content: notFound },
          { name: 'twitter:image', content: notFound },
        ]}
      />,
    );
    expect(imageTags()).toEqual([
      ['og:image', notFound],
      ['twitter:image', notFound],
    ]);
    expect(meta('robots')).toBe('noindex,follow');
  });
});

describe('AppPageHead', () => {
  it('uses the route’s entry, a title of its own, and the address as canonical', () => {
    render(
      <HeadProvider>
        <MemoryRouter initialEntries={['/maps/abc']}>
          <AppPageHead route={ACCOUNT_PAGE_URL} title='Our travels' />
        </MemoryRouter>
      </HeadProvider>,
    );
    expect(headTitle()).toContain('Our travels');
    expect(document.querySelector('meta[name="robots"]').getAttribute('content')).toBe(helmetData[ACCOUNT_PAGE_URL].indexing);
    expect(document.querySelector('link[rel="canonical"]').getAttribute('href')).toBe(`${FULL_BUSINESS_URL}/maps/abc`);
  });

  it('falls back to the page’s own name', () => {
    render(
      <HeadProvider>
        <MemoryRouter initialEntries={[ACCOUNT_PAGE_URL]}>
          <AppPageHead route={ACCOUNT_PAGE_URL} />
        </MemoryRouter>
      </HeadProvider>,
    );
    expect(headTitle()).toContain(helmetData[ACCOUNT_PAGE_URL].pageName);
  });
});

describe('LoadingScreen and LoadingSpinner', () => {
  // 21 Dec 2026, the user's wish: "all pages should just load and then have empty panels while we
  // wait for content": no "The content is loading, please wait..." and no spinner
  it('is only the page’s frame, the site’s bar over the empty page, telling screen readers it’s loading', () => {
    render(<LoadingScreen />);
    const screenEl = document.getElementById('loading-screen');
    expect(screenEl.getAttribute('aria-busy')).toBe('true');
    expect(document.querySelector('[data-test-bar]')).toBeTruthy();
    expect(screenEl.parentElement.className).toContain('atlas-page');
    expect(screenEl.parentElement.hasAttribute('data-page-frame')).toBe(true);
    expect(document.querySelector('main')).toBeNull();
    // Nothing to see: no spinner, no words but the hidden status
    expect(screenEl.querySelector('svg')).toBeNull();
    const status = screenEl.querySelector('[role="status"]');
    expect(status.textContent).toBe('Loading the page…');
    expect(status.className).toBe('sr-only');
    expect(document.body.textContent).not.toContain('please wait');
  });

  it('spins at the size asked for, with words for screen readers', () => {
    const { container, unmount } = render(<LoadingSpinner xs />);
    expect(container.querySelector('svg').getAttribute('class')).toContain('w-6 h-6');
    expect(screen.getByText('Loading...').className).toBe('sr-only');
    unmount();
    const large = render(<LoadingSpinner lg />);
    expect(large.container.querySelector('svg').getAttribute('class')).toContain('w-20 h-20');
    large.unmount();
    const plain = render(<LoadingSpinner />);
    expect(plain.container.querySelector('svg').getAttribute('class')).toContain('w-8 h-8');
    expect(plain.container.querySelector('svg').getAttribute('class')).toContain('animate-spin');
  });

  // Audit 2 (22 Dec 2026), B4: the size used to be set once, on the first draw
  it('follows a size prop that changes after it first draws', () => {
    const { container, rerender } = render(<LoadingSpinner xs />);
    expect(container.querySelector('svg').getAttribute('class')).toContain('w-6 h-6');
    rerender(<LoadingSpinner md />);
    expect(container.querySelector('svg').getAttribute('class')).toContain('w-12 h-12');
    expect(container.querySelector('svg').getAttribute('class')).not.toContain('w-6');
  });
});
