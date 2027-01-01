import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { renderToString } from 'react-dom/server';
import { MemoryRouter } from 'react-router-dom';
import FooterNavSection from '@/components/footer/FooterNavSection';
import FooterContactSection from '@/components/footer/FooterContactSection';
import FooterCopyrightSection from '@/components/footer/FooterCopyrightSection';
import FooterLogoSection from '@/components/footer/FooterLogoSection';
import FooterSlimLine from '@/components/footer/FooterSlimLine';
import { CONTACT_PAGE_URL, PRIVACY_POLICIES_PAGE_URL, TERMS_AND_CONDITIONS_PAGE_URL } from '@/utils/constants/routes';
import { openCookieSettings } from '@/utils/analytics/consent';
import { CompanyEmailAddress, CompanyName, CompanyTagLine, DEVELOPER_URL } from '@/utils/constants/constants';
import { SiteLookContext } from '@/components/site/siteLook';
import { ATLAS_HEADING } from '@/components/footer/footerLook';

vi.mock('@/utils/analytics/consent', () => ({ openCookieSettings: vi.fn() }));

// The footer with the country guides checked or not: its link groups are built when the data
// module loads, so each case loads it afresh
const loadFooter = async (checked) => {
  vi.resetModules();
  vi.doMock('@/utils/countries/countryPages', () => ({ HAS_CHECKED_COUNTRY_PAGES: checked }));
  const { default: FooterComponent } = await import('@/components/footer/FooterComponent');
  const { AuthContext } = await import('@/auth/AuthContext');
  const { MemoryRouter: Router } = await import('react-router-dom');
  return (user = null) =>
    render(
      <AuthContext.Provider value={{ user }}>
        <Router>
          <FooterComponent />
        </Router>
      </AuthContext.Provider>,
    );
};

const linksOf = (id) => [...document.querySelector(`nav[aria-labelledby="${id}"]`).querySelectorAll('li')].map((li) => li.textContent);

describe('FooterComponent', () => {
  it('is the site’s contentinfo, with Sign up and Log in for a visitor', { timeout: 20000 }, async () => {
    const show = await loadFooter(false);
    show();
    const footer = document.querySelector('footer');
    expect(footer.getAttribute('role')).toBe('contentinfo');
    expect(footer.getAttribute('aria-label')).toBe(`${CompanyName} site footer`);
    expect(linksOf('footer-explore')).toEqual(['Home', 'About', 'FAQ', 'Pricing', 'Landmark game', 'Print shop', 'Contact']);
    expect(linksOf('footer-account')).toEqual(['Sign up', 'Log in']);
    expect(linksOf('footer-legal')).toEqual(['Terms', 'Privacy', 'Credits', 'Cookie settings']);
  });

  // Trips since 21 Dec 2026 (the user's wish): every trip on your map
  it('links My map, Trips, Bucket list, Challenges and Account for someone signed in', { timeout: 20000 }, async () => {
    const show = await loadFooter(false);
    show({ email: 'sam@example.com' });
    expect(linksOf('footer-account')).toEqual(['My map', 'Trips', 'Bucket list', 'Challenges', 'Account']);
    expect(document.querySelector('nav[aria-labelledby="footer-account"] a[href="/trips"]')?.textContent).toBe('Trips');
  });

  it('adds Travel once a country guide is checked', { timeout: 20000 }, async () => {
    const show = await loadFooter(true);
    show();
    expect(linksOf('footer-explore')).toEqual(['Home', 'About', 'FAQ', 'Pricing', 'Landmark game', 'Print shop', 'Travel', 'Contact']);
  });
});

describe('FooterNavSection', () => {
  it('lists its links under its heading, and makes "Cookie settings" a button that opens the cookie choice', () => {
    render(
      <MemoryRouter>
        <FooterNavSection
          id='legal'
          title='Legal'
          links={[
            { name: 'Terms', route: '/terms' },
            { name: 'Cookie settings', action: 'cookie-settings' },
          ]}
        />
      </MemoryRouter>,
    );
    const nav = document.querySelector('nav');
    expect(nav.getAttribute('aria-labelledby')).toBe('legal');
    expect(document.getElementById('legal').textContent).toBe('Legal');
    expect(screen.getByText('Terms').getAttribute('href')).toBe('/terms');
    const settings = screen.getByText('Cookie settings');
    expect(settings.tagName).toBe('BUTTON');
    expect(settings.getAttribute('type')).toBe('button');
    fireEvent.click(settings);
    expect(openCookieSettings).toHaveBeenCalledTimes(1);
  });
});

