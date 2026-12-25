import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import CelebrationDialog from '@/components/map/celebration/CelebrationDialog';
import { medalUrl } from '@/utils/achievements/medalArt';
import { LandmarkMarksContext } from '@/hooks/useLandmarkMarks';
import { SplitUkProvider } from '@/hooks/useSplitUk';
import { CELEBRATION_TIMING, burstStars } from '@/utils/map/celebrations';
import { modelsForPlace } from '@/utils/map/celebrationModels';
import { withProviders } from '../helpers';

// The landmarks the session has (useLandmarks: every one, or a place's)
const LANDMARKS = [
  { id: 'lm-eiffel', name: 'Eiffel Tower', slug: 'eiffel-tower', countryCode: 'FR', isUnesco: false, wikidataId: 'Q243' },
  { id: 'lm-louvre', name: 'Louvre', slug: 'louvre', countryCode: 'FR', isUnesco: false, wikidataId: 'Q19675' },
  { id: 'lm-chartres', name: 'Chartres Cathedral', slug: 'chartres-cathedral', countryCode: 'FR', isUnesco: true, wikidataId: 'Q1' },
  { id: 'lm-big-ben', name: 'Big Ben', slug: 'big-ben', countryCode: 'GB', nation: 'XE', isUnesco: true, wikidataId: 'Q41225' },
];
vi.mock('@/hooks/useLandmarks', () => ({
  default: vi.fn((code, { enabled = true } = {}) => ({
    landmarks: !enabled ? [] : code ? LANDMARKS.filter((l) => l.countryCode === code || l.nation === code) : LANDMARKS,
    loading: false,
    error: null,
  })),
}));
// Life's One Shots' photo credits (generated): none, so an item shows its binoculars
vi.mock('@/hooks/useOneShotPhotos', () => ({ default: () => null }));
// The landmark photos' credits (generated): Chartres has one
vi.mock('@/hooks/useLandmarkPhotos', () => ({
  default: () => ({
    LICENCES: [['CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0']],
    LANDMARK_PHOTOS: { 'chartres-cathedral': [480, 360, 'A. Photographer', 0, 'Chartres 1.jpg'] },
  }),
}));

const open = (celebration, { ticked = [], stamped = [], splitUk = false } = {}) => {
  const onClose = vi.fn();
  const marks = { stamped: new Set(stamped), ticked: new Set(ticked), onToggle: null, onPhotoStamped: null };
  const result = render(
    withProviders(
      <SplitUkProvider value={splitUk}>
        <LandmarkMarksContext.Provider value={marks}>
          <CelebrationDialog celebration={celebration} passportHref='/maps/map-1/passport' onClose={onClose} />
        </LandmarkMarksContext.Provider>
      </SplitUkProvider>,
    ),
  );
  const dialog = screen.getByRole('dialog');
  return { ...result, dialog, onClose };
};

const tick = (landmarkId, extra = {}) => ({ kind: 'landmark', landmarkId, stampedOn: '2026-11-24', photoUrl: null, newPlace: null, ...extra });

// The pass's facts, each as [its key, its label, its value]
const factsOf = (dialog) =>
  [...dialog.querySelectorAll('[data-celebration-fact]')].map((box) => [
    box.getAttribute('data-celebration-fact'),
    box.querySelector('dt').textContent,
    box.querySelector('dd').textContent,
  ]);

