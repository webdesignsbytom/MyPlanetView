import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { act, fireEvent, waitFor, within } from '@testing-library/react';
import DesignLabPage from '@/pages/dev/DesignLabPage';
import { DEV_DESIGN_LAB_PAGE_URL } from '@/utils/constants/routes';
import { ACTION_DESIGNS, ALBUM_DESIGNS, SAMPLE_ACTIONS, SAMPLE_ALBUMS } from '@/utils/designLab/buttonOptions';
import { LOADER_TYPES } from '@/utils/designLab/loaderOptions';
import { MORE_TAB_DESIGNS, SIDE_TAB_DESIGNS, TAB_SAMPLE_SETS, TAB_TYPES } from '@/utils/designLab/tabOptions';
import { ADMIN_FILTER_ON, BUCKET_FILTER_ON, PHOTO_TAB_ON } from '@/utils/layout/tabStyles';
import { CARD_OPTIONS } from '@/components/bucketList/cardOptions/cardOptionList';
import { BAR_MS } from '@/components/designLab/LoopingBarSample';
import { LOAD_MS } from '@/components/designLab/MapLoadingLoop';
import { PICTURE_LOADING_CLASS } from '@/components/common/AppImage';
import { headings, onlyMain, renderPage } from '../renderPage';

// 15 Dec 2026, the user's wish: "make a new test page with a bunch of different options"; the
// button lab until 16 Dec 2026 ("change the name from button lab to design lab")
const designs = (section) => [...document.querySelectorAll(`section[aria-labelledby="${section}"] [data-lab-design]`)];

