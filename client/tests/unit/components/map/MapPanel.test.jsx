import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import MapPanel from '@/components/map/MapPanel';
import MapPanelFallback from '@/components/map/MapPanelFallback';
import { FALLBACK_LOADING, PANEL_LOADING, TALL_PANELS } from '@/utils/map/panelLoading';
import MapOverlayBoundary from '@/components/map/MapOverlayBoundary';
import { SiteLookContext } from '@/components/site/siteLook';

describe('MapPanel', () => {
  it('is a non-modal dialog named by its heading, which takes focus', async () => {
    render(
      <MapPanel title='Travel statistics' onClose={() => {}}>
        <p>Body</p>
      </MapPanel>,
    );
    const panel = document.querySelector('[data-map-panel]');
    expect(panel.getAttribute('role')).toBe('dialog');
    expect(panel.getAttribute('aria-modal')).toBe('false');
    const heading = document.getElementById(panel.getAttribute('aria-labelledby'));
    expect(heading.textContent).toBe('Travel statistics');
    await waitFor(() => expect(document.activeElement).toBe(heading));
    expect(screen.getByText('Body')).toBeTruthy();
  });

  it('closes with its stamp and with Escape', () => {
    const onClose = vi.fn();
    render(<MapPanel title='Trips' onClose={onClose} />);
    fireEvent.click(screen.getByLabelText('Close Trips'));
    fireEvent.keyDown(document.querySelector('[data-map-panel]'), { key: 'Escape' });
    expect(onClose).toHaveBeenCalledTimes(2);
  });

  it('is 28.5rem wide, Settings 37.5rem and the photo album 76% of a large screen', () => {
    const width = (props) => {
      const { unmount } = render(<MapPanel title='X' onClose={() => {}} {...props} />);
      const cls = document.querySelector('[data-map-panel]').getAttribute('class');
      unmount();
      return cls;
    };
    expect(width({})).toContain('nophone:w-[28.5rem]');
    expect(width({ roomy: true })).toContain('nophone:w-[37.5rem]');
    expect(width({ wide: true })).toContain('lg:w-[76vw]');
  });

  it('puts a footer under a perforation, and stretches one child with `fill`', () => {
    const { container } = render(
      <MapPanel title='X' onClose={() => {}} fill footer={<span>Foot</span>}>
        <p>Body</p>
      </MapPanel>,
    );
    expect(container.querySelector('footer').textContent).toBe('Foot');
    expect(screen.getByText('Body').parentElement.getAttribute('class')).toContain('content-stretch');
  });
});

// The map page's containers in the site's atlas look (4 Dec 2026, the user's wish)
describe('MapPanel in the atlas look', () => {
  it('is the atlas card, its title in gold capitals over a gold rule', () => {
    render(
      <SiteLookContext.Provider value='atlas'>
        <MapPanel title='Travel statistics' onClose={() => {}}>
          <p>Body</p>
        </MapPanel>
      </SiteLookContext.Provider>,
    );
    const panel = document.querySelector('[data-map-panel]');
    expect(panel.hasAttribute('data-atlas-card')).toBe(true);
    expect(panel.className).toContain('atlas-card');
    expect(panel.className).toContain('atlas-fields');
    expect(panel.className).not.toContain('ticket-edge');
    const header = panel.querySelector('header');
    expect(header.className).not.toContain('paper-aged');
    expect(header.querySelector('h2').className).toContain('text-atlas-title');
    expect(header.querySelector('.atlas-rule')).toBeTruthy();
    expect(screen.getByLabelText('Close Travel statistics')).toBeTruthy();
  });

  it('is the poster look’s paperwork anywhere else', () => {
    render(<MapPanel title='Trips' onClose={() => {}} />);
    const panel = document.querySelector('[data-map-panel]');
    expect(panel.hasAttribute('data-atlas-card')).toBe(false);
    expect(panel.className).toContain('ticket-edge');
    expect(panel.querySelector('header').className).toContain('paper-aged');
  });
});