describe('FooterContactSection', () => {
  it('links the address, which may wrap after the @, and says nothing of who runs the site', () => {
    render(<FooterContactSection />);
    const link = screen.getByLabelText(`Email ${CompanyName}`);
    expect(link.getAttribute('href')).toBe(`mailto:${CompanyEmailAddress}`);
    expect(link.textContent).toBe(CompanyEmailAddress);
    expect(link.querySelector('wbr')).toBeTruthy();
    expect(document.querySelector('address').textContent).toBe(CompanyEmailAddress);
    expect(document.body.textContent).not.toMatch(/Run by|Tavistock|Devon/);
    expect(document.querySelector('section').getAttribute('aria-labelledby')).toBe('footer-contact');
  });
});

describe('FooterCopyrightSection', () => {
  it('says the build’s year in the pre-render and this year in the browser', () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2031-03-01T12:00:00Z'));
    try {
      expect(renderToString(<FooterCopyrightSection />)).toContain(`2026<!-- --> <!-- -->${CompanyName}`);
      render(<FooterCopyrightSection />);
      expect(screen.getByText(`© 2031 ${CompanyName}`)).toBeTruthy();
    } finally {
      vi.useRealTimers();
    }
  });

  it('credits the developer in a new tab, not followed', () => {
    render(<FooterCopyrightSection />);
    const link = document.querySelector(`a[href="${DEVELOPER_URL}"]`);
    expect(link.getAttribute('target')).toBe('_blank');
    expect(link.getAttribute('rel')).toBe('noopener noreferrer nofollow');
  });
});

// The sign-in pages' footer (26 Dec 2026, the user's pick): one quiet line on the page's ground
describe('FooterSlimLine', () => {
  const showLine = () =>
    render(
      <MemoryRouter>
        <FooterSlimLine />
      </MemoryRouter>,
    );

  it('is the page’s contentinfo, linking the privacy policy, the terms and the contact page in that order', () => {
    showLine();
    const footer = screen.getByRole('contentinfo');
    expect(footer.getAttribute('aria-label')).toBe(`${CompanyName} site footer`);
    expect(footer.hasAttribute('data-slim-footer')).toBe(true);
    const links = [...footer.querySelectorAll('nav a')].map((a) => [a.textContent, a.getAttribute('href')]);
    expect(links).toEqual([
      ['Privacy', PRIVACY_POLICIES_PAGE_URL],
      ['Terms', TERMS_AND_CONDITIONS_PAGE_URL],
      ['Contact', CONTACT_PAGE_URL],
    ]);
    expect(footer.querySelector('nav').getAttribute('aria-label')).toBe('Privacy, terms and contact');
  });

  it('says the build’s year in the pre-render and this year in the browser', () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2031-03-01T12:00:00Z'));
    try {
      expect(
        renderToString(
          <MemoryRouter>
            <FooterSlimLine />
          </MemoryRouter>,
        ),
      ).toContain(`2026<!-- --> <!-- -->${CompanyName}`);
      showLine();
      expect(screen.getByText(`© 2031 ${CompanyName}`)).toBeTruthy();
    } finally {
      vi.useRealTimers();
    }
  });

  // 26 Dec 2026, the user's pick: as the boarding pass's kicker, after plain underlined words were "really ugly"
  // The words in the ground's heading colour (navy on the paper, where the gold reads at 2.6:1)
  it('is the pass’s kicker on the page’s ground: spaced capitals in the heading colour between gold lines, gold dots, underlined only on hover', () => {
    showLine();
    const footer = screen.getByRole('contentinfo');
    expect(footer.className).not.toContain('bg-');
    const nav = footer.querySelector('nav');
    for (const part of ['uppercase', 'text-xs', 'text-ground-title', 'sm:tracking-xl', 'sm:grid-cols-[1.5rem_auto_1.5rem]']) expect(nav.className.split(' ')).toContain(part);
    const lines = [...nav.children].filter((child) => child.tagName === 'SPAN');
    expect(lines.length).toBe(2);
    for (const line of lines) {
      expect(line.getAttribute('aria-hidden')).toBe('true');
      expect(line.className.split(' ')).toEqual(expect.arrayContaining(['h-px', 'bg-ground-gold']));
    }
    for (const link of footer.querySelectorAll('a')) {
      const classes = link.className.split(' ');
      expect(classes).toContain('hover:underline');
      expect(classes).not.toContain('underline');
    }
    const dots = [...footer.querySelectorAll('span')].filter((span) => span.textContent === '·');
    expect(dots.length).toBe(2);
    for (const dot of dots) {
      expect(dot.getAttribute('aria-hidden')).toBe('true');
      expect(dot.className).toBe('text-ground-gold');
    }
    // the © under the links, smaller and fainter
    const copyright = footer.querySelector('p');
    expect(nav.compareDocumentPosition(copyright) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(copyright.className.split(' ')).toEqual(expect.arrayContaining(['text-2xs', 'uppercase', 'text-ground-muted']));
    expect(footer.querySelector('.atlas-rule')).toBeNull();
  });
});