describe('DesignLabPage (dev server only)', () => {
  it('has one main, labelled by its h1, and is never indexed', async () => {
    renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('design-lab-heading');
    expect(headings()[0]).toBe('Design lab');
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toBe('noindex,nofollow'));
  });

  it('numbers every design of both sets, the ticket’s own first', () => {
    renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
    expect(ALBUM_DESIGNS.length).toBeGreaterThanOrEqual(6);
    expect(ACTION_DESIGNS.length).toBeGreaterThanOrEqual(6);
    const albums = designs('lab-albums');
    const actions = designs('lab-actions');
    expect(albums.map((el) => el.getAttribute('data-lab-design'))).toEqual(ALBUM_DESIGNS.map((d) => d.id));
    expect(actions.map((el) => el.getAttribute('data-lab-design'))).toEqual(ACTION_DESIGNS.map((d) => d.id));
    expect(albums[0].querySelector('h3').textContent).toBe('1. Pressed keys (now)');
    expect(actions[0].querySelector('h3').textContent).toBe('1. Big pills (now)');
    // Each the ticket's buttons drawn its way: every album, every action
    for (const el of albums) for (const album of SAMPLE_ALBUMS) expect(el.textContent).toContain(album.title);
    for (const el of actions.filter((el) => el.getAttribute('data-lab-design') !== 'more')) {
      for (const action of SAMPLE_ACTIONS) expect(el.textContent).toMatch(new RegExp(`${action.label}|${action.short}`));
    }
  });

  it('presses an album in one design without changing the others', () => {
    renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
    const [keys, tabs] = designs('lab-albums');
    const pressed = (el) => [...el.querySelectorAll('[aria-pressed="true"]')].map((b) => b.textContent);
    const second = SAMPLE_ALBUMS[1].title;
    fireEvent.click(within(tabs).getByText(new RegExp(second)));
    expect(pressed(tabs).join()).toContain(second);
    expect(pressed(keys).join()).not.toContain(second);
  });

  it('opens the “More” design’s menu, and draws every sample at a phone’s width when asked', () => {
    renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
    const more = document.querySelector('[data-lab-design="more"]');
    const toggle = within(more).getByRole('button', { expanded: false });
    fireEvent.click(toggle);
    expect(toggle.getAttribute('aria-expanded')).toBe('true');
    for (const action of SAMPLE_ACTIONS) expect(more.textContent).toMatch(new RegExp(`${action.label}|${action.short}`));

    const ground = () => document.querySelector('[data-lab-design] .atlas-card');
    expect(ground().className).toContain('max-w-[36rem]');
    fireEvent.click(document.getElementById('design-lab-phone'));
    expect(ground().className).toContain('max-w-[21rem]');
  });

  // 17 Dec 2026, the user's wish: "give these sections more of a clear gap"
  it('parts every two sections with a gold rule, room either side, hidden from screen readers', () => {
    renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
    const sections = [...document.querySelectorAll('main section[aria-labelledby^="lab-"]')];
    const dividers = [...document.querySelectorAll('main [data-lab-divider]')];
    expect(dividers).toHaveLength(sections.length - 1);
    sections.slice(0, -1).forEach((section, i) => {
      expect(section.nextElementSibling).toBe(dividers[i]);
      expect(dividers[i].nextElementSibling).toBe(sections[i + 1]);
    });
    for (const el of dividers) {
      expect(el.getAttribute('aria-hidden')).toBe('true');
      expect(el.className).toContain('py-10');
      expect(el.querySelector('.atlas-rule')).not.toBeNull();
    }
  });

  // 17 Dec 2026, the user's wish: "a new section between the buttons and the loading spinners ...
  // we will be working on the selector tabs ... check of any others and label them"
  describe('Tabs', () => {
    const tabType = (id) => document.querySelector(`section[aria-labelledby="lab-tabs"] [data-lab-tab="${id}"]`);
    const showing = (id) => tabType(id).querySelector('[data-lab-showing]').textContent;

    it('numbers every row of tabs, between the buttons and the loading, each with where it’s used', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      expect(document.getElementById('lab-tabs').textContent).toBe('Tabs');
      const types = [...document.querySelectorAll('section[aria-labelledby="lab-tabs"] [data-lab-tab]')];
      expect(types.map((el) => el.getAttribute('data-lab-tab'))).toEqual(TAB_TYPES.map((t) => t.id));
      // The real tabs first (the Strings panel's from Settings' redesign, 18 Dec 2026, until its
      // own, 19 Dec 2026), then Settings' list and Life's One Shots' chapters
      expect(TAB_TYPES[0].usedOn[0]).toContain('Nowhere on the site just now');
      expect(TAB_TYPES[1].usedOn[0]).toContain('Settings');
      expect(TAB_TYPES[2].usedOn[0]).toContain('Life’s One Shots');
      types.forEach((el, i) => {
        expect(el.querySelector('h3').textContent).toBe(`${i + 1}. ${TAB_TYPES[i].name}`);
        expect(el.textContent).toContain(TAB_TYPES[i].about);
        expect([...el.querySelectorAll('[data-lab-used-on] li')].map((li) => li.textContent)).toEqual(TAB_TYPES[i].usedOn);
      });
    });

    it('draws the real rows of tabs as tabs, which a press or the arrow keys change', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      for (const type of TAB_TYPES) {
        const tabs = [...tabType(type.id).querySelectorAll('[role="tab"]')];
        expect(tabs.length > 0).toBe(type.tabs);
      }
      // The site's own PanelTabs, with the Strings panel's two of until 19 Dec 2026: the chosen one burgundy
      const strings = tabType('panel');
      const [visited, planned] = strings.querySelectorAll('[role="tab"]');
      expect([visited.textContent, planned.textContent]).toEqual(['Visited', 'Planned']);
      expect(strings.querySelector('[role="tablist"]').hasAttribute('data-panel-tabs')).toBe(true);
      expect(visited.getAttribute('data-panel-tab')).toBe('chosen');
      expect(visited.querySelector('[data-tab-paper]').className).toContain('bg-(--atlas-red-top)');
      expect(planned.querySelector('[data-tab-paper]').className).toContain('paper-aged-side');
      fireEvent.click(planned);
      expect(planned.getAttribute('aria-selected')).toBe('true');
      expect(visited.getAttribute('aria-selected')).toBe('false');
      expect(strings.querySelector('[role="tabpanel"]').getAttribute('aria-labelledby')).toBe(planned.id);
      expect(showing('panel')).toContain('Planned');

      // Settings' list (18 Dec 2026, the user's redesign), drawn by the site's own SettingsNav
      const parts = [...tabType('settingsSide').querySelectorAll('[data-settings-nav] button')];
      expect(parts.map((b) => b.textContent)).toEqual([
        'Map style',
        'Visited places',
        'Custom design',
        'Map overlays',
        'Map details',
        'Preferences',
        'This map',
        'Plan',
        'Import and download',
      ]);
      expect(parts[0].getAttribute('aria-current')).toBe('true');
      fireEvent.click(parts[7]);
      expect(parts[7].getAttribute('aria-current')).toBe('true');
      expect(parts[0].hasAttribute('aria-current')).toBe(false);
      expect(showing('settingsSide')).toBe('Showing: Plan');

      // Life's One Shots' chapters (17 Dec 2026, the user's redesign; its lists' tabs until then),
      // drawn by the site's own OneShotChapters: a press shows another
      const chapters = [...tabType('lists').querySelectorAll('[data-one-shot-chapters] button')];
      expect(chapters.map((b) => b.textContent)).toEqual(['On safari', 'Asia', 'The Americas', 'Australia and New Zealand', 'The cold north and south', 'In the ocean', 'Birds']);
      expect(chapters[0].getAttribute('aria-current')).toBe('true');
      fireEvent.click(chapters[6]);
      expect(chapters[6].getAttribute('aria-current')).toBe('true');
      expect(chapters[0].hasAttribute('aria-current')).toBe(false);
      expect(showing('lists')).toContain('Birds');
    });

    it('draws the buttons that work like tabs, one pressed at a time', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      const pressed = (id) => [...tabType(id).querySelectorAll('[aria-pressed="true"]')].map((b) => b.textContent);
      const press = (id, words) => fireEvent.click([...tabType(id).querySelectorAll('button')].find((b) => b.textContent.includes(words)));

      // A country's trip albums (the photo album's views until 17 Dec 2026, now a dropdown)
      expect(pressed('album')).toEqual(['Every photo (12)']);
      press('album', 'Italian summer');
      expect(pressed('album')).toEqual(['Italian summer (7)']);
      expect(showing('album')).toBe('Showing: Italian summer (7)');

      // The photo album's list down its side: a year open to its months, the one showing burgundy
      const side = [...tabType('albumSide').querySelectorAll('[data-album-sidebar] button')];
      expect(side.map((b) => b.textContent)).toEqual(['202418 photos', 'February', 'January', '202342 photos', '20199 photos']);
      expect(side[1].getAttribute('aria-current')).toBe('true');
      expect(side[0].getAttribute('aria-expanded')).toBe('true');
      fireEvent.click(side[3]);
      expect(side[3].getAttribute('aria-current')).toBe('true');
      expect(side[1].hasAttribute('aria-current')).toBe(false);
      expect(showing('albumSide')).toBe('Showing: 2023');

      // The postcard's: a lock on the two a free plan can't use
      expect(tabType('postcard').querySelectorAll('button svg')).toHaveLength(2);
      press('postcard', 'Wilderness');
      expect(pressed('postcard')).toEqual(['Wilderness(4)']);
      expect(tabType('postcard').querySelector('[aria-pressed="true"]').className).toContain(PHOTO_TAB_ON);

      expect(pressed('owner')).toEqual(['Everyone']);
      press('owner', 'Alex');
      expect(pressed('owner')).toEqual(['Alex']);

      // The bucket list's straight on the page's ground, in its words' colour (light mode or dark)
      const bucket = tabType('bucket').querySelector('.bucket-section');
      expect(bucket.className).toContain('text-ground-ink');
      expect(pressed('bucket')).toEqual(['All (8)']);
      press('bucket', 'Completed');
      expect(tabType('bucket').querySelector('[aria-pressed="true"]').className).toBe(BUCKET_FILTER_ON);

      press('admin', 'Done');
      expect(pressed('admin')).toEqual(['Done (5)']);
      expect(tabType('admin').querySelector('[aria-pressed="true"]').className).toContain(ADMIN_FILTER_ON);

      press('period', 'All time');
      expect(pressed('period')).toEqual(['All time']);
    });

    it('draws them at a phone’s width when asked, the wide ones across the whole width otherwise', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      const ground = (id) => tabType(id).querySelector('.atlas-card, .bucket-section');
      expect(tabType('album').className).toContain('lg:col-span-2');
      expect(ground('album').className).toContain('max-w-none');
      // Life's One Shots' chapters at a panel's width
      expect(ground('lists').className).toContain('max-w-[36rem]');
      expect(ground('panel').className).toContain('max-w-[36rem]');
      fireEvent.click(document.getElementById('design-lab-phone'));
      for (const type of TAB_TYPES) expect(ground(type.id).className).toContain('max-w-[21rem]');
    });
  });

  // 17 Dec 2026, the user's wishes: "tabs just next to each other but not overlapping, the same
  // tab design we have on the close windows button of the menu on the map page", then "i just
  // want some tabs at the top all equal height", nothing round what they show
  describe('New tabs in the menu tab’s shape', () => {
    const designs = () => [...document.querySelectorAll('section[aria-labelledby="lab-side-tabs"] [data-lab-side]')];
    const side = (id) => document.querySelector(`[data-lab-side="${id}"]`);
    const lists = (el) => [...el.querySelectorAll('[role="tablist"]')];
    const tabsOf = (list) => [...list.querySelectorAll('[role="tab"]')];
    const layers = (tab) => [tab.querySelector('[data-tab-edge]'), tab.querySelector('[data-tab-paper]')];

    it('numbers every design, after the site’s tabs and before the loading, each drawn with both rows of tabs', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      expect(document.getElementById('lab-side-tabs').textContent).toBe('New tabs: the menu tab’s shape');
      expect(designs().map((el) => el.getAttribute('data-lab-side'))).toEqual(SIDE_TAB_DESIGNS.map((d) => d.id));
      designs().forEach((el, i) => {
        expect(el.querySelector('h3').textContent).toBe(`${i + 1}. ${SIDE_TAB_DESIGNS[i].name}`);
        expect(el.textContent).toContain(SIDE_TAB_DESIGNS[i].about);
        // Settings' two tabs and Life's One Shots' three, with their counts, the first chosen
        expect(lists(el).map((list) => list.getAttribute('aria-label'))).toEqual(Object.values(TAB_SAMPLE_SETS).map((set) => set.name));
        expect(lists(el).map((list) => tabsOf(list).length)).toEqual([2, 3]);
        expect(lists(el)[1].textContent).toContain('28 of 80');
        for (const list of lists(el)) expect(tabsOf(list)[0].getAttribute('aria-selected')).toBe('true');
      });
      // No folder tabs any more (17 Dec 2026, the user's wish)
      expect(document.getElementById('lab-folder-tabs')).toBeNull();
    });

    it('cuts every tab from the menu tab’s two layers, all one height in a row, nothing round what they show', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      for (const el of designs()) {
        for (const list of lists(el)) {
          const heights = new Set(tabsOf(list).map((t) => t.style.height));
          expect(heights.size).toBe(1);
          for (const tab of tabsOf(list)) {
            const [edge, paper] = layers(tab);
            expect(edge).not.toBeNull();
            expect(paper).not.toBeNull();
          }
          // The others always the menu tab's own edge and paper, on the rule in its edge colour
          for (const tab of tabsOf(list).slice(1)) {
            const [edge, paper] = layers(tab);
            expect(edge.className).toContain('bg-poster-brown');
            expect(paper.className).toContain('paper-aged-side');
            expect(edge.className).toContain('bottom-[1.5px]');
          }
          expect(list.querySelector('[data-tab-rule]').className).toContain('bg-poster-brown');
          // What the tab shows sits straight on the panel, in no box
          const panel = document.getElementById(tabsOf(list)[0].getAttribute('aria-controls'));
          expect(panel.tagName).toBe('P');
          expect(panel.parentElement.getAttribute('data-side-set')).not.toBeNull();
        }
      }
      // Settings' one line, Life's One Shots' a name and its count, both on the rule
      expect(tabsOf(lists(side('joined'))[0])[0].style.height).toBe('35.5px');
      expect(tabsOf(lists(side('joined'))[1])[0].style.height).toBe('49.5px');
    });

    it('marks the chosen one as each design says', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      const chosen = (id) => side(id).querySelector('[role="tab"][aria-selected="true"]');
      // Joined: the menu tab itself, its layers over the rule
      const [joinedEdge, joinedPaper] = layers(chosen('joined'));
      expect(joinedEdge.className).toContain('bg-poster-brown');
      expect(joinedPaper.className).toContain('paper-aged-side');
      expect(joinedEdge.className).toContain('bottom-0');
      expect(chosen('joined').className).toContain('text-atlas-gold-bright');
      // The others sit on the rule, their paper their own colour
      expect(layers(chosen('lit'))[1].className).toContain('bg-atlas-raised');
      expect(layers(chosen('lit'))[0].className).toContain('bottom-[1.5px]');
      expect(layers(chosen('gold'))[1].className).toContain('bg-atlas-gold');
      expect(chosen('gold').className).toContain('text-atlas-deep');
      expect(layers(chosen('burgundy'))[1].className).toContain('bg-(--atlas-red-top)');
      // The site's, marked (now): the sixth with the fourth's burgundy, joined over the rule
      expect(side('site').querySelector('h3').textContent).toContain('(now)');
      expect(layers(chosen('site'))[1].className).toContain('bg-(--atlas-red-top)');
      expect(layers(chosen('site'))[0].className).toContain('bottom-0');
      expect(chosen('site').className).toContain('text-atlas-cream');
      expect(lists(side('site'))[1].style.gridTemplateColumns).toBe('repeat(3, minmax(max-content, 1fr))');
      // An icon before each name in one; sharing the width in another
      for (const tab of side('icons').querySelectorAll('[role="tab"]')) expect(tab.querySelectorAll('svg')).toHaveLength(1);
      expect(side('joined').querySelectorAll('[role="tab"] svg')).toHaveLength(0);
      expect(lists(side('wide'))[0].style.gridTemplateColumns).toBe('repeat(2, minmax(max-content, 1fr))');
      expect(lists(side('joined'))[0].style.gridTemplateColumns).toBe('repeat(2, max-content) 1fr');
    });

    it('chooses with a press, the arrow keys, Home and End, the chosen one joining what it shows', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      const tabs = tabsOf(lists(side('joined'))[1]);
      fireEvent.click(tabs[1]);
      expect(tabs[1].getAttribute('aria-selected')).toBe('true');
      expect(layers(tabs[1])[0].className).toContain('bottom-0');
      expect(layers(tabs[0])[0].className).toContain('bottom-[1.5px]');
      const panel = document.getElementById(tabs[1].getAttribute('aria-controls'));
      expect(panel.textContent).toBe('Here: what “Nature’s wonders” shows.');
      expect(panel.getAttribute('aria-labelledby')).toBe(tabs[1].id);
      fireEvent.keyDown(tabs[1], { key: 'End' });
      expect(tabs[2].getAttribute('aria-selected')).toBe('true');
      expect(document.activeElement).toBe(tabs[2]);
      fireEvent.keyDown(tabs[2], { key: 'ArrowRight' });
      expect(tabs[0].getAttribute('aria-selected')).toBe('true');
      expect(tabs[0].tabIndex).toBe(0);
      expect(tabs[2].tabIndex).toBe(-1);
    });

    it('draws them at a phone’s width when asked', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      const cards = () => [...document.querySelectorAll('[data-lab-side] > .atlas-card')];
      expect(cards()).toHaveLength(SIDE_TAB_DESIGNS.length);
      // Settings' at its panel's width, Life's One Shots' across the card, as its panel is wide
      for (const card of cards()) {
        expect(card.className).toContain('max-w-none');
        expect(card.querySelector('[data-lab-set="settings"]').className).toContain('max-w-[34rem]');
        expect(card.querySelector('[data-lab-set="oneShots"]').className).not.toContain('max-w-');
      }
      fireEvent.click(document.getElementById('design-lab-phone'));
      for (const card of cards()) expect(card.className).toContain('max-w-[21rem]');
    });
  });

  // 17 Dec 2026, the user's wish: "im not happy with any of the tabs really. design some more
  // options and add them to the design page. dont delete old designs just add new ones"
  describe('More new tabs', () => {
    const designs = () => [...document.querySelectorAll('section[aria-labelledby="lab-more-tabs"] [data-lab-more]')];
    const more = (id) => document.querySelector(`[data-lab-more="${id}"]`);
    const lists = (el) => [...el.querySelectorAll('[role="tablist"]')];
    const tabsOf = (list) => [...list.querySelectorAll('[role="tab"]')];

    it('comes after the menu tab’s designs, numbered on from them, the old ones all still there', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      expect(document.getElementById('lab-more-tabs').textContent).toBe('More new tabs');
      const side = document.querySelector('section[aria-labelledby="lab-side-tabs"]');
      expect(side.nextElementSibling.nextElementSibling).toBe(document.querySelector('section[aria-labelledby="lab-more-tabs"]'));
      expect(side.querySelectorAll('[data-lab-side]')).toHaveLength(SIDE_TAB_DESIGNS.length);
      expect(designs().map((el) => el.getAttribute('data-lab-more'))).toEqual(MORE_TAB_DESIGNS.map((d) => d.id));
      designs().forEach((el, i) => {
        expect(el.querySelector('h3').textContent).toBe(`${SIDE_TAB_DESIGNS.length + i + 1}. ${MORE_TAB_DESIGNS[i].name}`);
        expect(el.textContent).toContain(MORE_TAB_DESIGNS[i].about);
      });
      expect(designs()[0].querySelector('h3').textContent).toBe('8. A gold line under the chosen one');
    });

    it('draws each with Settings’ two tabs and Life’s One Shots’ three, the first chosen, nothing round what they show', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      for (const el of designs()) {
        const id = el.getAttribute('data-lab-more');
        expect(lists(el).map((list) => list.getAttribute('aria-label')), id).toEqual(Object.values(TAB_SAMPLE_SETS).map((set) => set.name));
        expect(lists(el).map((list) => tabsOf(list).length), id).toEqual([2, 3]);
        expect(lists(el)[1].textContent, id).toContain('28 of 80');
        for (const list of lists(el)) {
          expect(tabsOf(list)[0].getAttribute('aria-selected'), id).toBe('true');
          expect(tabsOf(list)[0].getAttribute('data-more-tab'), id).toBe('chosen');
          // One grid row: every tab in it one height
          expect(list.className, id).toContain('grid-flow-col');
          const panel = document.getElementById(tabsOf(list)[0].getAttribute('aria-controls'));
          expect(panel.tagName, id).toBe('P');
          expect(panel.parentElement.getAttribute('data-more-set'), id).not.toBeNull();
          // Too wide for its card, the row scrolls inside it
          expect(list.parentElement.className, id).toContain('overflow-x-auto');
        }
      }
    });

    it('draws each design its own way', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      const chosen = (id) => more(id).querySelector('[role="tab"][aria-selected="true"]');
      expect(chosen('underline').querySelector('[data-more-mark]').className).toContain('bg-atlas-gold-bright');
      expect(chosen('segmented').className).toContain('from-atlas-gold-bright');
      expect(lists(more('segmented'))[0].className).toContain('rounded-full');
      expect(chosen('tickets').className).toContain('lab-ticket-tab');
      expect(chosen('tickets').className).toContain('bg-(--atlas-red-top)');
      expect(chosen('tags').querySelector('[data-tab-paper]').className).toContain('bg-atlas-paper');
      expect(chosen('stamps').className).toContain('-rotate-2');
      expect(chosen('ribbon').querySelector('[data-tab-paper]').style.clipPath).toContain('polygon(');
      expect(more('ribbon').querySelectorAll('[role="tab"] [data-tab-paper]')).toHaveLength(2);
      expect(chosen('rounded').querySelector('[data-tab-edge]').style.clipPath).toMatch(/^shape\(/);
      for (const tab of more('tiles').querySelectorAll('[role="tab"]')) expect(tab.querySelectorAll('svg')).toHaveLength(1);
      expect(chosen('flight').querySelector('[data-more-mark] svg')).not.toBeNull();
      expect(lists(more('flight'))[1].querySelector('[data-more-rule]').style.left).toBe(`${50 / 3}%`);
      expect(chosen('brass').className).toContain('from-atlas-gold-bright');
      expect(chosen('topEdge').className).toContain('border-t-atlas-gold-bright');
      expect(chosen('postage').className).toContain('lab-postage-tab');
      expect(chosen('postage').className).toContain('bg-atlas-paper');
    });

    it('chooses with a press, the arrow keys round the ends, Home and End', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      for (const id of ['underline', 'postage']) {
        const tabs = tabsOf(lists(more(id))[1]);
        fireEvent.click(tabs[1]);
        expect(tabs[1].getAttribute('aria-selected')).toBe('true');
        expect(tabs[0].getAttribute('data-more-tab')).toBe('');
        const panel = document.getElementById(tabs[1].getAttribute('aria-controls'));
        expect(panel.textContent).toBe('Here: what “Nature’s wonders” shows.');
        expect(panel.getAttribute('aria-labelledby')).toBe(tabs[1].id);
        fireEvent.keyDown(tabs[1], { key: 'End' });
        expect(document.activeElement).toBe(tabs[2]);
        fireEvent.keyDown(tabs[2], { key: 'ArrowRight' });
        expect(tabs[0].getAttribute('aria-selected')).toBe('true');
        expect(tabs[0].tabIndex).toBe(0);
        fireEvent.keyDown(tabs[0], { key: 'ArrowLeft' });
        expect(tabs[2].getAttribute('aria-selected')).toBe('true');
        fireEvent.keyDown(tabs[2], { key: 'Home' });
        expect(tabs[0].getAttribute('aria-selected')).toBe('true');
      }
    });

    it('draws them at a phone’s width when asked', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      const cards = () => [...document.querySelectorAll('[data-lab-more] > .atlas-card')];
      expect(cards()).toHaveLength(MORE_TAB_DESIGNS.length);
      for (const card of cards()) expect(card.className).toContain('max-w-none');
      fireEvent.click(document.getElementById('design-lab-phone'));
      for (const card of cards()) expect(card.className).toContain('max-w-[21rem]');
    });
  });

  // 16 Dec 2026, the user's wish: "a new section to the bottom of that page for all our types of
  // loading bars ... all just running on a endless loop ... and a list of where each type is used"
  describe('Loading', () => {
    const loader = (id) => document.querySelector(`section[aria-labelledby="lab-loaders"] [data-lab-loader="${id}"]`);

    it('numbers every loading look, after the buttons, each with where it’s used', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      const sections = [...document.querySelectorAll('main section[aria-labelledby^="lab-"]')].map((s) => s.getAttribute('aria-labelledby'));
      expect(sections).toEqual(['lab-albums', 'lab-actions', 'lab-tabs', 'lab-side-tabs', 'lab-more-tabs', 'lab-loaders', 'lab-cards']);
      const loaders = [...document.querySelectorAll('section[aria-labelledby="lab-loaders"] [data-lab-loader]')];
      expect(loaders.map((el) => el.getAttribute('data-lab-loader'))).toEqual(LOADER_TYPES.map((t) => t.id));
      loaders.forEach((el, i) => {
        expect(el.querySelector('h3').textContent).toBe(`${i + 1}. ${LOADER_TYPES[i].name}`);
        const used = [...el.querySelectorAll('[data-lab-used-on] li')].map((li) => li.textContent);
        expect(used.length).toBeGreaterThan(0);
        expect(used).toEqual(LOADER_TYPES[i].usedOn);
      });
      // The map's screen has no h1 of its own (the overlay's), so the page keeps one
      expect(headings().filter((h) => h === 'Design lab')).toHaveLength(1);
      expect(document.querySelectorAll('h1')).toHaveLength(1);
    });

    it('draws each with the site’s own component', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      expect(loader('map').querySelector('[data-loading-bar]')).not.toBeNull();
      expect(loader('map').querySelector('[data-loading-stamps]')).not.toBeNull();
      expect(loader('album').querySelector('[data-panel-busy] [data-busy-ring]')).not.toBeNull();
      expect([...loader('spinner').querySelectorAll('[data-lab-spinner]')].map((el) => el.getAttribute('data-lab-spinner'))).toEqual(['xs', 'sm', 'md', 'lg']);
      // Never two loading screens in one container (16 Dec 2026, the user's wish)
      for (const key of ['album', 'passport']) expect(loader('album').querySelectorAll(`[data-lab-sample="${key}"] [data-panel-busy]`)).toHaveLength(1);
      expect(loader('album').querySelector('[data-lab-sample="passport"] [data-shape="passport"]')).not.toBeNull();
      // Each in its own gold-edged card, the passport's as the album's
      for (const key of ['album', 'passport']) expect(loader('album').querySelectorAll(`[data-lab-sample="${key}"] .atlas-card`)).toHaveLength(1);
      expect(loader('album').querySelector('[data-lab-sample="passport"] [data-passport-loading]')).not.toBeNull();
      // A panel still downloading: one with its own icon, one with the camera, each its own card
      const fallbacks = [...loader('panelFallback').querySelectorAll('[data-panel-loading]')];
      expect(fallbacks.map((el) => el.getAttribute('data-panel-loading'))).toEqual(['stats', '']);
      for (const el of fallbacks) expect(el.querySelectorAll('[data-panel-busy] [data-busy-ring]')).toHaveLength(1);
      expect(loader('saving').querySelector('[data-saving]')).not.toBeNull();
      expect(loader('upload').textContent).toContain('IMG_2041.jpg');
      expect(loader('zip').querySelector('progress')).not.toBeNull();
      expect(loader('video').querySelector('[role="progressbar"][aria-label="Making the video"]')).not.toBeNull();
      expect(loader('picture').querySelector('[data-lab-picture]').className).toContain(PICTURE_LOADING_CLASS);
      expect(loader('picture').querySelector('[data-picture-loading] [data-busy-ring]')).not.toBeNull();
    });

    it('keeps them running: the bars fill and start again, and the map’s screen plays a load and starts again', () => {
      vi.useFakeTimers();
      try {
        renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
        const video = () => Number(loader('video').querySelector('[role="progressbar"]').getAttribute('aria-valuenow'));
        const mapBar = () => Number(loader('map').querySelector('[role="progressbar"]').getAttribute('aria-valuenow'));
        const zip = () => Number(loader('zip').querySelector('progress').getAttribute('value'));

        act(() => vi.advanceTimersByTime(BAR_MS / 2));
        expect(video()).toBe(50);
        expect(zip()).toBeGreaterThan(0);
        act(() => vi.advanceTimersByTime(BAR_MS / 2 + 500));
        expect(video()).toBe(100);
        // Then it starts again
        act(() => vi.advanceTimersByTime(1000));
        expect(video()).toBeLessThan(20);

        // The map's jobs are all in before the load starts again…
        act(() => vi.advanceTimersByTime(LOAD_MS - 2000 - BAR_MS - 1500));
        expect(mapBar()).toBe(100);
        expect(loader('map').querySelector('[data-lab-map-loading]').getAttribute('data-lab-map-loading')).toBe('0');
        // …then a new load starts from an empty bar
        act(() => vi.advanceTimersByTime(2500));
        expect(loader('map').querySelector('[data-lab-map-loading]').getAttribute('data-lab-map-loading')).toBe('1');
        expect(mapBar()).toBeLessThan(20);
      } finally {
        vi.useRealTimers();
      }
    });
  });

  // 16 Dec 2026, the user's wish: "add all those design options to a new section"
  describe('The bucket list’s numbers card', () => {
    const cards = () => [...document.querySelectorAll('section[aria-labelledby="lab-cards"] [data-lab-card]')];

    it('numbers every design, last on the page, each on the page’s ground with a sample list', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      expect(document.getElementById('lab-cards').textContent).toBe('The bucket list’s numbers card');
      expect(cards().map((el) => el.getAttribute('data-lab-card'))).toEqual(CARD_OPTIONS.map((option) => option.id));
      cards().forEach((el, i) => {
        expect(el.querySelector('h3').textContent).toBe(`${i + 1}. ${CARD_OPTIONS[i].name}`);
        expect(el.textContent).toContain(CARD_OPTIONS[i].about);
        const ground = el.querySelector('[data-lab-card-ground]');
        // 8 things, 2 ticked off, and the buttons of someone who writes the list
        const numbers = within(ground).getByRole('list', { name: 'The list in numbers' });
        for (const count of ['8', '2', '6']) expect(numbers.textContent).toContain(count);
        expect(within(ground).getByRole('button', { name: 'Add an experience' })).toBeTruthy();
        expect(within(ground).getByRole('link', { name: 'View on map' }).getAttribute('href')).toBe('/map');
      });
      expect(cards()[0].querySelector('[data-bucket-journey]')).not.toBeNull();
    });

    it('keeps the cards as wide as on the bucket list page, the other sections as before', () => {
      renderPage(<DesignLabPage />, { path: DEV_DESIGN_LAB_PAGE_URL });
      expect(onlyMain().main.className).toContain('max-w-[104rem]');
      for (const id of ['lab-albums', 'lab-actions', 'lab-tabs', 'lab-side-tabs', 'lab-more-tabs', 'lab-loaders']) expect(document.querySelector(`section[aria-labelledby="${id}"]`).className).toContain('max-w-6xl');
      expect(document.querySelector('section[aria-labelledby="lab-cards"]').className).not.toContain('max-w-6xl');
      // "As wide as a phone" leaves them be: their layout follows the window's width
      fireEvent.click(document.getElementById('design-lab-phone'));
      expect(document.querySelector('[data-lab-card-ground]').className).not.toContain('max-w-[21rem]');
    });
  });
});
