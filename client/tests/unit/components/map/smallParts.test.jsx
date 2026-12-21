import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import LuggageTag from '@/components/map/LuggageTag';
import StatTile from '@/components/map/StatTile';
import UnplacedPhotosButton from '@/components/map/UnplacedPhotosButton';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import PosterPlaceholder from '@/components/map/PosterPlaceholder';
import PosterImage from '@/components/map/PosterImage';
import MapBanner from '@/components/map/MapBanner';
import { SiteLookContext } from '@/components/site/siteLook';
import MapActionButton from '@/components/map/MapActionButton';
import MapKeyboardHint from '@/components/map/MapKeyboardHint';
import MapRoundButton from '@/components/map/MapRoundButton';
import MapZoomControls from '@/components/map/MapZoomControls';
import PressedStamp from '@/components/map/PressedStamp';
import { LOADING_STAMPS } from '@/components/common/passportStampArt';

// The map's small presentational pieces

describe('VerifyFirstNote', () => {
  it('finishes its sentence with the action', () => {
    const { container } = render(<VerifyFirstNote action='delete a map' />);
    expect(container.textContent).toBe('Verify your email address to delete a map. The link is in the email we sent you.');
  });

  it('says "make changes" by default', () => {
    expect(render(<VerifyFirstNote />).container.textContent).toContain('to make changes.');
  });
});

describe('LuggageTag', () => {
  it('is a div by default, passing on its props and class', () => {
    const { container } = render(
      <LuggageTag aria-label='Key' className='text-xs'>
        <span>Inside</span>
      </LuggageTag>,
    );
    const tag = container.firstChild;
    expect(tag.tagName).toBe('DIV');
    expect(tag.getAttribute('aria-label')).toBe('Key');
    expect(tag.getAttribute('class')).toContain('paper-aged');
    expect(tag.getAttribute('class')).toContain('text-xs');
    expect(tag.textContent).toBe('Inside');
  });

  it('takes another element with `as`', () => {
    const onClick = vi.fn();
    const { container } = render(
      <LuggageTag as='button' type='button' onClick={onClick}>
        Open
      </LuggageTag>,
    );
    fireEvent.click(container.querySelector('button'));
    expect(onClick).toHaveBeenCalled();
  });
});

describe('StatTile', () => {
  const tile = (props) => {
    const { container } = render(
      <dl>
        <StatTile label='Continents' {...props} />
      </dl>,
    );
    return container;
  };

  it('shows its label and number', () => {
    const c = tile({ value: 3 });
    expect(c.querySelector('dt').textContent).toBe('Continents');
    expect(c.querySelector('dd').textContent).toBe('3');
    expect(c.querySelector('dd').getAttribute('class')).toContain('text-lg');
  });

  it('shows 0 for no value, then the unit, the most there can be and a note', () => {
    const c = tile({ value: null, unit: 'km', outOf: 7, note: 'About 0 miles' });
    const [value, note] = c.querySelectorAll('dd');
    expect(value.textContent).toBe('0 km of 7');
    expect(note.textContent).toBe('About 0 miles');
  });

  // 15 Dec 2026, the user's wish: one size for every value, a step under the words' old size
  it('sets a word the same size as a number, and the passport’s back page larger', () => {
    const word = tile({ value: 'New Zealand' }).querySelector('dd').getAttribute('class');
    const number = tile({ value: 437 }).querySelector('dd').getAttribute('class');
    expect(word).toBe(number);
    expect(tile({ value: 3, large: true }).querySelector('dd').getAttribute('class')).toContain('text-3xl');
  });

  // 16 Dec 2026: the passport's distance can run to six figures
  it('sets a large value a size smaller past six characters, so it fits its tile', () => {
    expect(tile({ value: '62,900', large: true }).querySelector('dd').getAttribute('class')).toContain('text-3xl');
    const long = tile({ value: '162,900', large: true }).querySelector('dd').getAttribute('class');
    expect(long).toContain('text-2xl');
    expect(long).not.toContain('text-3xl');
    // Only the large tiles: the statistics panel's are one size
    expect(tile({ value: '162,900' }).querySelector('dd').getAttribute('class')).toContain('text-lg');
  });
});