describe('CelebrationDialog', () => {
  beforeEach(() => vi.clearAllMocks());

  describe('a landmark', () => {
    it('is named by the landmark, says it’s stamped and how the country stands', () => {
      const { dialog } = open(tick('lm-eiffel', { newPlace: 'FR' }), { ticked: ['lm-louvre'] });
      expect(dialog.getAttribute('aria-modal')).toBe('true');
      expect(dialog.getAttribute('data-celebration')).toBe('landmark');
      expect(screen.getByRole('heading', { level: 2, name: 'Eiffel Tower' })).toBeTruthy();
      expect(dialog.textContent).toContain('Been here!');
      const text = document.getElementById(dialog.getAttribute('aria-describedby'));
      expect(text.textContent).toBe('Stamped in your passport. France is on your map now, with its own page.');
      // Itself and the Louvre, ticked before
      expect(dialog.querySelector('[data-celebration-progress]').textContent).toBe('2 of 3');
    });

    // 22 Dec 2026, the user's pick from the design lab: a boarding pass
    it('prints its facts as a boarding pass: where, when it was stamped, the landmarks and its page', () => {
      const { dialog } = open(tick('lm-eiffel'));
      expect(dialog.querySelector('[data-celebration-label]').textContent).toBe('Boarding pass · Arrived');
      expect(dialog.querySelector('[data-celebration-kicker]').textContent).toBe('Been here!');
      expect(factsOf(dialog)).toEqual([
        ['destination', 'Destination', 'France · FR'],
        ['stamped', 'Stamped', '24 Nov 2026'],
        ['landmarks', 'Landmarks', '1 of 3'],
        ['passport', 'Passport', 'France’s page'],
      ]);
      expect(document.getElementById(dialog.getAttribute('aria-describedby')).textContent).toBe('Stamped in your passport, on France’s page.');
    });

    it('shows its model, and the passport’s own stamp for a tick: “Been here” in its frame, dated today', () => {
      const { dialog } = open(tick('lm-eiffel'));
      expect(dialog.querySelector('[data-celebration-model]').getAttribute('data-celebration-model')).toBe('eiffel-tower');
      const stamp = dialog.querySelector('[data-celebration-stamp]');
      expect(stamp.querySelector('[data-stamp-been-here]')).not.toBeNull();
      expect(stamp.textContent).toContain('EIFFEL TOWER');
      expect(stamp.textContent).toContain('24 NOV 2026');
      // Decorative: the words say it all
      expect(stamp.getAttribute('aria-hidden')).toBe('true');
      expect(dialog.querySelector('[data-celebration-stars]').getAttribute('aria-hidden')).toBe('true');
    });

    it('shows the model whose card the tick was on (a country’s own map), not the landmark’s own', () => {
      const { dialog } = open(tick('lm-eiffel', { modelId: 'arc-de-triomphe' }));
      expect(dialog.querySelector('[data-celebration-model]').getAttribute('data-celebration-model')).toBe('arc-de-triomphe');
      // Still the landmark's celebration: its name and stamp
      expect(screen.getByRole('heading', { level: 2, name: 'Eiffel Tower' })).toBeTruthy();
    });

    it('shows the landmark’s own model when the card’s model isn’t known', () => {
      const { dialog } = open(tick('lm-eiffel', { modelId: 'no-such-model' }));
      expect(dialog.querySelector('[data-celebration-model]').getAttribute('data-celebration-model')).toBe('eiffel-tower');
    });

    it('shows the map’s own photo where there’s no model, in the stamp too', () => {
      const { dialog } = open(tick('lm-louvre', { photoUrl: 'https://photos.example/p1.webp', stampedOn: '2019-05-02' }));
      expect(dialog.querySelector('[data-celebration-model]')).toBeNull();
      expect(dialog.querySelector('figure img').getAttribute('src')).toBe('https://photos.example/p1.webp');
      const stamp = dialog.querySelector('[data-celebration-stamp]');
      expect(stamp.querySelector('image').getAttribute('href')).toBe('https://photos.example/p1.webp');
      expect(stamp.querySelector('[data-stamp-been-here]')).toBeNull();
      expect(stamp.textContent).toContain('2 MAY 2019');
    });

    it('else the landmark’s photo from Wikimedia Commons, with the credit its licence asks for', () => {
      const { dialog } = open(tick('lm-chartres'));
      const links = [...dialog.querySelectorAll('figcaption a')];
      expect(links.map((a) => a.textContent)).toEqual(['A. Photographer (opens in a new tab)', 'CC BY-SA 4.0 (opens in a new tab)']);
      expect(links[0].getAttribute('href')).toBe('https://commons.wikimedia.org/wiki/File:Chartres_1.jpg');
    });

    it('counts a UK landmark in its nation on a map that splits the UK', () => {
      const { dialog } = open(tick('lm-big-ben'), { splitUk: true });
      expect(dialog.querySelector('[data-celebration-progress]').textContent).toBe('1 of 1');
      // A nation's code is the map's own: never printed
      expect(factsOf(dialog)[0]).toEqual(['destination', 'Destination', 'England']);
      expect(factsOf(dialog)[3]).toEqual(['passport', 'Passport', 'England’s page']);
    });
  });

  describe('a country', () => {
    const visit = (extra = {}) => ({ kind: 'country', code: 'FR', status: 'VISITED', firstVisitedOn: null, ...extra });

    // 24 Nov 2026, the user's wishes: "You visited France!", and the words name it
    it('says you visited it, with its page, entry stamp and landmarks to collect', () => {
      const { dialog } = open(visit());
      expect(dialog.getAttribute('data-celebration')).toBe('country');
      expect(screen.getByRole('heading', { level: 2, name: 'You visited France!' })).toBeTruthy();
      expect(dialog.textContent).not.toContain('Visited!');
      // The heading says it all: nothing over it
      expect(dialog.querySelector('[data-celebration-kicker]')).toBeNull();
      const text = document.getElementById(dialog.getAttribute('aria-describedby'));
      expect(text.textContent).toBe('Its own page is in your passport now, with its entry stamp.');
      const stamp = dialog.querySelector('[data-celebration-stamp]');
      expect(stamp.textContent).toContain('ADMITTED');
      expect(stamp.textContent).toContain('DATE NOT KNOWN');
      // Undated: the pass says so, to fill in on its ticket
      expect(factsOf(dialog)).toEqual([
        ['destination', 'Destination', 'France · FR'],
        ['first', 'First went', 'Not dated yet'],
        ['landmarks', 'Landmarks', '0 of 3'],
        ['passport', 'Passport', 'A page of its own'],
      ]);
      expect(dialog.querySelector('[data-celebration-progress]').getAttribute('data-celebration-progress')).toBe('0');
    });

    it('draws its outline, in its own colour, above its models, the tallest first', () => {
      const { dialog } = open(visit());
      const outline = dialog.querySelector('[data-celebration-outline="FR"]');
      expect(outline.tagName.toLowerCase()).toBe('svg');
      // As the map draws it: its pastel (France's is the first), and its code for a map design's colour
      expect(outline.querySelector('g[data-code="FR"]').getAttribute('class')).toContain('fill-map-visit-1');
      expect(outline.querySelectorAll('path').length).toBeGreaterThan(0);
      expect(dialog.querySelector('[data-celebration-poster]')).toBeNull();
      // The outline comes first, the models under it
      const models = [...dialog.querySelectorAll('[data-celebration-model]')];
      expect(models.map((img) => img.getAttribute('data-celebration-model'))).toHaveLength(3);
      // The tallest first: whichever of France's models stands tallest (renders change heights)
      expect(models.map((img) => img.getAttribute('data-celebration-model'))).toEqual(modelsForPlace('FR').map((model) => model.id));
      expect(outline.compareDocumentPosition(models[0]) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    });

    it('says you lived in it, with a residence stamp dated with the first visit', () => {
      const { dialog } = open(visit({ status: 'LIVED', firstVisitedOn: '2016-08-01' }), { ticked: ['lm-louvre'] });
      expect(screen.getByRole('heading', { level: 2, name: 'You lived in France!' })).toBeTruthy();
      const text = document.getElementById(dialog.getAttribute('aria-describedby'));
      expect(text.textContent).toBe('Its own page is in your passport now, with its residence stamp.');
      const stamp = dialog.querySelector('[data-celebration-stamp]');
      expect(stamp.textContent).toContain('RESIDENT');
      expect(stamp.textContent).toContain('1 AUG 2016');
      expect(factsOf(dialog).slice(1, 3)).toEqual([
        ['first', 'First went', '1 Aug 2016'],
        ['landmarks', 'Landmarks', '1 of 3'],
      ]);
    });

    it('gives a place with no outline its placeholder card, popping up as the plane lands, over its model', () => {
      const { dialog } = open(visit({ code: 'XN' }));
      expect(screen.getByRole('heading', { level: 2, name: 'You visited the North Pole!' })).toBeTruthy();
      expect(dialog.querySelector('[data-celebration-outline]')).toBeNull();
      // No plain outline waiting for the plane: the card pops up once it has landed
      expect(dialog.querySelector('[data-celebration-outline-pale]')).toBeNull();
      const poster = dialog.querySelector('[data-celebration-poster]');
      expect(poster).not.toBeNull();
      expect(poster.parentElement.className).toContain('celebration-pop-late');
      // Its model (the North Pole's own, since 24 Dec 2026)
      expect([...dialog.querySelectorAll('[data-celebration-model]')].map((img) => img.getAttribute('data-celebration-model'))).toEqual(modelsForPlace('XN').map((model) => model.id));
      expect(dialog.querySelector('[data-celebration-progress]')).toBeNull();
      // No landmarks to count, and no code of the map's own printed: its page takes a row alone
      expect(factsOf(dialog).map(([key, , value]) => [key, value])).toEqual([
        ['destination', 'North Pole'],
        ['first', 'Not dated yet'],
        ['passport', 'A page of its own'],
      ]);
      expect(dialog.querySelector('[data-celebration-fact="passport"]').className).toContain('col-span-2');
      expect(dialog.querySelector('[data-celebration-fact="first"]').className).not.toContain('col-span-2');
    });
  });

  // Life's One Shots (24 Nov 2026): no passport stamp yet (the user: nothing in the passport)
  describe('a One Shot', () => {
    const shot = (extra = {}) => ({ kind: 'oneShot', itemKey: 'northern-lights', seenOn: '2023-02-14', datePrecision: 'DAY', countryCode: 'NO', photoUrl: null, ...extra });

    it('is named by the item, says it’s ticked and how far along its list is', () => {
      const { dialog } = open(shot());
      expect(dialog.getAttribute('data-celebration')).toBe('oneShot');
      expect(screen.getByRole('heading', { level: 2, name: 'Northern lights' })).toBeTruthy();
      expect(dialog.textContent).toContain('Seen it!');
      // When and where (20 Dec 2026, the user's wish: its card "doesnt look great"), as the pass's
      // facts since 22 Dec 2026
      const text = document.getElementById(dialog.getAttribute('aria-describedby'));
      expect(text.textContent).toBe('Ticked in Life’s One Shots.');
      expect(factsOf(dialog)).toEqual([
        ['when', 'Seen', '14 Feb 2023'],
        ['where', 'Where', 'Norway'],
        ['list', 'Nature’s wonders', '1 of 32 wonders ticked'],
      ]);
      expect(dialog.querySelector('[data-celebration-progress]').getAttribute('data-celebration-progress')).toBe('1');
      // Nothing of the passport's
      expect(dialog.querySelector('[data-celebration-stamp]')).toBeNull();
      expect(dialog.textContent).not.toMatch(/passport/i);
    });

    // 20 Dec 2026, the user's wish: a ticket, what it's from printed over its name, a gold rubber
    // stamp of its own, and how far along its list is as a bar under a dashed tear line
    it('is a ticket: its list printed with the close stamp, its own gold stamp, and a gold bar for its list', () => {
      const { dialog } = open(shot());
      const list = dialog.querySelector('[data-celebration-list]');
      expect(list.textContent).toBe('Life’s One Shots · Nature’s wonders');
      // The close stamp on the list's row
      expect(list.parentElement.querySelector('button').getAttribute('aria-label')).toBe('Close');
      expect(dialog.querySelectorAll('button[aria-label="Close"]')).toHaveLength(1);
      const stamp = dialog.querySelector('[data-celebration-one-shot-stamp]');
      expect(stamp.getAttribute('aria-hidden')).toBe('true');
      const svg = stamp.querySelector('[data-one-shot-stamp="WONDERS"]');
      expect([...svg.querySelectorAll('textPath')].map((t) => t.textContent)).toEqual(['LIFE’S ONE SHOTS', 'NATURE’S WONDERS']);
      expect(svg.querySelector('mask text').textContent).toBe('SEEN IT');
      const tally = dialog.querySelector('[data-celebration-tally]');
      expect(tally.className).toContain('border-dashed');
      const bar = tally.querySelector('[data-celebration-bar]');
      expect(bar.getAttribute('aria-hidden')).toBe('true');
      expect(bar.firstElementChild.style.width).toBe('3%');
    });

    it('prints no date or place it wasn’t given, and a journey’s stamp says “Done it”', () => {
      const { dialog, unmount } = open(shot({ itemKey: 'trans-siberian', seenOn: null, datePrecision: null, countryCode: null }));
      expect(document.getElementById(dialog.getAttribute('aria-describedby')).textContent).toBe('Ticked in Life’s One Shots.');
      expect(factsOf(dialog).map(([key]) => key)).toEqual(['list']);
      expect(dialog.querySelector('[data-one-shot-stamp="JOURNEYS"] mask text').textContent).toBe('DONE IT');
      unmount();
      // A journey's month, done
      const { dialog: month } = open(shot({ itemKey: 'trans-siberian', seenOn: '2019-07-01', datePrecision: 'MONTH', countryCode: 'RU' }));
      expect(factsOf(month).slice(0, 2)).toEqual([
        ['when', 'Done', 'July 2019'],
        ['where', 'Where', 'Russia'],
      ]);
    });

    it('says “Done it!” for a journey, and shows the map’s own photo when the tick has one', () => {
      const { dialog } = open(shot({ itemKey: 'trans-siberian', photoUrl: 'https://photos.example/p1.webp' }));
      expect(dialog.textContent).toContain('Done it!');
      expect(dialog.querySelector('img').getAttribute('src')).toBe('https://photos.example/p1.webp');
    });

    // 19 Dec 2026, the user's report: the photo "should have a white border and not be hidden by
    // the blue container, there is space for both"
    it('shows its photo as a print in a white frame, in a box tall enough for it on a phone', () => {
      const { dialog } = open(shot({ photoUrl: 'https://photos.example/p1.webp' }));
      const print = dialog.querySelector('[data-celebration-print]');
      expect(print.className).toContain('bg-photo-white');
      expect(print.className).not.toContain('bg-poster-cream');
      const box = dialog.querySelector('[data-celebration-picture]');
      expect(box.className).toMatch(/(^| )h-56( |$)/);
      expect(box.className).not.toMatch(/(^| )h-44( |$)/);
    });

    // 22 Dec 2026, a console warning: a credit link kept focus under aria-hidden. The picture is
    // decorative, so nothing in it may take focus.
    it('keeps its decorative picture out of the focus order (inert, not just aria-hidden)', () => {
      const { dialog } = open(shot({ photoUrl: 'https://photos.example/p1.webp' }));
      const box = dialog.querySelector('[data-celebration-picture]');
      expect(box.getAttribute('aria-hidden')).toBe('true');
      expect(box.hasAttribute('inert')).toBe(true);
    });
  });

  // A bucket list item ticked off (10 Dec 2026, the user's wish): its photo, how far the list
  // is and the next reward, and a picture to share ("a special share option for I completed an item")
  describe('a bucket list item', () => {
    const done = (extra = {}) => ({ kind: 'bucket', itemId: 'b1', title: 'Ride a gondola in Venice', countryCode: 'IT', photoUrl: null, progress: { items: 8, done: 3 }, ...extra });
    const openWithShare = (celebration, onShare = vi.fn()) => {
      const onClose = vi.fn();
      render(
        withProviders(
          <SplitUkProvider value={false}>
            <LandmarkMarksContext.Provider value={{ stamped: new Set(), ticked: new Set(), onToggle: null, onPhotoStamped: null }}>
              <CelebrationDialog celebration={celebration} passportHref='/maps/map-1/passport' onShare={onShare} onClose={onClose} />
            </LandmarkMarksContext.Provider>
          </SplitUkProvider>,
        ),
      );
      return { dialog: screen.getByRole('dialog'), onShare, onClose };
    };

    it('is named by the thing, says it’s ticked off, how far the list is and what’s next', () => {
      const { dialog } = open(done());
      expect(dialog.getAttribute('data-celebration')).toBe('bucket');
      expect(screen.getByRole('heading', { level: 2, name: 'Ride a gondola in Venice' })).toBeTruthy();
      expect(dialog.textContent).toContain('Ticked off!');
      const text = document.getElementById(dialog.getAttribute('aria-describedby'));
      expect(text.textContent).toBe('Ticked off your bucket list.');
      expect(dialog.querySelector('[data-celebration-label]').textContent).toBe('Boarding pass · Bucket list');
      expect(factsOf(dialog)).toEqual([
        ['where', 'Where', 'Italy'],
        ['list', 'Your bucket list', '3 of 8 done'],
      ]);
      expect(dialog.querySelector('[data-celebration-progress]').getAttribute('data-celebration-progress')).toBe('3');
      // Nothing of the passport's: its own gold "Done" stamp on the stub
      expect(dialog.querySelector('[data-celebration-stamp]')).toBeNull();
      const doneStamp = dialog.querySelector('[data-celebration-bucket-stamp]');
      expect(doneStamp.textContent).toBe('Done');
      expect(doneStamp.getAttribute('aria-hidden')).toBe('true');
      expect(dialog.querySelector('[data-celebration-stub]').contains(doneStamp)).toBe(true);
      expect(screen.queryByRole('link', { name: 'Open passport' })).toBeNull();
    });

    it('prints its landmark too, when it has one', () => {
      const { dialog } = open(done({ countryCode: 'FR', landmarkId: 'lm-eiffel' }));
      expect(factsOf(dialog).map(([key, , value]) => [key, value])).toEqual([
        ['where', 'France'],
        ['landmark', 'Eiffel Tower'],
        ['list', '3 of 8 done'],
      ]);
    });

    // 21 Dec 2026, the user's report and wish: it showed the country's three tallest models, which
    // had nothing to do with the thing ticked off. Only what's its own now, in any combination:
    // the outline of where it was done (always, the user's choice), its landmark's model, its photo
    describe('its picture: only what’s its own', () => {
      const PHOTO = 'https://photos.example/gondola.webp';
      const pictureOf = (dialog) => dialog.querySelector('[data-bucket-picture]');
      const modelsIn = (dialog) => [...dialog.querySelectorAll('[data-celebration-model]')].map((img) => img.getAttribute('data-celebration-model'));

      it('is the outline of where it was done alone, never the country’s own models', () => {
        const { dialog } = open(done({ countryCode: 'FR' }));
        expect(pictureOf(dialog).getAttribute('data-bucket-picture')).toBe('outline');
        expect(dialog.querySelector('[data-celebration-outline="FR"]')).not.toBeNull();
        // France has models of its own (a country's celebration shows three): none here
        expect(modelsIn(dialog)).toEqual([]);
        expect(dialog.querySelector('[data-celebration-print]')).toBeNull();
      });

      it('puts its landmark’s model in front of the outline, that model alone', () => {
        const { dialog } = open(done({ title: 'Kiss at the top of the Eiffel Tower', countryCode: 'FR', landmarkId: 'lm-eiffel' }));
        expect(pictureOf(dialog).getAttribute('data-bucket-picture')).toBe('outline model');
        expect(modelsIn(dialog)).toEqual(['eiffel-tower']);
        const outline = dialog.querySelector('[data-celebration-outline="FR"]');
        // In front: after the outline
        expect(outline.compareDocumentPosition(dialog.querySelector('[data-celebration-model]')) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
      });

      it('shows the outline alone when its landmark has no model yet', () => {
        const { dialog } = open(done({ countryCode: 'FR', landmarkId: 'lm-chartres' }));
        expect(pictureOf(dialog).getAttribute('data-bucket-picture')).toBe('outline');
        expect(modelsIn(dialog)).toEqual([]);
      });

      it('puts its photo as a print beside the outline', () => {
        const { dialog } = open(done({ photoUrl: PHOTO }));
        expect(pictureOf(dialog).getAttribute('data-bucket-picture')).toBe('outline photo');
        expect(dialog.querySelector('[data-celebration-outline="IT"]')).not.toBeNull();
        const print = dialog.querySelector('[data-celebration-print]');
        expect(print.className).toContain('bg-photo-white');
        expect(print.querySelector('img').getAttribute('src')).toBe(PHOTO);
        expect(modelsIn(dialog)).toEqual([]);
      });

      it('shows all three together: the outline, the photo beside it and the model in front', () => {
        const { dialog } = open(done({ countryCode: 'FR', landmarkId: 'lm-eiffel', photoUrl: PHOTO }));
        expect(pictureOf(dialog).getAttribute('data-bucket-picture')).toBe('outline model photo');
        const outline = dialog.querySelector('[data-celebration-outline="FR"]');
        const print = dialog.querySelector('[data-celebration-print]');
        const model = dialog.querySelector('[data-celebration-model]');
        expect(modelsIn(dialog)).toEqual(['eiffel-tower']);
        expect(outline.compareDocumentPosition(print) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
        expect(print.compareDocumentPosition(model) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
      });

      it('with no place, shows the model and photo it has, else the big print, else the list’s mark', () => {
        const both = open(done({ countryCode: null, landmarkId: 'lm-eiffel', photoUrl: PHOTO }));
        expect(pictureOf(both.dialog).getAttribute('data-bucket-picture')).toBe('model photo');
        expect(both.dialog.querySelector('[data-celebration-outline]')).toBeNull();
        both.unmount();
        const photo = open(done({ countryCode: null, photoUrl: PHOTO }));
        expect(pictureOf(photo.dialog).getAttribute('data-bucket-picture')).toBe('photo');
        expect(photo.dialog.querySelector('[data-celebration-picture] img').getAttribute('src')).toBe(PHOTO);
        photo.unmount();
        const nowhere = open(done({ countryCode: null }));
        expect(pictureOf(nowhere.dialog).getAttribute('data-bucket-picture')).toBe('');
        expect(nowhere.dialog.querySelector('[data-celebration-picture] svg')).toBeTruthy();
        expect(nowhere.dialog.querySelector('[data-celebration-picture] img')).toBeNull();
      });
    });

    it('shares a picture of it beside “Carry on”, only when it can', () => {
      const { onShare, onClose } = openWithShare(done());
      fireEvent.click(screen.getByRole('button', { name: 'Share a picture' }));
      expect(onShare).toHaveBeenCalledTimes(1);
      fireEvent.click(screen.getByRole('button', { name: 'Carry on' }));
      expect(onClose).toHaveBeenCalledTimes(1);
    });

    it('has no share without one to make it (a share link’s viewer)', () => {
      open(done());
      expect(screen.queryByRole('button', { name: 'Share a picture' })).toBeNull();
      expect(screen.getByRole('button', { name: 'Carry on' })).toBeTruthy();
    });
  });

  // 15 Dec 2026, the user's wish: "after completing all the items from a country to visit ... we
  // should have another animation after the first animation saying you completed a country. well
  // done. share"
  describe('a place completed', () => {
    const complete = (extra = {}) => ({ kind: 'complete', code: 'FR', total: 3, ...extra });
    const openWithShare = (celebration, onShare = vi.fn()) => {
      const onClose = vi.fn();
      render(
        withProviders(
          <SplitUkProvider value={false}>
            <LandmarkMarksContext.Provider value={{ stamped: new Set(), ticked: new Set(), onToggle: null, onPhotoStamped: null }}>
              <CelebrationDialog celebration={celebration} passportHref='/maps/map-1/passport' onShare={onShare} onClose={onClose} />
            </LandmarkMarksContext.Provider>
          </SplitUkProvider>,
        ),
      );
      return { dialog: screen.getByRole('dialog'), onShare, onClose };
    };

    it('says well done, that you completed it, and how many landmarks are stamped', () => {
      const { dialog } = open(complete());
      expect(dialog.getAttribute('data-celebration')).toBe('complete');
      expect(screen.getByRole('heading', { level: 2, name: 'You completed France!' })).toBeTruthy();
      expect(dialog.textContent).toContain('Well done!');
      const text = document.getElementById(dialog.getAttribute('aria-describedby'));
      expect(text.textContent).toBe('All 3 of its landmarks are stamped in your passport: gold for France.');
      // Its words say how many: nothing counting on as a visit's do
      expect(dialog.querySelector('[data-celebration-progress]')).toBeNull();
      expect(dialog.querySelector('[data-celebration-label]').textContent).toBe('Boarding pass · Completed');
      expect(factsOf(dialog)).toEqual([
        ['destination', 'Destination', 'France · FR'],
        ['landmarks', 'Landmarks', '3 of 3 stamped'],
      ]);
    });

    it('draws its outline above its models, bursting its own way, and its gold medal comes down in the stamp’s place', () => {
      const { dialog } = open(complete());
      expect(dialog.querySelector('[data-celebration-outline="FR"]')).not.toBeNull();
      expect(dialog.querySelectorAll('[data-celebration-model]').length).toBeGreaterThan(0);
      const medal = dialog.querySelector('[data-celebration-medal]');
      expect(medal.getAttribute('data-celebration-medal')).toBe('gold');
      expect(medal.getAttribute('aria-hidden')).toBe('true');
      // Coming down last, after the gold has filled the country (24 Dec 2026)
      expect(medal.getAttribute('class')).toContain('celebration-slam-late');
      expect(medal.style.getPropertyValue('--slam-delay')).toBe('1.3s');
      // The site's gold medal on its ribbon (19 Dec 2026)
      expect(medal.querySelector('img[data-medal-art="gold"]').getAttribute('src')).toBe(medalUrl('gold', { ribbon: true }));
      // On the pass's stub, beside its words, with no passport stamp
      expect(dialog.querySelector('[data-celebration-stub]').contains(medal)).toBe(true);
      expect(dialog.querySelector('[data-celebration-stamp]')).toBeNull();
      // Its stars aren't its visit's
      const starsOf = (seed) => burstStars(seed).map((star) => `${star.x}rem`);
      const drawn = [...dialog.querySelectorAll('[data-celebration-stars] > span')].map((star) => star.style.getPropertyValue('--star-x'));
      expect(drawn).toEqual(starsOf('complete-FR'));
      expect(drawn).not.toEqual(starsOf('FR'));
    });

    it('shares a picture beside “Carry on”, with no passport button', () => {
      const { onShare, onClose } = openWithShare(complete({ code: 'XE', total: 1 }));
      expect(screen.getByRole('heading', { level: 2, name: 'You completed England!' })).toBeTruthy();
      expect(screen.queryByRole('link', { name: 'Open passport' })).toBeNull();
      fireEvent.click(screen.getByRole('button', { name: 'Share a picture' }));
      expect(onShare).toHaveBeenCalledTimes(1);
      fireEvent.click(screen.getByRole('button', { name: 'Carry on' }));
      expect(onClose).toHaveBeenCalledTimes(1);
    });

    it('has no share without one to make it', () => {
      open(complete());
      expect(screen.queryByRole('button', { name: 'Share a picture' })).toBeNull();
      expect(screen.getByRole('button', { name: 'Carry on' })).toBeTruthy();
    });
  });

  describe('its controls', () => {
    it('opens on its close stamp, and goes to the passport or carries on', () => {
      const { dialog, onClose } = open(tick('lm-eiffel'));
      expect(document.activeElement).toBe(screen.getByRole('button', { name: 'Close' }));
      expect(screen.getByRole('link', { name: 'Open passport' }).getAttribute('href')).toBe('/maps/map-1/passport');
      fireEvent.click(screen.getByRole('button', { name: 'Carry on' }));
      expect(onClose).toHaveBeenCalledTimes(1);
      fireEvent.keyDown(document, { key: 'Escape' });
      expect(onClose).toHaveBeenCalledTimes(2);
      // A press on the dimmed page round it
      fireEvent.mouseDown(dialog.parentElement);
      expect(onClose).toHaveBeenCalledTimes(3);
      fireEvent.mouseDown(dialog);
      expect(onClose).toHaveBeenCalledTimes(3);
    });

    // 24 Nov 2026, the user's report: the stamp, waiting at 2.4× its size to come down, gave the
    // ticket a sideways scrollbar as it opened
    // 25 Nov 2026, the user's wish: "there should be no scrollbars on any of this"
    it('never scrolls its words, so the stamp coming down gives it no scrollbar either way', () => {
      const { dialog } = open(tick('lm-eiffel'));
      const body = dialog.querySelector('[data-celebration-body]');
      expect(body.getAttribute('class')).not.toMatch(/overflow-(?:[xy]-)?(?:auto|scroll)/);
      expect(body.contains(dialog.querySelector('[data-celebration-stamp]'))).toBe(true);
      // The ticket round it cuts off what passes its edge, with no bar
      expect(body.parentElement.getAttribute('class')).toContain('overflow-hidden');
    });

    // 22 Dec 2026, the user's pick from the design lab: a boarding pass, its close stamp on the
    // row printed along its top, the stamp on a stub behind a tear line with the words and buttons
    it('is a boarding pass: its label, barcode and close stamp on top, the stamp, words and buttons on its stub', () => {
      for (const celebration of [{ kind: 'country', code: 'AU', status: 'VISITED', firstVisitedOn: '2026-11-25' }, tick('lm-eiffel')]) {
        const { dialog, unmount } = open(celebration);
        const close = screen.getByRole('button', { name: 'Close' });
        const label = dialog.querySelector('[data-celebration-label]');
        expect(label.textContent).toBe('Boarding pass · Arrived');
        // One row: the label, the barcode, the close stamp
        expect(label.parentElement.contains(close)).toBe(true);
        expect(label.parentElement.querySelector('.atlas-barcode').getAttribute('aria-hidden')).toBe('true');
        // The heading in gold capitals under it, the facts in dashed boxes
        const heading = dialog.querySelector('h2');
        expect(heading.className).toContain('uppercase');
        expect(label.compareDocumentPosition(heading) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
        for (const box of dialog.querySelectorAll('[data-celebration-fact]')) expect(box.className).toContain('border-dashed');
        // The stub behind a dashed tear line, punched at both ends
        const stub = dialog.querySelector('[data-celebration-stub]');
        expect(stub.className).toContain('border-dashed');
        expect(stub.querySelectorAll(':scope > span[aria-hidden="true"].rounded-full')).toHaveLength(2);
        expect(stub.contains(dialog.querySelector('[data-celebration-stamp]'))).toBe(true);
        expect(stub.contains(document.getElementById(dialog.getAttribute('aria-describedby')))).toBe(true);
        expect(stub.contains(screen.getByRole('link', { name: 'Open passport' }))).toBe(true);
        expect(stub.contains(screen.getByRole('button', { name: 'Carry on' }))).toBe(true);
        expect(stub.contains(close)).toBe(false);
        unmount();
      }
    });

    // 21 Dec 2026, the user's wish: buttons in a group, one size of lettering
    it('gives its buttons one size, the passport’s link as “Carry on”', () => {
      open(tick('lm-eiffel'));
      const carryOn = screen.getByRole('button', { name: 'Carry on' });
      const passport = screen.getByRole('link', { name: 'Open passport' });
      const sizeOf = (el) => el.className.match(/\[--btn-size:[^\]]+\]/)[0];
      expect(sizeOf(passport)).toBe(sizeOf(carryOn));
    });

    // 24 Nov 2026, the user's report: tilted, the stamp's top corner rose past the words' edge
    it('gives the stamp room above it for its tilt, on the stub', () => {
      const { dialog } = open(tick('lm-eiffel'));
      expect(dialog.querySelector('[data-celebration-stub]').getAttribute('class').split(/\s+/)).toContain('pt-5');
    });

    // So the ticket fits a phone held sideways (its height under 500px)
    it('keeps its facts for screen readers alone on a phone held sideways', () => {
      const { dialog } = open(tick('lm-eiffel'));
      expect(dialog.querySelector('[data-celebration-facts]').className.split(/\s+/)).toContain('sideways:sr-only');
    });

    // 4 Dec 2026, the user's wishes: on a wide screen the picture stands beside the ticket, its
    // stars never behind it, both 20% bigger where the screen has room (the layout itself is
    // measured in celebration.spec.js)
    it('sets the picture beside the ticket on a wide screen, its column holding every star', () => {
      const { dialog } = open({ kind: 'country', code: 'CN', status: 'VISITED', firstVisitedOn: '2026-12-04' });
      const classes = dialog.getAttribute('class').split(/\s+/);
      expect(classes).toContain('lg:nophone:grid-cols-[30rem_24rem]');
      expect(classes).toContain('min-[70rem]:nophone:[zoom:1.2]');
      // The picture first, then the ticket
      const [picture, ticket] = dialog.children;
      expect(picture.hasAttribute('data-celebration-picture')).toBe(true);
      expect(ticket.hasAttribute('data-celebration-ticket')).toBe(true);
      // Every place's burst inside the 30rem column: no star's edge past 15rem from its middle
      const reach = Math.max(
        ...['CN', 'FR', 'XN', 'lm-eiffel', 'lm-big-ben', 'big-five', 'equator'].flatMap((seed) =>
          burstStars(seed).map((star) => Math.hypot(star.x, star.y) + star.size / 2),
        ),
      );
      expect(reach).toBeLessThanOrEqual(15);
    });

    // 24 Nov 2026, the user's wish: no box to turn them off (Settings, Help, has the switch)
    it('has no box to turn it off, a country’s or a landmark’s', () => {
      const { dialog, unmount } = open(tick('lm-eiffel'));
      expect(dialog.querySelector('input[type="checkbox"]')).toBeNull();
      expect(dialog.textContent).not.toContain('Don’t show these again');
      unmount();
      const country = open({ kind: 'country', code: 'FR', status: 'VISITED', firstVisitedOn: '2026-11-24' });
      expect(country.dialog.querySelector('input[type="checkbox"]')).toBeNull();
      expect(screen.getByRole('link', { name: 'Open passport' })).toBeTruthy();
    });
  });

  // The photo scan (22 Dec 2026, the user’s wish): a country it adds plays its celebration, with
  // no way to the passport (leaving would lose the scan) and “Skip the other N” while more wait
  describe('off the map page', () => {
    const country = { kind: 'country', code: 'FR', status: 'VISITED', firstVisitedOn: '2015-03-12' };
    const show = (props) => {
      const onClose = vi.fn();
      const onSkipRest = vi.fn();
      render(withProviders(<CelebrationDialog celebration={country} onClose={onClose} onSkipRest={onSkipRest} {...props} />));
      return { onClose, onSkipRest };
    };

    it('has no passport button without a way there', () => {
      show({ passportHref: null });
      expect(screen.queryByRole('link', { name: 'Open passport' })).toBeNull();
      expect(screen.getByRole('button', { name: 'Carry on' })).toBeTruthy();
    });

    it('offers to skip the ones waiting behind it', () => {
      const { onSkipRest, onClose } = show({ passportHref: null, waiting: 4 });
      expect(document.querySelector('[data-celebration-skip]').getAttribute('data-celebration-skip')).toBe('4');
      fireEvent.click(screen.getByRole('button', { name: 'Skip the other 4' }));
      expect(onSkipRest).toHaveBeenCalledTimes(1);
      expect(onClose).not.toHaveBeenCalled();
    });

    it('offers no skip with nothing waiting', () => {
      show({ passportHref: null, waiting: 0 });
      expect(document.querySelector('[data-celebration-skip]')).toBeNull();
    });
  });

  // 24 Dec 2026, the user's pick from the celebration lab (its 7): a country's and a landmark's
  // celebration is a landing, the plane flying in, confetti falling, the models bigger
  describe('the landing', () => {
    const visit = { kind: 'country', code: 'FR', status: 'VISITED', firstVisitedOn: null };
    const starDelays = (dialog) => [...dialog.querySelectorAll('[data-celebration-stars] > span')].map((star) => parseInt(star.style.getPropertyValue('--star-delay'), 10));

    it('lands a plane on a country, which waits in the map’s plain land colour under its own colour, spreading from where it lands', () => {
      const { dialog } = open(visit);
      const landing = dialog.querySelector('[data-celebration-landing="country"]');
      expect(landing.querySelector('[data-celebration-plane]')).not.toBeNull();
      expect(landing.querySelector('[data-celebration-flight]').getAttribute('aria-hidden')).toBe('true');
      const pale = landing.querySelector('[data-celebration-outline-pale="FR"]');
      const own = landing.querySelector('[data-celebration-outline="FR"]');
      // The plain one under its own (first in the box), with no code a map design could colour
      expect(pale.querySelector('g').getAttribute('class')).toContain('fill-map-land');
      expect(pale.querySelector('g').hasAttribute('data-code')).toBe(false);
      expect(pale.compareDocumentPosition(own) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
      expect(own.parentElement.className).toContain('celebration-flood');
      // Neither pops up on its own: the landing times them
      expect(own.getAttribute('class')).not.toContain('animate-model-pop');
    });

    it('pops a country’s models up one after another once it has landed, bigger on a wide screen, in a taller picture', () => {
      const { dialog } = open(visit);
      const row = dialog.querySelector('[data-celebration-models]');
      expect(row.className).toContain('lg:nophone:[--celebration-model:6.6]');
      expect(row.className).toContain('[--celebration-model:4.6]');
      const models = modelsForPlace('FR');
      const imgs = [...row.querySelectorAll('[data-celebration-model]')];
      expect(imgs.map((img) => img.style.height)).toEqual(models.map((model) => `calc(var(--celebration-model) * ${model.size}rem)`));
      // Their bigger pictures
      expect(imgs.map((img) => img.getAttribute('src'))).toEqual(models.map((model) => model.images[320]));
      expect(imgs.map((img) => img.parentElement.style.getPropertyValue('--pop-delay'))).toEqual(['2s', '2.15s', '2.3s']);
      expect(dialog.querySelector('[data-celebration-picture]').className).toContain('lg:nophone:h-[26rem]');
    });

    // 25 Dec 2026, the user's pick from the lab, in place of the plane ("on phones ... the
    // landmark is hidden"): a pin drops and the model springs up, held to its picture
    it('drops a pin where a landmark’s model springs up out of the ground, no plane, the model held to its taller picture', () => {
      const { dialog } = open(tick('lm-eiffel'));
      const landing = dialog.querySelector('[data-celebration-landing="landmark"]');
      expect(landing.querySelector('[data-celebration-pin]').getAttribute('class')).toContain('celebration-pin');
      expect(landing.querySelector('[data-celebration-plane]')).toBeNull();
      expect(landing.querySelector('[data-celebration-rings]').style.getPropertyValue('--ring-delay')).toBe('0.55s');
      const model = landing.querySelector('[data-celebration-model="eiffel-tower"]');
      // Springing up from its foot, in a row a set height, so it can't run under the pass
      expect(model.parentElement.className).toContain('celebration-rise');
      expect(model.parentElement.className).toContain('grid-rows-[minmax(0,1fr)]');
      expect(model.className).toContain('max-h-full');
      expect(model.className).not.toContain('animate-model-pop');
      const picture = dialog.querySelector('[data-celebration-picture]').className;
      expect(picture).toMatch(/(^| )h-72( |$)/);
      expect(picture).not.toMatch(/(^| )h-56( |$)/);
      expect(picture).toContain('lg:nophone:h-72');
    });

    it('springs a landmark’s photo up where the pin drops, the print not popping up on its own', () => {
      const { dialog } = open(tick('lm-louvre', { photoUrl: 'https://photos.example/p1.webp' }));
      const print = dialog.querySelector('[data-celebration-landing="landmark"] figure');
      expect(print.className).not.toContain('animate-model-pop');
      expect(print.parentElement.className).toContain('celebration-rise');
      expect(dialog.querySelector('[data-celebration-pin]')).not.toBeNull();
    });

    it('has the stars wait for the plane or the pin, each after its own delay; confetti falls; the pass slides in; the stamp comes down after', () => {
      for (const celebration of [visit, tick('lm-eiffel')]) {
        const { dialog, unmount } = open(celebration);
        // The plane lands at 1.6 s; the pin drops sooner, its stars from 0.75 s
        const after = celebration.kind === 'country' ? 1650 : 750;
        const own = burstStars(celebration.kind === 'country' ? 'FR' : 'lm-eiffel').map((star) => star.delay + after);
        expect(starDelays(dialog)).toEqual(own);
        expect(dialog.parentElement.querySelector('[data-celebration-confetti]').children).toHaveLength(155);
        expect(dialog.querySelector('[data-celebration-ticket]').className).toContain('celebration-pass-in');
        expect(dialog.querySelector('[data-celebration-stamp]').className).toContain('celebration-slam-late');
        unmount();
      }
    });

    // 24 Dec 2026, the user's wish: "the last 3. obviously they dont all need the plane landing,
    // but we want the same basic style"
    const seen = { kind: 'oneShot', itemKey: 'northern-lights', seenOn: '2023-02-14', datePrecision: 'DAY', countryCode: 'NO', photoUrl: 'https://photos.example/p1.webp' };
    const ticked = (extra = {}) => ({ kind: 'bucket', itemId: 'b1', title: 'Ride a gondola in Venice', countryCode: 'IT', photoUrl: null, progress: null, ...extra });
    const completed = { kind: 'complete', code: 'FR', total: 3 };

    it('times every celebration the same way by its own clock: confetti, stars and rings as the picture arrives, the pass sliding in, the stamp last', () => {
      const seeds = { country: 'FR', landmark: 'lm-eiffel', oneShot: 'northern-lights', bucket: 'b1', complete: 'complete-FR' };
      for (const celebration of [visit, tick('lm-eiffel'), seen, ticked(), completed]) {
        const { dialog, unmount } = open(celebration);
        const timing = CELEBRATION_TIMING[celebration.kind];
        expect(starDelays(dialog)).toEqual(burstStars(seeds[celebration.kind]).map((star) => star.delay + Math.round(timing.stars * 1000)));
        const confetti = [...dialog.parentElement.querySelector('[data-celebration-confetti]').children];
        expect(confetti).toHaveLength(155);
        expect(Math.min(...confetti.map((piece) => parseInt(piece.style.getPropertyValue('--confetti-delay'), 10)))).toBeGreaterThanOrEqual(Math.round(timing.confetti * 1000));
        // A One Shot has a shine across its photo instead of the rings (25 Dec 2026)
        if (celebration.kind === 'oneShot') {
          expect(dialog.querySelector('[data-celebration-rings]')).toBeNull();
          expect(dialog.querySelector('[data-celebration-glint]').style.getPropertyValue('--glint-delay')).toBe(`${timing.glint}s`);
        } else {
          expect(dialog.querySelector('[data-celebration-rings]').style.getPropertyValue('--ring-delay')).toBe(`${timing.rings}s`);
        }
        expect(dialog.querySelector('[data-celebration-ticket]').className).toContain('celebration-pass-in');
        const stamp = dialog.querySelector('[data-celebration-stub] [aria-hidden="true"][style]');
        expect(stamp.className).toContain('celebration-slam-late');
        expect(stamp.style.getPropertyValue('--slam-delay')).toBe(`${timing.stamp}s`);
        // The stamp a second after the pass starts sliding in (at 0.3 s)
        expect(timing.stamp).toBe(1.3);
        unmount();
      }
    });

    // 25 Dec 2026, the user's pick from the lab (its 9, Glint), in place of the camera's flash and
    // the rings: "the circles that expand are terrible and dont really make sense"
    it('opens a One Shot with its print dropping in and its photo developing, then a shine across it and sparkles at its corners: no flash, no rings, no plane', () => {
      const { dialog } = open(seen);
      const shot = dialog.querySelector('[data-celebration-shot]');
      expect(shot.querySelector('[data-celebration-flash]')).toBeNull();
      const print = shot.querySelector('[data-celebration-print]');
      expect(print.className).toContain('celebration-print-drop');
      expect(print.className).not.toContain('animate-model-pop');
      // The map's own photo of it, developing
      expect(print.querySelector('img').getAttribute('src')).toBe('https://photos.example/p1.webp');
      expect(print.querySelector('img').className).toContain('celebration-develop');
      expect(print.querySelector('[data-celebration-glint]').className).toContain('celebration-glint');
      expect(print.querySelectorAll('[data-celebration-sparkle]')).toHaveLength(3);
      expect(shot.querySelector('[data-celebration-rings]')).toBeNull();
      expect(dialog.querySelector('[data-celebration-plane]')).toBeNull();
      expect(dialog.querySelector('[data-celebration-one-shot-stamp]').className).toContain('celebration-slam-late');
    });

    it('opens a bucket list tick with its picture popping up part by part, then a gold tick drawn over it, no plane', () => {
      const { dialog } = open(ticked({ countryCode: 'FR', landmarkId: 'lm-eiffel', photoUrl: 'https://photos.example/gondola.webp' }));
      const ticking = dialog.querySelector('[data-celebration-ticking]');
      expect(ticking.querySelector('[data-celebration-tick]').getAttribute('class')).toContain('celebration-tick');
      expect([...ticking.querySelectorAll('[data-celebration-tick] path')].map((path) => path.getAttribute('class'))).toEqual([
        'celebration-tick-draw stroke-atlas-deep',
        'celebration-tick-draw stroke-poster-gold-light',
      ]);
      // The outline first, then the photo, then the model, none popping up on its own
      const outline = ticking.querySelector('[data-celebration-outline="FR"]');
      expect(outline.getAttribute('class')).not.toContain('animate-model-pop');
      expect(outline.parentElement.className).toContain('celebration-pop-late [--pop-delay:0.2s]');
      expect(ticking.querySelector('[data-celebration-print]').className).toContain('celebration-pop-late [--pop-delay:0.4s]');
      expect(ticking.querySelector('[data-celebration-model="eiffel-tower"]').className).toContain('celebration-pop-late [--pop-delay:0.6s]');
      expect(dialog.querySelector('[data-celebration-plane]')).toBeNull();
      expect(dialog.querySelector('[data-celebration-bucket-stamp]').className).toContain('celebration-slam-late');
    });

    it('opens a place completed with its models popping up as it fills with gold to the top, its picture as tall as a country’s, no plane', () => {
      const { dialog } = open(completed);
      const picture = dialog.querySelector('[data-celebration-complete]');
      // Its colour, and a gold one over it rising from its foot
      expect(picture.querySelector('[data-celebration-outline="FR"]').getAttribute('class')).not.toContain('animate-model-pop');
      const gold = picture.querySelector('[data-celebration-outline-gold="FR"]');
      expect(gold.querySelector('g').getAttribute('class')).toBe('fill-poster-gold-light stroke-atlas-gold');
      expect(gold.parentElement.className).toContain('celebration-gold-rise');
      // The models in turn, from its 320px pictures, as big as a visit's
      const models = [...picture.querySelectorAll('[data-celebration-models] > span')];
      expect(models.map((span) => span.style.getPropertyValue('--pop-delay'))).toEqual(['0.25s', '0.45s', '0.65s'].slice(0, models.length));
      expect(models.length).toBe(modelsForPlace('FR').length);
      for (const img of picture.querySelectorAll('[data-celebration-model]')) expect(img.style.height).toMatch(/^calc\(var\(--celebration-model\) \* [\d.]+rem\)$/);
      expect(dialog.querySelector('[data-celebration-picture]').className).toContain('lg:nophone:h-[26rem]');
      expect(picture.querySelector('[data-celebration-rings]')).not.toBeNull();
      expect(dialog.querySelector('[data-celebration-plane]')).toBeNull();
    });

    it('fills no gold for a place with no outline, its card popping up as it shows', () => {
      const { dialog } = open({ kind: 'complete', code: 'XN', total: 1 });
      expect(dialog.querySelector('[data-celebration-outline-gold]')).toBeNull();
      expect(dialog.querySelector('[data-celebration-poster]').getAttribute('class')).toContain('motion-safe:animate-model-pop');
    });
  });
});