// The atlas look's footer (3 Dec 2026): a band at the foot of an atlas page
const inAtlas = (ui) => render(<SiteLookContext.Provider value='atlas'>{ui}</SiteLookContext.Provider>);

describe('the footer in the atlas look', () => {
  it('is a band across the page, its columns and small print as wide as the page’s cards', { timeout: 20000 }, async () => {
    vi.resetModules();
    const { default: FooterComponent } = await import('@/components/footer/FooterComponent');
    const { AuthContext } = await import('@/auth/AuthContext');
    const { SiteLookContext: Look } = await import('@/components/site/siteLook');
    const { MemoryRouter: Router } = await import('react-router-dom');
    render(
      <AuthContext.Provider value={{ user: null }}>
        <Router>
          <Look.Provider value='atlas'>
            <FooterComponent />
          </Look.Provider>
        </Router>
      </AuthContext.Provider>,
    );
    const footer = document.querySelector('footer');
    expect(footer.getAttribute('role')).toBe('contentinfo');
    expect(footer.hasAttribute('data-atlas-footer')).toBe(true);
    expect(footer.className).not.toContain('ticket-edge');
    // The company's stamp, in gold (19 Dec 2026, the user's wish: "Put the company stamp in the top
    // center of the footer. The stamp from the contact page"), in the name's column: after the
    // words, under them from xl (20 Dec 2026, the user's wish: "the logo on large screens is
    // supposed to go on the left hand column under the text"), moved to the top in the middle below
    const brand = footer.querySelector('section[aria-labelledby="footer-brand"]');
    const stamp = brand.lastElementChild;
    expect(stamp.hasAttribute('data-footer-stamp')).toBe(true);
    expect(footer.querySelectorAll('[data-footer-stamp]')).toHaveLength(1);
    const place = stamp.className.split(' ');
    for (const part of ['max-xl:order-first', 'justify-self-center', 'xl:justify-self-start']) expect(place).toContain(part);
    const office = stamp.querySelector('[data-passport-office-stamp]');
    expect(office.getAttribute('aria-hidden')).toBe('true');
    expect(office.getAttribute('class')).toContain('text-atlas-gold');
    // A thin dashed line all round just inside its edge (the user's wish: "a dashed thin border all
    // around the outside of the footer ... with px-1 from the sides")
    expect(footer.hasAttribute('data-footer-dashed')).toBe(true);
    for (const part of ['outline-dashed', 'outline-1', '-outline-offset-4']) expect(footer.className.split(' ')).toContain(part);
    expect(footer.firstElementChild.className).toContain('max-w-6xl');
    expect(footer.firstElementChild.contains(stamp)).toBe(true);
    expect(footer.lastElementChild.className).toContain('max-w-6xl');
    expect(footer.lastElementChild.querySelector('section').className).toContain('border-t');
    // On a phone each column of links as wide as its links, the room left over shared evenly
    // (20 Dec 2026, the user's wish: the left links "in a bit so the footer looks more even");
    // from sm two equal halves
    const columns = footer.querySelector('[data-footer-columns]').className.split(/\s+/);
    for (const part of ['grid-cols-[minmax(0,auto)_minmax(0,auto)]', 'justify-evenly', 'sm:grid-cols-2']) expect(columns).toContain(part);
  });

  it('names the site in words in place of the logo', () => {
    inAtlas(<FooterLogoSection />);
    const heading = document.getElementById('footer-brand');
    expect(heading.textContent).toBe(CompanyName);
    expect(heading.className).not.toContain('sr-only');
    expect(document.querySelector('img')).toBeNull();
    expect(screen.getByText(CompanyTagLine)).toBeTruthy();
  });

  it('heads its columns in small gold capitals', () => {
    inAtlas(
      <MemoryRouter>
        <FooterNavSection id='explore' title='Explore' links={[{ name: 'About', route: '/about' }]} />
        <FooterContactSection />
      </MemoryRouter>,
    );
    for (const id of ['explore', 'footer-contact']) {
      expect(document.getElementById(id).className).toContain(ATLAS_HEADING);
      expect(document.getElementById(id).className).not.toContain('font-travel');
    }
  });
});

describe('FooterLogoSection', () => {
  it('names the site for screen readers beside the decorative logo, with its tagline', () => {
    render(<FooterLogoSection />);
    const heading = document.getElementById('footer-brand');
    expect(heading.textContent).toBe(CompanyName);
    expect(heading.className).toContain('sr-only');
    // The logo is the stamp (26 Dec 2026), drawn and hidden from screen readers; no picture
    expect(document.querySelector('[data-brand-logo] [data-passport-office-stamp]').getAttribute('aria-hidden')).toBe('true');
    expect(document.querySelector('img')).toBeNull();
    expect(screen.getByText(CompanyTagLine)).toBeTruthy();
  });
});
