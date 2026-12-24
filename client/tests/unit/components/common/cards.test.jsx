import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import PaperCard from '@/components/common/PaperCard';
import PageTitleCard from '@/components/common/PageTitleCard';
import PaperStripHeader from '@/components/common/PaperStripHeader';
import { CompanyName } from '@/utils/constants/constants';
import { SiteLookContext } from '@/components/site/siteLook';

// Inside an atlas page (SitePage provides the look)
const inAtlas = (ui) => render(<SiteLookContext.Provider value='atlas'>{ui}</SiteLookContext.Provider>);

describe('PaperCard', () => {
  it('is a section named by its title strip, with an h2 by default', () => {
    const { container } = render(
      <PaperCard title='Your plan' titleId='plan-title' kicker='Account'>
        <p>Body</p>
      </PaperCard>,
    );
    const card = container.firstChild;
    expect(card.tagName).toBe('SECTION');
    expect(card.getAttribute('aria-labelledby')).toBe('plan-title');
    const heading = document.getElementById('plan-title');
    expect(heading.tagName).toBe('H2');
    expect(heading.textContent).toBe('Your plan');
    expect(screen.getByText('Account')).toBeTruthy();
    expect(screen.getByText('Body').parentElement.className).toContain('gap-4');
  });

  it('puts its action at the end of the title strip', () => {
    render(
      <PaperCard title='Contact forms' titleId='t' action={<button type='button'>Delete all</button>}>
        <p>List</p>
      </PaperCard>,
    );
    const header = screen.getByText('Contact forms').closest('header');
    expect(header.contains(screen.getByText('Delete all'))).toBe(true);
    expect(header.className).toContain('grid-cols-[minmax(0,1fr)_auto]');
  });

  it('takes h1 when it is all the page shows, and other levels', () => {
    render(
      <>
        <PaperCard title='Not found' titleId='a' headingLevel={1} />
        <PaperCard title='Small' titleId='b' headingLevel={3} />
      </>,
    );
    expect(document.getElementById('a').tagName).toBe('H1');
    expect(document.getElementById('b').tagName).toBe('H3');
  });

  it('has no strip or name without a title, and takes its own element, header and gap', () => {
    const { container } = render(
      <PaperCard as='article' header={<div data-own-header>Mine</div>} bodyClassName='gap-8' data-extra='yes'>
        <p>Body</p>
      </PaperCard>,
    );
    const card = container.firstChild;
    expect(card.tagName).toBe('ARTICLE');
    expect(card.getAttribute('aria-labelledby')).toBeNull();
    expect(card.getAttribute('data-extra')).toBe('yes');
    expect(card.querySelector('[data-own-header]')).toBeTruthy();
    expect(card.querySelector('header')).toBeNull();
    expect(screen.getByText('Body').parentElement.className).toContain('gap-8');
  });
});

describe('PageTitleCard', () => {
  // 24 Dec 2026, the user's wish: at 320 "Dashboard" and "Polarsteps" ran past the screen, so a size
  // smaller there, back to normal from 360px
  it('steps its title down a size on the narrowest phones', () => {
    inAtlas(<PageTitleCard page='Head office' title='Admin Dashboard' />);
    const title = document.querySelector('h1').className.split(' ');
    expect(title).toEqual(expect.arrayContaining(['text-3xl', 'min-[360px]:text-4xl', 'sm:text-5xl']));
    expect(title).not.toContain('text-4xl');
  });

  it('shows the kicker, the page’s one h1 and its subtitle', () => {
    const ref = React.createRef();
    render(
      <PageTitleCard
        page='Account'
        title='Your account'
        headingId='h'
        headingRef={ref}
        headingProps={{ tabIndex: -1 }}
        subtitle='Everything about you.'
        subtitleId='s'
      />,
    );
    expect(screen.getByText(`${CompanyName} · Account`)).toBeTruthy();
    const heading = document.getElementById('h');
    expect(heading.tagName).toBe('H1');
    expect(heading.getAttribute('tabindex')).toBe('-1');
    expect(ref.current).toBe(heading);
    expect(document.getElementById('s').textContent).toBe('Everything about you.');
    expect(document.querySelectorAll('h1').length).toBe(1);
  });

  it('is a whole card alone and a strip when embedded, with an optional stamp', () => {
    const { container, rerender } = render(<PageTitleCard page='Admin' title='Users' stamp={['Admit', 'one']} />);
    const header = container.querySelector('header');
    expect(header.className).toContain('ticket-edge');
    expect(container.querySelector('[aria-hidden="true"]').textContent).toBe('Admitone');
    rerender(<PageTitleCard page='Admin' title='Users' embedded />);
    expect(container.querySelector('header').className).toContain('border-dashed');
    expect(container.querySelector('[aria-hidden="true"]')).toBeNull();
  });
});