// 17 Dec 2026, the user's wish: the photo album and Life's One Shots "stay at one fixed size
// which is the full size", whatever they show
describe('MapPanel: tall', () => {
  it('is as tall as its content on wide screens, up to the page’s room, unless tall', () => {
    const { unmount } = render(<MapPanel title='Trips' onClose={() => {}} />);
    const short = document.querySelector('[data-map-panel]').className;
    expect(short).toContain('nophone:h-auto');
    expect(short).toContain('nophone:max-h-full');
    unmount();
    render(<MapPanel title='Photo album' wide tall onClose={() => {}} />);
    const tall = document.querySelector('[data-map-panel]').className;
    expect(tall).toContain('nophone:h-full');
    expect(tall).not.toContain('nophone:h-auto');
    // On phones every panel fills the screen anyway
    expect(tall.split(' ')).toContain('h-full');
  });

  it('is the photo album and Life’s One Shots', () => {
    expect([...TALL_PANELS].sort()).toEqual(['oneShots', 'photos']);
  });
});

// 17 Dec 2026, the user's redesign of Life's One Shots: its list and Share on the title's row,
// its chapter index and chapter each scrolling on their own
describe('MapPanel: actions and a body that doesn’t scroll', () => {
  it('puts buttons on the title’s row before the close stamp, in either look', () => {
    for (const look of ['atlas', 'poster']) {
      const { unmount } = render(
        <SiteLookContext.Provider value={look}>
          <MapPanel title='Life’s One Shots' onClose={() => {}} actions={<button type='button'>Share</button>}>
            <p>Body</p>
          </MapPanel>
        </SiteLookContext.Provider>,
      );
      const header = document.querySelector('[data-map-panel] header');
      const actions = header.querySelector('[data-panel-actions]');
      expect(actions.textContent).toBe('Share');
      // Title, the buttons, the close stamp
      expect(header.className).toContain('grid-cols-[minmax(0,1fr)_auto_auto]');
      expect(actions.previousElementSibling.tagName).toBe('H2');
      expect(actions.nextElementSibling.getAttribute('aria-label')).toBe('Close Life’s One Shots');
      if (look === 'atlas') expect(header.querySelector('.atlas-rule').className).toContain('col-span-3');
      unmount();
    }
    // None: the title and the stamp alone
    render(<MapPanel title='Trips' onClose={() => {}} />);
    const header = document.querySelector('[data-map-panel] header');
    expect(header.querySelector('[data-panel-actions]')).toBeNull();
    expect(header.className).toContain('grid-cols-rev');
  });

  it('scrolls its body unless told not to, when its one child takes the whole height', () => {
    const { unmount } = render(
      <MapPanel title='Trips' onClose={() => {}}>
        <p>Body</p>
      </MapPanel>,
    );
    expect(document.querySelector('[data-panel-body]').className).toContain('overflow-y-auto');
    unmount();
    render(
      <MapPanel title='Life’s One Shots' scroll={false} onClose={() => {}}>
        <p>Body</p>
      </MapPanel>,
    );
    const body = document.querySelector('[data-panel-body]').className;
    expect(body).not.toContain('overflow-y-auto');
    expect(body).toContain('overflow-hidden');
    expect(body).toContain('grid-rows-[minmax(0,1fr)]');
    expect(body).toContain('min-h-0');
    // Edge to edge top and bottom: its parts keep their own room
    expect(body).not.toContain('py-4');
  });
});

