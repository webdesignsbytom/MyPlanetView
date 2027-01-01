import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import LandmarkDialog from '@/components/landmarks/LandmarkDialog';
import { LandmarkMarksContext } from '@/hooks/useLandmarkMarks';

// A landmark of the country ticket's list, opened (15 Dec 2026, the user's wish: "it looks uneven
// having one landmark with a checkbox and not the other 2 ... we should be able to click on the
// landmark and open a container that lets us edit it and read about it").

const BIG_BEN = { id: 'big-ben', name: 'Big Ben', landmark: 'Q10344038', aspect: 0.6, images: { 160: '/bb-160.webp', 320: '/bb-320.webp' } };
vi.mock('@/utils/map/celebrationModels', () => ({
  modelForLandmark: (landmark) => (landmark.wikidataId === 'Q10344038' ? BIG_BEN : null),
}));
// The model's words are never fetched here: the card says what the landmark's own article does
const useModelFacts = vi.hoisted(() => vi.fn());
vi.mock('@/hooks/useModelFacts', () => ({ default: useModelFacts }));
const useLandmarkFacts = vi.hoisted(() => vi.fn());
vi.mock('@/hooks/useLandmarkFacts', () => ({ default: useLandmarkFacts }));
const LANDMARK_WORDS = {
  TEXT_LICENCE: ['CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/'],
  LANDMARK_FACTS: {
    Q10344038: { article: 'Palace of Westminster', text: 'The Palace of Westminster is the meeting place of the Parliament of the United Kingdom.', built: '1016' },
    Q178124: { article: 'Surtsey', text: 'Surtsey is an uninhabited volcanic island off the southern coast of Iceland.', elevation: 155 },
  },
};
vi.mock('@/hooks/useLandmarkPhotos', () => ({
  default: () => ({
    LICENCES: [['CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/']],
    LANDMARK_PHOTOS: { surtsey: [480, 320, 'A. Photographer', 0, 'Surtsey.jpg'] },
  }),
}));

const WESTMINSTER = { id: 'lm-westminster', name: 'Westminster Palace and Abbey', slug: 'westminster-palace-and-abbey', isUnesco: true, wikidataId: 'Q10344038' };
const SURTSEY = { id: 'lm-surtsey', name: 'Surtsey', slug: 'surtsey', isUnesco: true, wikidataId: 'Q178124' };
// One with no words of its own (86 of the 1,366 have none): its article's link alone
const QUIET = { id: 'lm-quiet', name: 'Quiet Place', slug: 'quiet-place', isUnesco: false, wikidataId: 'Q999999' };

const open = ({ landmark = WESTMINSTER, countryName = 'United Kingdom', moments = [], ticked = [], stamped = [], onToggle = vi.fn().mockResolvedValue({}), beenOn = {}, onSetBeenOn = null } = {}) => {
  const onClose = vi.fn();
  const marks = { stamped: new Set(stamped), ticked: new Set(ticked), beenOn, onToggle, onSetBeenOn, onPhotoStamped: null };
  render(
    <LandmarkMarksContext.Provider value={marks}>
      <LandmarkDialog landmark={landmark} countryName={countryName} moments={moments} onClose={onClose} />
    </LandmarkMarksContext.Provider>,
  );
  return { dialog: screen.getByRole('dialog'), body: document.querySelector('[data-landmark-dialog]'), onClose, onToggle };
};