// The atlas look's versions (3 Dec 2026, the user's wish: the public pages in the atlas look)
describe('PaperCard in the atlas look', () => {
  it('is the gold-edged card, named by its title over a gold rule, with its kicker and action', () => {
    const { container } = inAtlas(
      <PaperCard title='Plan your trip' titleId='plan' kicker='Travel desk' action={<button type='button'>Open</button>}>
        <p>Body</p>
      </PaperCard>,
    );
    const card = container.firstChild;
    expect(card.hasAttribute('data-atlas-card')).toBe(true);
    expect(card.className).toContain('atlas-card');
    expect(card.className).not.toContain('ticket-edge');
    expect(card.getAttribute('aria-labelledby')).toBe('plan');
    expect(document.getElementById('plan').tagName).toBe('H2');
    expect(screen.getByText('Travel desk')).toBeTruthy();
    expect(screen.getByRole('button', { name: 'Open' })).toBeTruthy();
    expect(card.querySelector('.atlas-rule').getAttribute('aria-hidden')).toBe('true');
    expect(card.querySelector('.paper-aged')).toBeNull();
    expect(screen.getByText('Body').parentElement.className).toContain('gap-4');
  });

  it('keeps its own element, header and heading level, and has no strip without a title', () => {
    const { container } = inAtlas(
      <PaperCard as='article' title='Lost' titleId='lost' headingLevel={1}>
        <p>Body</p>
      </PaperCard>,
    );
    expect(container.firstChild.tagName).toBe('ARTICLE');
    expect(document.getElementById('lost').tagName).toBe('H1');
    const { container: bare } = inAtlas(
      <PaperCard header={<header data-own />}>
        <p>Body</p>
      </PaperCard>,
    );
    expect(bare.firstChild.getAttribute('aria-labelledby')).toBeNull();
    expect(bare.querySelector('[data-own]')).toBeTruthy();
  });

  // 20 Dec 2026, the user's wish: the trip page's section titles "should have this lighter colour
  // like the share modal"
  it('with `strip`, puts the title’s row on the lighter paper with the gold rule under it, as a dialog’s', () => {
    const { container } = inAtlas(
      <PaperCard strip title='Photos' titleId='photos' kicker='Your trip' action={<button type='button'>Play</button>}>
        <p>Body</p>
      </PaperCard>,
    );
    const card = container.firstChild;
    expect(card.getAttribute('aria-labelledby')).toBe('photos');
    const strip = card.querySelector('[data-card-strip]');
    expect(strip.tagName).toBe('HEADER');
    const paper = strip.querySelector('.paper-aged');
    expect(paper.contains(document.getElementById('photos'))).toBe(true);
    expect(paper.contains(screen.getByRole('button', { name: 'Play' }))).toBe(true);
    expect(paper.contains(screen.getByText('Your trip'))).toBe(true);
    // More room above the title than under it, as the plain header has, so its capitals sit in
    // the middle (21 Dec 2026, the user's report: with the same room either side they sat high)
    expect(paper.className.split(' ')).toEqual(expect.arrayContaining(['pt-6', 'pb-3']));
    // The rule under the paper, not on it
    const rule = strip.querySelector('.atlas-rule');
    expect(rule.getAttribute('aria-hidden')).toBe('true');
    expect(paper.contains(rule)).toBe(false);
    expect(strip.lastElementChild).toBe(rule);
  });
});

describe('PageTitleCard in the atlas look', () => {
  // Its title over the About page's curved gold swash (17 Dec 2026, the user's wish), not a straight rule
  it('is the page’s title as the boarding pass has it: kicker, one h1, the gold swash and the subtitle; no stamp', () => {
    const ref = React.createRef();
    const { container } = inAtlas(
      <PageTitleCard
        page='Pricing'
        title='Pricing'
        headingId='h'
        headingRef={ref}
        headingProps={{ tabIndex: -1 }}
        subtitle='Every map starts in Economy.'
        subtitleId='s'
        stamp={['Admit', 'one']}
      >
        <p data-extra />
      </PageTitleCard>,
    );
    const header = container.querySelector('header');
    expect(header.hasAttribute('data-atlas-title')).toBe(true);
    expect(header.className).not.toContain('ticket-edge');
    expect(screen.getByText(`${CompanyName} · Pricing`)).toBeTruthy();
    const heading = document.getElementById('h');
    expect(heading.tagName).toBe('H1');
    expect(heading.getAttribute('tabindex')).toBe('-1');
    expect(ref.current).toBe(heading);
    expect(document.getElementById('s').textContent).toBe('Every map starts in Economy.');
    expect(heading.nextElementSibling.hasAttribute('data-gold-swash')).toBe(true);
    expect(header.querySelector('.atlas-rule')).toBeNull();
    // On the page, in the ground's colours (light mode or dark)
    expect(heading.className).toContain('text-ground-title');
    expect(header.querySelector('[data-extra]')).toBeTruthy();
    expect(header.textContent).not.toContain('Admit');
  });

  it('sits on the page alone, and at the top of its card when embedded', () => {
    const { container, rerender } = inAtlas(<PageTitleCard page='Legal' title='Terms' />);
    expect(container.querySelector('header').className).toContain('pt-2');
    rerender(
      <SiteLookContext.Provider value='atlas'>
        <PageTitleCard page='Legal' title='Terms' embedded />
      </SiteLookContext.Provider>,
    );
    expect(container.querySelector('header').className).toContain('pt-8');
  });
});

describe('PaperStripHeader', () => {
  it('shows the title as a heading and closes with its stamp', () => {
    const onClose = vi.fn();
    const ref = React.createRef();
    render(<PaperStripHeader titleId='t' title='Settings' headingRef={ref} onClose={onClose} closeLabel='Close settings' headingLevel={3} />);
    const heading = document.getElementById('t');
    expect(heading.tagName).toBe('H3');
    // focusable from code only, when the panel opens
    expect(heading.getAttribute('tabindex')).toBe('-1');
    expect(ref.current).toBe(heading);
    fireEvent.click(screen.getByLabelText('Close settings'));
    expect(onClose).toHaveBeenCalled();
  });

  it('isn’t focusable without a heading ref', () => {
    render(<PaperStripHeader titleId='t' title='Box' onClose={() => {}} closeLabel='Close' />);
    expect(document.getElementById('t').getAttribute('tabindex')).toBeNull();
    expect(document.getElementById('t').tagName).toBe('H2');
  });
});