describe('MapPanelFallback', () => {
  it('stands in for the album and One Shots at their own size, wide and the whole height', () => {
    for (const panel of TALL_PANELS) {
      const { container, unmount } = render(<MapPanelFallback panel={panel} />);
      const card = container.firstChild;
      expect(card.className).toContain('lg:w-[76vw]');
      expect(card.className).not.toContain('nophone:h-auto');
      expect(card.className).not.toContain('nophone:w-[28.5rem]');
      expect(card.querySelector('[data-panel-busy]').textContent).toContain(PANEL_LOADING[panel].title);
      unmount();
    }
    const { container } = render(<MapPanelFallback panel='stats' />);
    expect(container.firstChild.className).toContain('nophone:h-auto');
    expect(container.firstChild.className).toContain('nophone:w-[28.5rem]');
  });

  // 16 Dec 2026, the user's wish: the photo album's loading page in a rounded container, the
  // panel's own icon in the ring where it has one, else the camera
  it('is the photo album’s loading page, taking no focus, while the code is on its way', () => {
    const { container } = render(<MapPanelFallback panel='stats' />);
    const status = container.querySelector('[role="status"]');
    expect(status.hasAttribute('data-panel-busy')).toBe(true);
    expect(status.querySelector('[data-busy-ring]')).not.toBeNull();
    expect(status.querySelector('svg')).not.toBeNull();
    expect(status.textContent).toContain(PANEL_LOADING.stats.title);
    expect(container.firstChild.getAttribute('data-panel-loading')).toBe('stats');
    expect(container.querySelector('[data-map-panel]')).toBeNull();
    expect(container.querySelector('.animate-spin')).toBeNull();
    expect(document.activeElement).toBe(document.body);
  });

  it('has words and an icon for every panel but the unplaced photos and adding photos, which take the camera', () => {
    for (const [panel, { Icon, title }] of Object.entries(PANEL_LOADING)) {
      expect(typeof Icon).toBe('function');
      expect(title).toMatch(/^Opening .+…$/);
      expect(panel).not.toMatch(/^(unplaced|upload)$/);
    }
    // The album and the bucket list as their own loading pages, so nothing changes as they take over
    expect(PANEL_LOADING.photos.title).toBe('Opening the album…');
    expect(PANEL_LOADING.bucket.title).toBe('Opening the bucket list…');
    const { container } = render(<MapPanelFallback panel='upload' />);
    expect(container.querySelector('[role="status"]').textContent).toContain(FALLBACK_LOADING.title);
    expect(container.firstChild.getAttribute('data-panel-loading')).toBe('upload');
  });

  it('is a rounded panel card in the atlas look, as wide as a panel on wide screens', () => {
    const { container } = render(
      <SiteLookContext.Provider value='atlas'>
        <MapPanelFallback panel='countries' />
      </SiteLookContext.Provider>,
    );
    const card = container.firstChild;
    expect(card.className).toContain('atlas-card');
    expect(card.className).not.toContain('ticket-edge');
    expect(card.className).toContain('nophone:w-[28.5rem]');
    expect(card.className).toContain('h-full');
  });

  it('says it couldn’t open, in a panel that closes', () => {
    const onClose = vi.fn();
    render(<MapPanelFallback failed onClose={onClose} />);
    expect(screen.getByRole('alert').textContent).toContain('couldn’t be opened');
    fireEvent.click(screen.getByLabelText('Close Not opened'));
    expect(onClose).toHaveBeenCalled();
  });
});

describe('MapOverlayBoundary', () => {
  it('shows its dialog', () => {
    render(
      <MapOverlayBoundary onClose={() => {}}>
        <p>Dialog</p>
      </MapOverlayBoundary>,
    );
    expect(screen.getByText('Dialog')).toBeTruthy();
  });

  it('says "Not opened" when the dialog fails, instead of taking the page down', () => {
    vi.spyOn(console, 'error').mockImplementation(() => {});
    vi.spyOn(console, 'info').mockImplementation(() => {});
    const Broken = () => {
      throw new Error('chunk failed');
    };
    const onClose = vi.fn();
    render(
      <MapOverlayBoundary onClose={onClose}>
        <Broken />
      </MapOverlayBoundary>,
    );
    expect(screen.getByText('Not opened')).toBeTruthy();
    fireEvent.click(screen.getByLabelText('Close Not opened'));
    expect(onClose).toHaveBeenCalled();
  });
});