describe('LandmarkDialog', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useModelFacts.mockReturnValue(null);
    useLandmarkFacts.mockImplementation((landmark, enabled = true) => (enabled && landmark ? LANDMARK_WORDS : null));
  });

  it('is a dialog in the page’s body, named by the landmark, about it', () => {
    const { dialog, body } = open();
    expect(document.body.contains(dialog)).toBe(true);
    expect(body.getAttribute('data-landmark-dialog')).toBe('lm-westminster');
    expect(dialog.textContent).toContain('Westminster Palace and Abbey');
    expect(screen.getByRole('heading', { level: 3, name: 'Westminster Palace and Abbey' })).toBeTruthy();
  });

  // 15 Dec 2026, the user's wish: "can we not have a little infomation about the place instead of
  // just saying read on wikipedia"
  it('shows the landmark’s model with its own article’s words and facts, never the model’s', () => {
    const { body } = open();
    expect(body.querySelector('[data-landmark-picture]').getAttribute('data-landmark-picture')).toBe('model');
    expect(body.querySelector('[data-landmark-model="big-ben"]').getAttribute('src')).toBe('/bb-320.webp');
    const words = body.querySelector('[data-landmark-words]');
    expect(words.textContent).toContain('The Palace of Westminster is the meeting place of the Parliament of the United Kingdom.');
    expect(words.textContent).toContain('Text from Wikipedia’s article Palace of Westminster (opens in a new tab), CC BY-SA 4.0 (opens in a new tab)');
    expect(screen.getByText('Read more on Wikipedia').closest('a').getAttribute('href')).toBe('https://en.wikipedia.org/wiki/Palace_of_Westminster');
    // No "Part of": that's a model's row
    const facts = [...body.querySelectorAll('[data-landmark-fact]')].map((row) => row.getAttribute('data-landmark-fact'));
    expect(facts).toEqual(['Where', 'Dates from', 'World Heritage']);
    expect(body.querySelector('[data-landmark-fact="Where"]').textContent).toContain('United Kingdom');
    // Each asked for by what it's about, so only its country's words are fetched (2 Jan 2027):
    // the model's words not wanted, the landmark's wanted
    expect(useModelFacts).toHaveBeenCalledWith(expect.objectContaining({ id: 'big-ben' }), false);
    expect(useLandmarkFacts).toHaveBeenCalledWith(expect.objectContaining({ id: 'lm-westminster' }), true);
  });

  it('shows a landmark with no model as its photo from Wikimedia Commons, credited, with its own words', () => {
    const { body } = open({ landmark: SURTSEY, countryName: 'Iceland' });
    expect(body.querySelector('[data-landmark-picture]').getAttribute('data-landmark-picture')).toBe('photo');
    const print = body.querySelector('[data-landmark-photo-print]');
    expect(print.querySelector('img')).not.toBeNull();
    expect(print.textContent).toContain('A. Photographer');
    expect(body.querySelector('[data-landmark-words]').textContent).toContain('Surtsey is an uninhabited volcanic island off the southern coast of Iceland.');
    expect(body.querySelector('[data-landmark-fact="Elevation"]').textContent).toContain('155 m (509 ft)');
  });

  it('links a landmark with no words of its own to its article, and shows the rest while the words load', () => {
    const { body } = open({ landmark: QUIET, countryName: 'Iceland' });
    const more = screen.getByText('Read more on Wikipedia').closest('a');
    expect(more.getAttribute('href')).toBe('https://www.wikidata.org/wiki/Special:GoToLinkedPage/enwiki/Q999999');
    expect(body.querySelector('[data-landmark-words]').textContent).not.toContain('Text from Wikipedia');
  });

  it('gives an editor the "Been here" tick, which stamps the passport with the model', () => {
    const { onToggle, body } = open();
    const box = screen.getByLabelText('Been to Westminster Palace and Abbey');
    expect(box.checked).toBe(false);
    expect(body.querySelector('[data-landmark-been]').getAttribute('data-landmark-been')).toBe('no');
    fireEvent.click(box);
    expect(onToggle).toHaveBeenCalledWith('lm-westminster', true, { modelId: 'big-ben' });
  });

  // 16 Dec 2026, the user's wish: the card grew a line once ticked
  it('keeps the stamp’s line in place, unseen, before the tick, so ticking never makes the card grow', () => {
    const { body } = open();
    const line = body.querySelector('[data-landmark-stamped]');
    expect(line.getAttribute('data-landmark-stamped')).toBe('no');
    expect(line.classList.contains('invisible')).toBe(true);
    expect(line.textContent).toBe('Stamped in your passport');
  });

  // 19 Dec 2026, the user's wish
  it('centres the "Been here" tick and the stamp’s line under it', () => {
    const { body } = open();
    const been = body.querySelector('[data-landmark-been]');
    expect(been.classList.contains('justify-items-center')).toBe(true);
    expect(been.classList.contains('text-center')).toBe(true);
    expect(been.contains(body.querySelector('[data-landmark-stamped]'))).toBe(true);
  });

  it('lets an editor take a tick off', () => {
    const { onToggle } = open({ landmark: SURTSEY, ticked: ['lm-surtsey'] });
    const box = screen.getByLabelText('Been to Surtsey');
    expect(box.checked).toBe(true);
    const line = screen.getByText('Stamped in your passport');
    expect(line.classList.contains('invisible')).toBe(false);
    fireEvent.click(box);
    expect(onToggle).toHaveBeenCalledWith('lm-surtsey', false, { modelId: null });
  });

  it('shows a photo’s stamp ticked, not to be taken off there', () => {
    open({ landmark: SURTSEY, stamped: ['lm-surtsey'] });
    const box = screen.getByLabelText('Been to Surtsey');
    expect(box.checked).toBe(true);
    expect(box.disabled).toBe(true);
    expect(screen.getByText('Stamped in your passport by a photo')).toBeTruthy();
  });

  it('says when a tick can’t be saved', async () => {
    open({ onToggle: vi.fn().mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'No connection.' })) });
    fireEvent.click(screen.getByLabelText('Been to Westminster Palace and Abbey'));
    expect((await screen.findByRole('alert')).textContent).toBe('No connection.');
  });

  it('shows a viewer whether the map has been, with no box', () => {
    open({ landmark: SURTSEY, stamped: ['lm-surtsey'], onToggle: null });
    expect(screen.queryByRole('checkbox')).toBeNull();
    expect(screen.getByText('Been here: stamped in the passport')).toBeTruthy();
  });

  // 2 Jan 2027, the user: "start adding dates to these landmarks ... so it can count them" (the
  // year in travel): a tick's "When?", the day they were there
  describe('a tick’s day', () => {
    const when = (body) => body.querySelector('[data-landmark-when]');
    const dayBox = () => screen.getByLabelText('When?');

    it('shows an editor the tick’s day in its "When?", and saves a new one', () => {
      const onSetBeenOn = vi.fn().mockResolvedValue({});
      const { body } = open({ landmark: SURTSEY, ticked: ['lm-surtsey'], beenOn: { 'lm-surtsey': '2019-07-14' }, onSetBeenOn });
      expect(when(body).getAttribute('data-landmark-when')).toBe('yes');
      expect(when(body).classList.contains('invisible')).toBe(false);
      expect(when(body).hasAttribute('inert')).toBe(false);
      expect(dayBox().value).toBe('2019-07-14');
      fireEvent.change(dayBox(), { target: { value: '2018-05-01' } });
      fireEvent.blur(dayBox());
      expect(onSetBeenOn).toHaveBeenCalledWith('lm-surtsey', '2018-05-01', '2019-07-14');
    });

    it('is empty for a tick with no day, and a day emptied on purpose clears it', () => {
      const onSetBeenOn = vi.fn().mockResolvedValue({});
      open({ landmark: SURTSEY, ticked: ['lm-surtsey'], beenOn: { 'lm-surtsey': '2019-07-14' }, onSetBeenOn });
      fireEvent.change(dayBox(), { target: { value: '' } });
      fireEvent.blur(dayBox());
      expect(onSetBeenOn).toHaveBeenCalledWith('lm-surtsey', null, '2019-07-14');
    });

    it('starts empty when the map knew no day', () => {
      open({ landmark: SURTSEY, ticked: ['lm-surtsey'], onSetBeenOn: vi.fn() });
      expect(dayBox().value).toBe('');
    });

    it('keeps its room, unseen and out of reach, before the tick, so ticking never makes the card grow', () => {
      const { body } = open({ onSetBeenOn: vi.fn() });
      expect(when(body).getAttribute('data-landmark-when')).toBe('no');
      expect(when(body).classList.contains('invisible')).toBe(true);
      expect(when(body).hasAttribute('inert')).toBe(true);
    });

    it('is never open for a photo’s stamp (its photo dates it), and isn’t there without a way to save', () => {
      const { body } = open({ landmark: SURTSEY, stamped: ['lm-surtsey'], onSetBeenOn: vi.fn() });
      expect(when(body).getAttribute('data-landmark-when')).toBe('no');
      expect(when(body).classList.contains('invisible')).toBe(true);
    });

    it('isn’t there for a page that can’t save one', () => {
      const { body } = open({ landmark: SURTSEY, ticked: ['lm-surtsey'] });
      expect(when(body)).toBeNull();
    });

    it('says when a day can’t be saved', async () => {
      const onSetBeenOn = vi.fn().mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'No connection.' }));
      open({ landmark: SURTSEY, ticked: ['lm-surtsey'], onSetBeenOn });
      fireEvent.change(dayBox(), { target: { value: '2018-05-01' } });
      fireEvent.blur(dayBox());
      expect((await screen.findByRole('alert')).textContent).toBe('No connection.');
    });

    it('shows a viewer the day with the tick', () => {
      open({ landmark: SURTSEY, ticked: ['lm-surtsey'], beenOn: { 'lm-surtsey': '2019-07-14' }, onToggle: null });
      expect(screen.queryByLabelText('When?')).toBeNull();
      expect(screen.getByText(/^Been here on .*2019: stamped in the passport$/)).toBeTruthy();
    });
  });

  it('lists every moment there', () => {
    const moments = ['Engaged', 'Picnic', 'Third'].map((title, i) => ({ id: `m${i}`, title, happenedOn: i ? null : '2020-06-01', datePrecision: i ? null : 'DAY' }));
    const { body } = open({ moments });
    const items = [...body.querySelectorAll('[data-landmark-moments] li')].map((li) => li.textContent);
    expect(items.length).toBe(3);
    expect(items[0]).toMatch(/^Engaged, .+2020/);
    expect(items[2]).toBe('Third');
  });

  it('has no moments part when there are none', () => {
    const { body } = open();
    expect(body.querySelector('[data-landmark-moments]')).toBeNull();
  });

  it('closes on Escape and on its close stamp', () => {
    const { onClose } = open();
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(onClose).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByRole('button', { name: /close/i }));
    expect(onClose).toHaveBeenCalledTimes(2);
  });
});