describe('UnplacedPhotosButton', () => {
  it('shows nothing without photos', () => {
    expect(render(<UnplacedPhotosButton count={0} onOpen={() => {}} />).container.firstChild).toBeNull();
  });

  // 19 Dec 2026, the user's wish: just "Unplaced", not "Unplaced photos"
  it('says “Unplaced” and counts them in one string, with a plus when there are more', () => {
    const onOpen = vi.fn();
    render(<UnplacedPhotosButton count={30} more onOpen={onOpen} />);
    fireEvent.click(screen.getByText('Unplaced (30+)'));
    expect(onOpen).toHaveBeenCalled();
    render(<UnplacedPhotosButton count={2} onOpen={onOpen} />);
    expect(screen.getByText('Unplaced (2)')).toBeTruthy();
    expect(screen.queryByText(/Unplaced photos/)).toBeNull();
  });

  // 19 Dec 2026, the user's wish: a photo's icon before its words
  it('has a photo’s icon before its words', () => {
    render(<UnplacedPhotosButton count={2} onOpen={() => {}} iconStart />);
    const button = screen.getByText('Unplaced (2)').closest('button');
    expect(button.firstElementChild.tagName.toLowerCase()).toBe('svg');
    expect(button.firstElementChild.getAttribute('aria-hidden')).toBe('true');
    expect(button.className).toContain('grid-cols-[1.25rem_minmax(0,1fr)]');
  });
});

