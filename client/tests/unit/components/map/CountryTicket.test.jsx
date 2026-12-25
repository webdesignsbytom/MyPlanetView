import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import CountryTicket from '@/components/map/CountryTicket';
import { SiteLookContext } from '@/components/site/siteLook';

const ticket = (props = {}) =>
  render(
    <CountryTicket
      title='Philippines'
      kicker='Asia'
      subtitle='0 of 118 provinces visited'
      action={<button type='button'>Open country</button>}
      onClose={() => {}}
      {...props}
    >
      <p>Been there?</p>
    </CountryTicket>,
  );

// The header's grid areas, from the arbitrary classes that set them, by screen size:
// '' (phones and tablets), 'lg' and 'sideways'
function areas(header) {
  const found = {};
  for (const name of header.className.split(' ')) {
    const match = name.match(/^(?:(lg|sideways):)?\[grid-template-areas:(.+)\]$/);
    if (match) found[match[1] || ''] = match[2].replaceAll('_', ' ');
  }
  return found;
}

describe('CountryTicket', () => {
  it('is a dialog named by its heading, with the kicker, subtitle and content', () => {
    ticket();
    const dialog = screen.getByRole('dialog');
    const heading = screen.getByText('Philippines');
    expect(heading.tagName).toBe('H2');
    expect(dialog.getAttribute('aria-labelledby')).toBe(heading.id);
    expect(screen.getByText('Asia')).toBeTruthy();
    expect(screen.getByText('0 of 118 provinces visited')).toBeTruthy();
    expect(screen.getByText('Been there?')).toBeTruthy();
  });

  // 13 Dec 2026: a country's own name (the viewer's setting), tagged with its language, the
  // close stamp still saying the English
  it('tags a title in another language with it, and closes by the English name', () => {
    ticket({ title: '日本', titleLang: 'ja', closeName: 'Japan' });
    const heading = screen.getByRole('heading', { level: 2 });
    expect(heading.textContent).toBe('日本');
    expect(heading.getAttribute('lang')).toBe('ja');
    expect(screen.getByRole('button', { name: 'Close Japan' })).toBeTruthy();
  });

  it('leaves an English title in the page’s language, closing by it', () => {
    ticket();
    expect(screen.getByRole('heading', { level: 2 }).hasAttribute('lang')).toBe(false);
    expect(screen.getByRole('button', { name: 'Close Philippines' })).toBeTruthy();
  });

  it('keeps the action and the close stamp together, the stamp last and small until lg', () => {
    const { container } = ticket();
    const actions = container.querySelector('[data-ticket-actions]');
    const buttons = actions.querySelectorAll('button');
    expect([...buttons].map((button) => button.textContent || button.getAttribute('aria-label'))).toEqual(['Open country', 'Close Philippines']);
    expect(buttons[1].className.split(' ')).toEqual(expect.arrayContaining(['h-7', 'lg:h-10']));
  });

  it('puts the buttons on the kicker’s row above the name on phones and tablets, beside it from lg and sideways', () => {
    const { container } = ticket();
    const header = container.querySelector('header');
    expect(areas(header)).toEqual({
      '': "'kicker actions' 'title title' 'subtitle subtitle'",
      lg: "'kicker actions' 'title actions' 'subtitle actions'",
      sideways: "'title actions' 'subtitle actions'",
    });
    const area = (element) => element.className.match(/\[grid-area:(\w+)\]/)?.[1];
    expect(area(screen.getByText('Asia'))).toBe('kicker');
    expect(area(screen.getByText('Philippines'))).toBe('title');
    expect(area(screen.getByText('0 of 118 provinces visited'))).toBe('subtitle');
    expect(area(container.querySelector('[data-ticket-actions]'))).toBe('actions');
  });

  it('sets the name a size smaller on phones and tablets than from lg', () => {
    ticket();
    const classes = screen.getByText('Philippines').className.split(' ');
    expect(classes).toEqual(expect.arrayContaining(['text-2xl', 'md:text-3xl', 'lg:text-4xl', 'sideways:text-xl']));
  });

  // 16 Dec 2026, the user's wish: the kicker, name and subtitle a little closer together
  it('keeps the kicker, name and subtitle rows close together', () => {
    ticket();
    expect(screen.getByText('Philippines').className.split(' ')).toContain('pt-0.5');
    expect(screen.getByText('0 of 118 provinces visited').className.split(' ')).toContain('pt-1');
  });

  it('closes from its stamp', () => {
    const onClose = vi.fn();
    ticket({ onClose });
    fireEvent.click(screen.getByLabelText('Close Philippines'));
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  // 19 Dec 2026, the user's design: on a phone held upright, no stub; the poster at the header's
  // left, the rows beside it, and a status line under the subtitle
  it('puts a poster at the header’s left with the rows beside it, and the status line under them', () => {
    const { container } = ticket({ poster: <img data-poster='' alt='' />, status: <p data-status=''>Visited</p> });
    const header = container.querySelector('header');
    expect(header.hasAttribute('data-ticket-header-poster')).toBe(true);
    expect(header.className).toContain('grid-cols-[5.5rem_minmax(0,1fr)]');
    const [posterCell, rows] = header.children;
    expect(posterCell.querySelector('[data-poster]')).not.toBeNull();
    expect(areas(rows)).toEqual({ '': "'kicker actions' 'title title' 'subtitle subtitle' 'status status'" });
    expect(rows.contains(screen.getByText('Philippines'))).toBe(true);
    const status = container.querySelector('[data-ticket-status-row]');
    expect(status.className).toContain('[grid-area:status]');
    expect(status.querySelector('[data-status]')).not.toBeNull();
    // No stub, so no perforation's punches
    expect(container.querySelector('aside')).toBeNull();
    expect(container.querySelector('section').className).toContain('grid-cols-1');
  });

  it('shows the status line only beside a poster', () => {
    const { container } = ticket({ status: <p data-status=''>Visited</p> });
    expect(container.querySelector('[data-status]')).toBeNull();
    expect(container.querySelector('[data-ticket-header-poster]')).toBeNull();
  });

  it('leaves out the kicker and subtitle when it has none', () => {
    const { container } = ticket({ kicker: null, subtitle: null });
    const header = container.querySelector('header');
    expect(header.querySelector('[class*="grid-area:kicker"]')).toBeNull();
    expect(header.querySelector('[class*="grid-area:subtitle"]')).toBeNull();
  });

  // 25 Dec 2026: a country's ticket (with its stub) 5% wider where the screen has room,
  // never wider than the screen less the toolbar's room; the list's (no stub) unchanged
  it('makes a country’s ticket 58.8rem wide where it fits, the list’s 46rem', () => {
    const { container, unmount } = ticket({ stub: <p>Stub</p> });
    expect(container.querySelector('section').className).toContain('nophone:w-[min(58.8rem,calc(100vw_-_12rem))]');
    unmount();
    const list = ticket();
    expect(list.container.querySelector('section').className).toContain('nophone:w-[min(46rem,calc(100vw_-_12rem))]');
  });
});

// The map page's tickets in the site's atlas look (4 Dec 2026, the user's wish): the boarding pass
describe('CountryTicket in the atlas look', () => {
  const atlasTicket = (props = {}) =>
    render(
      <SiteLookContext.Provider value='atlas'>
        <CountryTicket title='Philippines' kicker='Asia' stub={<aside>Stub</aside>} onClose={() => {}} {...props}>
          <p>Been there?</p>
        </CountryTicket>
      </SiteLookContext.Provider>,
    );

  it('is the atlas card, the name in gold capitals over a gold rule, the punches the page’s leather', () => {
    const { container } = atlasTicket();
    const section = container.querySelector('section');
    expect(section.hasAttribute('data-atlas-card')).toBe(true);
    expect(section.className).toContain('atlas-card');
    expect(section.className).not.toContain('ticket-edge');
    // On the lighter paper at every size, as the phone's header with its poster (19 Dec 2026, the
    // user's wish)
    const header = container.querySelector('header');
    expect(header.className).toContain('paper-aged');
    const name = screen.getByText('Philippines');
    expect(name.className).toContain('text-atlas-title');
    expect(name.className).not.toContain('font-travel');
    // Still a size smaller on phones and tablets
    expect(name.className.split(' ')).toEqual(expect.arrayContaining(['text-2xl', 'md:text-3xl', 'lg:text-4xl']));
    expect(screen.getByText('Asia').className).toContain('text-atlas-gold');
    expect(container.querySelector('.atlas-rule')).toBeTruthy();
    const punches = container.querySelectorAll('.atlas-leather');
    expect(punches).toHaveLength(2);
  });

  it('keeps the poster look’s ticket elsewhere', () => {
    const { container } = ticket({ stub: <aside>Stub</aside> });
    const section = container.querySelector('section');
    expect(section.className).toContain('ticket-edge');
    expect(container.querySelector('.atlas-rule')).toBeNull();
    expect(container.querySelectorAll('.bg-poster-red')).toHaveLength(2);
  });

  // 19 Dec 2026, the user's wish: "All the menu panels that open need this" (it was on the navy)
  it('puts the country list’s header (no stub) on the lighter paper too', () => {
    const { container } = atlasTicket({ stub: null });
    expect(container.querySelector('header').className).toContain('paper-aged');
  });
});