describe('PanelEmptyState', () => {
  it('shows its title, text, steps and buttons over faint stamps', () => {
    const { container } = render(
      <PanelEmptyState icon={<i data-icon='' />} title='Nothing yet' text='Add a trip.' steps={[{ icon: <b />, text: 'Open Trips.' }]}>
        <button type='button'>Go</button>
      </PanelEmptyState>,
    );
    expect(container.querySelector('h3').textContent).toBe('Nothing yet');
    expect(screen.getByText('Add a trip.')).toBeTruthy();
    expect(container.querySelectorAll('ol li').length).toBe(1);
    expect(screen.getByText('Open Trips.')).toBeTruthy();
    expect(screen.getByText('Go')).toBeTruthy();
    expect(container.querySelector('[data-icon]').closest('[aria-hidden]').getAttribute('aria-hidden')).toBe('true');
    expect(container.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    // Not loading: no status, no turning ring
    expect(container.querySelector('[role="status"]')).toBeNull();
    expect(container.querySelector('[data-busy-ring]')).toBeNull();
  });

  it('leaves out the steps and buttons when there are none', () => {
    const { container } = render(<PanelEmptyState icon={null} title='T' text='X' />);
    expect(container.querySelector('ol')).toBeNull();
    expect(container.querySelector('button')).toBeNull();
    // Unnamed, the buttons' box the steps' width
    expect(container.querySelector('section').hasAttribute('aria-labelledby')).toBe(false);
  });

  // 17 Dec 2026, the user's wish: the photo album's tags on the page, a row of chips
  it('gives `wide` children a wider box, and is named by its title given an id', () => {
    const { container, rerender } = render(
      <PanelEmptyState icon={null} title='Your tags'>
        <ul data-chips='' />
      </PanelEmptyState>,
    );
    expect(container.querySelector('[data-chips]').parentElement.className).toContain('max-w-xs');
    rerender(
      <PanelEmptyState wide titleId='tags-title' icon={null} title='Your tags'>
        <ul data-chips='' />
      </PanelEmptyState>,
    );
    const box = container.querySelector('[data-chips]').parentElement;
    expect(box.className).toContain('max-w-3xl');
    expect(box.className).not.toContain('max-w-xs');
    expect(container.querySelector('h3').id).toBe('tags-title');
    expect(container.querySelector('section').getAttribute('aria-labelledby')).toBe('tags-title');
  });

  // 27 Nov 2026, the user's wish: the photo album's first load, centred, not a small spinner
  it('while busy, is a status with a ring turning round its stamp and no heading', () => {
    const { container } = render(<PanelEmptyState busy icon={<i data-icon='' />} title='Opening the album…' />);
    const status = container.querySelector('[role="status"]');
    expect(status.hasAttribute('data-panel-busy')).toBe(true);
    expect(status.querySelector('p').textContent).toBe('Opening the album…');
    expect(container.querySelector('h3')).toBeNull();
    const ring = container.querySelector('[data-busy-ring]');
    expect(ring.className).toContain('motion-safe:animate-[spin_5s_linear_infinite]');
    expect(ring.closest('[aria-hidden]').contains(container.querySelector('[data-icon]'))).toBe(true);
    // A map panel's page by default
    expect(status.getAttribute('data-shape')).toBe('page');
    expect(status.className).toContain('min-h-[22rem]');
  });

  // 16 Dec 2026, the user's wish: the passport page loads in "a passport shaped loading container"
  it('can be a closed passport’s shape, upright with round corners, as wide as its card', () => {
    const { container } = render(<PanelEmptyState busy shape='passport' icon={<i data-icon='' />} title='Opening the passport…' />);
    const status = container.querySelector('[role="status"]');
    expect(status.getAttribute('data-shape')).toBe('passport');
    expect(status.className).toContain('aspect-[88/125]');
    expect(status.className).toContain('w-full');
    expect(status.className).toContain('rounded-xl');
    expect(status.className).not.toContain('min-h-[22rem]');
    expect(container.querySelector('[data-busy-ring]')).not.toBeNull();
  });

  // 17 Dec 2026, the user's wish: the share dialog's loading box "the same shape and size as the open modal"
  it('can fill the box it’s in, with no height of its own', () => {
    const { container } = render(<PanelEmptyState busy shape='fill' icon={<i data-icon='' />} title='Opening sharing…' />);
    const status = container.querySelector('[role="status"]');
    expect(status.getAttribute('data-shape')).toBe('fill');
    expect(status.className).toContain('min-h-0');
    expect(status.className).toContain('rounded-lg');
    expect(status.className).not.toContain('min-h-[22rem]');
    expect(status.className).not.toContain('aspect-');
  });

  // 21 Dec 2026, the user's wish: the old spinner only in buttons, everywhere else this stamp "in a
  // container ... in the shape of whatever is loading"
  it('can be a smaller card, with a smaller stamp and title', () => {
    const { container } = render(<PanelEmptyState busy shape='card' icon={<i data-icon='' />} title='Loading your plan…' />);
    const status = container.querySelector('[role="status"]');
    expect(status.getAttribute('data-shape')).toBe('card');
    expect(status.className).toContain('min-h-[12rem]');
    expect(status.className).not.toContain('min-h-[22rem]');
    expect(container.querySelector('[data-busy-ring]').parentElement.parentElement.className).toContain('w-20');
    expect(status.querySelector('p').className).toContain('text-xl');
    expect(status.querySelector('p').textContent).toBe('Loading your plan…');
  });

  it('can be a postcard’s shape', () => {
    const { container } = render(<PanelEmptyState busy shape='postcard' icon={<i data-icon='' />} title='Loading your postcards…' />);
    const status = container.querySelector('[role="status"]');
    expect(status.getAttribute('data-shape')).toBe('postcard');
    expect(status.className).toContain('aspect-[3/2]');
    expect(container.querySelector('[data-busy-ring]').parentElement.parentElement.className).toContain('w-20');
  });

  it('can be a slim row, its stamp beside its words', () => {
    const { container } = render(<PanelEmptyState busy shape='row' icon={<i data-icon='' />} title='Loading more of the story…' />);
    const status = container.querySelector('[role="status"]');
    expect(status.getAttribute('data-shape')).toBe('row');
    expect(status.className).toContain('grid-cols-[auto_minmax(0,1fr)]');
    expect(status.className).toContain('text-left');
    expect(status.className).not.toContain('min-h-');
    expect(container.querySelector('[data-busy-ring]').parentElement.parentElement.className).toContain('w-12');
    expect(status.querySelector('p').className).toContain('text-base');
    expect(status.querySelector('p').textContent).toBe('Loading more of the story…');
  });
});

describe('PosterPlaceholder', () => {
  it('is an image named for its place, with the name on poster paper', () => {
    const { container } = render(<PosterPlaceholder countryName='Wales' />);
    const card = container.querySelector('[role="img"]');
    expect(card.getAttribute('aria-label')).toBe('Wales: travel poster coming soon');
    expect(screen.getByText('Wales').getAttribute('class')).toContain('text-4xl');
    expect(screen.getByText('Poster coming soon')).toBeTruthy();
  });

  it('steps the compact name down with its longest word', () => {
    const size = (name) => {
      const { container, unmount } = render(<PosterPlaceholder countryName={name} compact />);
      const cls = container.querySelector('[lang="en"]').getAttribute('class');
      unmount();
      return cls;
    };
    expect(size('North Pole')).toContain('text-sm');
    expect(size('Herzegovina')).toContain('text-xs');
    expect(size('Liechtenstein')).toContain('text-[0.625rem]');
  });
});

describe('PosterImage', () => {
  it('draws the poster as AVIF with a WebP fallback, at its own shape', () => {
    const { container } = render(<PosterImage poster={{ name: 'fr-paris', ratio: '1024/1536' }} alt='Paris' />);
    const img = container.querySelector('img');
    expect(img.getAttribute('src')).toMatch(/visitCountryPosters\/fr-paris-800\.webp$/);
    expect(img.getAttribute('alt')).toBe('Paris');
    expect(container.querySelector('source').getAttribute('srcset')).toMatch(/fr-paris-800\.avif$/);
    expect(container.querySelector('source').getAttribute('type')).toBe('image/avif');
  });

  // The loading stamp with a map over a poster still loading, when asked for (the slideshow's
  // title cards alone, 17 Dec 2026, the user's wish)
  it('has the loading stamp, with a map, over it until it loads, when asked for', () => {
    const { container } = render(<PosterImage poster={{ name: 'fr-paris', ratio: '1024/1536' }} alt='Paris' loadingStamp />);
    const loading = container.querySelector('[data-picture-loading]');
    expect(loading.querySelector('[data-busy-ring]')).not.toBeNull();
    expect(loading.querySelector('svg')).not.toBeNull();
    fireEvent.load(container.querySelector('img'));
    expect(container.querySelector('[data-picture-loading]')).toBeNull();
  });

  // 17 Dec 2026, the user's wish: every other poster has the blur alone while it loads
  it('draws no loading stamp otherwise, only the blur', () => {
    const { container } = render(<PosterImage poster={{ name: 'fr-paris', ratio: '1024/1536' }} alt='Paris' />);
    expect(container.querySelector('[data-picture-loading]')).toBeNull();
    expect(container.querySelector('img').className).toContain('blur-sm');
  });
});

describe('MapBanner', () => {
  // In the atlas look (the map page's since 4 Dec 2026) the name is the book serif's bold
  // capitals; its colours are atlas-paperwork's --banner tokens
  it('sets the name in the atlas look’s bold capitals on the map page, the travel face elsewhere', () => {
    const name = (look) => {
      const { container, unmount } = render(
        <SiteLookContext.Provider value={look}>
          <MapBanner map={{ name: 'Our travels' }} />
        </SiteLookContext.Provider>,
      );
      const classes = container.querySelector('[data-banner-band] p').className;
      unmount();
      return classes;
    };
    expect(name('atlas')).toContain('font-bold');
    expect(name('atlas')).not.toContain('font-travel');
    expect(name('poster')).toContain('font-travel');
  });

  it('shows the map’s name alone between two stars', () => {
    const { container } = render(<MapBanner map={{ name: 'Charlie & Alex’s travels' }} />);
    const banner = container.querySelector('section');
    expect(banner.getAttribute('aria-label')).toBe('Map banner');
    expect(banner.querySelector('[data-banner-band] p').textContent).toBe('Charlie & Alex’s travels');
    expect([...banner.querySelectorAll('span[aria-hidden="true"]')].filter((s) => s.textContent === '★').length).toBe(2);
    expect(banner.querySelector('[data-supporter-badge]')).toBeNull();
  });

  // 4 Dec 2026, the user's wish: a drag or a double-click highlighted the banner's words
  it('can’t be selected, the name or the supporter badge', () => {
    const { container } = render(<MapBanner map={{ name: 'Our travels' }} supporter={{ plan: 'PREMIUM', name: 'First Class', shown: true }} />);
    const banner = container.querySelector('section');
    expect(banner.className).toContain('select-none');
    expect(banner.contains(banner.querySelector('[data-supporter-badge]'))).toBe(true);
  });

  // The supporter badge (24 Nov 2026, the user's wish): a paying member's plan, stitched into
  // the band under the name (27 Nov 2026, the user's wish: it hung below the band)
  it('carries a paying member’s badge in its band, under the name: a link to the plans, in a new tab', () => {
    const { container } = render(<MapBanner map={{ name: 'Our travels' }} supporter={{ plan: 'PREMIUM', name: 'First Class', shown: true }} />);
    const band = container.querySelector('section [data-banner-band]');
    const badge = band.querySelector('[data-supporter-badge]');
    expect(badge.getAttribute('data-supporter-badge')).toBe('PREMIUM');
    // After the name, in the same band
    expect(band.querySelector('p').compareDocumentPosition(badge) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(badge.tagName).toBe('A');
    expect(badge.getAttribute('href')).toBe('/pricing');
    expect(badge.getAttribute('target')).toBe('_blank');
    expect(badge.getAttribute('rel')).toBe('noopener');
    expect(badge.getAttribute('aria-label')).toBe('First Class member. About our plans (opens in a new tab)');
    expect(badge.textContent).toContain('First Class member');
    // Cut from the First Class passport's cover
    expect(badge.getAttribute('class')).toContain('passport-first');
  });

  it('gives Business its own, cut from the navy cover', () => {
    const { container } = render(<MapBanner map={{ name: 'Our travels' }} supporter={{ plan: 'REGULAR', name: 'Business', shown: true }} />);
    const badge = container.querySelector('[data-banner-band] [data-supporter-badge]');
    expect(badge.textContent).toContain('Business Class member');
    expect(badge.getAttribute('class')).toContain('passport-business');
  });

  // 14 Dec 2026, the user's report: "text isnt vertically centered" (capitals sit high in their line)
  it('lowers the words an eighth of an em into the middle of the tag, the stars as they are', () => {
    const { container } = render(<MapBanner map={{ name: 'Our travels' }} supporter={{ plan: 'PREMIUM', name: 'First Class', shown: true }} />);
    const parts = [...container.querySelectorAll('[data-supporter-badge] > span')];
    expect(parts.map((part) => part.textContent)).toEqual(['★', 'First Class member', '★']);
    expect(parts[1].getAttribute('class')).toBe('relative top-[0.125em]');
    expect(parts[0].getAttribute('class')).not.toContain('top-');
    expect(parts[2].getAttribute('class')).not.toContain('top-');
  });
});

describe('MapActionButton', () => {
  it('is a poster button that calls back', () => {
    const onClick = vi.fn();
    render(<MapActionButton onClick={onClick}>Save</MapActionButton>);
    const button = screen.getByText('Save');
    expect(button.getAttribute('type')).toBe('button');
    expect(button.getAttribute('class')).toContain('btn-poster');
    fireEvent.click(button);
    expect(onClick).toHaveBeenCalled();
  });

  it('is quiet, danger, a submit button, or busy and disabled', () => {
    render(<MapActionButton quiet>Q</MapActionButton>);
    render(<MapActionButton danger>D</MapActionButton>);
    render(<MapActionButton type='submit' busy>B</MapActionButton>);
    render(<MapActionButton disabled>X</MapActionButton>);
    expect(screen.getByText('Q').getAttribute('class')).toContain('btn-paper');
    expect(screen.getByText('D').getAttribute('class')).toContain('btn-danger');
    const busy = screen.getByText('B');
    expect(busy.getAttribute('type')).toBe('submit');
    expect(busy.disabled).toBe(true);
    expect(busy.getAttribute('aria-busy')).toBe('true');
    expect(screen.getByText('X').disabled).toBe(true);
    expect(screen.getByText('X').hasAttribute('aria-busy')).toBe(false);
  });
});

describe('MapKeyboardHint', () => {
  it('is the map’s description, shown only for keyboard focus (no pointer press)', () => {
    const { container } = render(<MapKeyboardHint id='hint-1'>Use the arrow keys.</MapKeyboardHint>);
    const hint = container.querySelector('p');
    expect(hint.id).toBe('hint-1');
    expect(hint.textContent).toBe('Use the arrow keys.');
    expect(hint.getAttribute('class')).toContain('opacity-0');
    expect(hint.getAttribute('class')).toContain('peer-[:focus-visible:not([data-pointer-focus])]:opacity-100');
    expect(hint.getAttribute('class')).toContain('pointer-events-none');
  });
});

describe('MapRoundButton', () => {
  it('is named by its label, with the label as its title', () => {
    render(
      <MapRoundButton label='Zoom in' onClick={() => {}}>
        +
      </MapRoundButton>,
    );
    const button = screen.getByLabelText('Zoom in');
    expect(button.getAttribute('title')).toBe('Zoom in');
    expect(button.hasAttribute('aria-pressed')).toBe(false);
    expect(button.hasAttribute('aria-describedby')).toBe(false);
  });

  it('says whether its panel is open, and reads its description', () => {
    render(
      <MapRoundButton label='Stats' pressed description='8 countries' onClick={() => {}}>
        S
      </MapRoundButton>,
    );
    const button = screen.getByLabelText('Stats');
    expect(button.getAttribute('aria-pressed')).toBe('true');
    const described = document.getElementById(button.getAttribute('aria-describedby'));
    expect(described.textContent).toBe('8 countries');
    expect(described.hidden).toBe(true);
    expect(button.getAttribute('class')).toContain('bg-poster-red-deep');
  });

  it('lets go of focus after a click, but keeps it for Enter or Space', () => {
    const onClick = vi.fn();
    render(
      <MapRoundButton label='Go' onClick={onClick}>
        G
      </MapRoundButton>,
    );
    const button = screen.getByLabelText('Go');
    button.focus();
    fireEvent.click(button, { detail: 0 });
    expect(document.activeElement).toBe(button);
    fireEvent.click(button, { detail: 1 });
    expect(document.activeElement).not.toBe(button);
    expect(onClick).toHaveBeenCalledTimes(2);
  });

  it('runs onIntent on hover, focus and press', () => {
    const onIntent = vi.fn();
    render(
      <MapRoundButton label='Go' onIntent={onIntent} onClick={() => {}}>
        G
      </MapRoundButton>,
    );
    const button = screen.getByLabelText('Go');
    fireEvent.pointerEnter(button);
    fireEvent.focus(button);
    fireEvent.pointerDown(button);
    expect(onIntent.mock.calls.length).toBeGreaterThanOrEqual(3);
  });

  it('can be disabled', () => {
    render(
      <MapRoundButton label='Up' disabled onClick={() => {}}>
        U
      </MapRoundButton>,
    );
    expect(screen.getByLabelText('Up').disabled).toBe(true);
  });
});

describe('MapZoomControls', () => {
  const viewport = () => ({ zoomIn: vi.fn(), zoomOut: vi.fn(), reset: vi.fn() });

  it('zooms out, in, and shows the whole world, in that order', () => {
    const vp = viewport();
    const { container } = render(<MapZoomControls viewport={vp} />);
    expect(container.firstChild.getAttribute('role')).toBe('group');
    expect(container.firstChild.getAttribute('aria-label')).toBe('Zoom');
    expect([...container.querySelectorAll('button')].map((b) => b.getAttribute('aria-label'))).toEqual(['Zoom out', 'Zoom in', 'Show the whole world']);
    fireEvent.click(screen.getByLabelText('Zoom out'));
    fireEvent.click(screen.getByLabelText('Zoom in'));
    fireEvent.click(screen.getByLabelText('Show the whole world'));
    expect(vp.zoomOut).toHaveBeenCalled();
    expect(vp.zoomIn).toHaveBeenCalled();
    expect(vp.reset).toHaveBeenCalled();
  });

  it('shows a country instead on its own map', () => {
    const vp = viewport();
    const onReset = vi.fn();
    render(<MapZoomControls viewport={vp} resetLabel='Show all of France' onReset={onReset} />);
    fireEvent.click(screen.getByLabelText('Show all of France'));
    expect(onReset).toHaveBeenCalled();
    expect(vp.reset).not.toHaveBeenCalled();
  });
});

describe('PressedStamp', () => {
  it('draws its stamp where it landed, at its tilt and size, with its own arc', () => {
    const stamp = { key: 1, design: 0, left: 25, top: 40, rotate: 12, scale: 0.9 };
    const { container } = render(<PressedStamp stamp={stamp} arcId='arc-1' />);
    const svg = container.querySelector('svg');
    expect(svg.style.left).toBe('25%');
    expect(svg.style.top).toBe('40%');
    expect(svg.getAttribute('class')).toContain('motion-safe:animate-stamp-in');
    expect(container.querySelector('path#arc-1')).not.toBeNull();
    expect(container.querySelector('g[transform="scale(0.9)"]')).not.toBeNull();
    expect(LOADING_STAMPS.length).toBeGreaterThan(0);
    // Its key, for the e2e tests to follow it through a load
    expect(svg.getAttribute('data-loading-stamp')).toBe('1');
  });
});
