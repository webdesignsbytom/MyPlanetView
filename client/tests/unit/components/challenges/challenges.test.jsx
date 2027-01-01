import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import ChallengeCreateCard from '@/components/challenges/ChallengeCreateCard';
import ChallengeDetail from '@/components/challenges/ChallengeDetail';
import ChallengeFields from '@/components/challenges/ChallengeFields';
import ChallengeInviteCard from '@/components/challenges/ChallengeInviteCard';
import ChallengeLeaderboard from '@/components/challenges/ChallengeLeaderboard';
import ChallengeListCard from '@/components/challenges/ChallengeListCard';
import ChallengeMyMapCard from '@/components/challenges/ChallengeMyMapCard';
import ChallengeSettingsCard from '@/components/challenges/ChallengeSettingsCard';
import {
  createChallenge,
  deleteChallenge,
  getChallenge,
  getMyChallenges,
  leaveChallenge,
  resetChallengeLink,
  setMyChallengeMap,
  updateChallenge,
} from '@/api/challengesApi';
import { getMyMaps } from '@/api/travelApi';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import { challengesChanged, preloadMyChallenges } from '@/hooks/useMyChallenges';
import { FOR_THE_VISIT, clearPanelCache, recall } from '@/utils/data/panelCache';
import { elsewhere, renderPage } from '../../pages/renderPage';

// The sender's first name goes in the share dialog's message
vi.mock('@/auth/AuthContext', async (importOriginal) => ({ ...(await importOriginal()), useAuth: () => ({ user: { name: 'Charlie Reid' } }) }));
vi.mock('@/api/challengesApi', () => ({
  createChallenge: vi.fn(),
  deleteChallenge: vi.fn(),
  getChallenge: vi.fn(),
  getMyChallenges: vi.fn(),
  leaveChallenge: vi.fn(),
  resetChallengeLink: vi.fn(),
  setMyChallengeMap: vi.fn(),
  updateChallenge: vi.fn(),
  markChallengeSeen: vi.fn(() => Promise.resolve(null)),
  addChallengeProof: vi.fn(),
  deleteChallengeProof: vi.fn(),
  finishChallenge: vi.fn(),
}));
vi.mock('@/api/travelApi', () => ({ getMyMaps: vi.fn() }));
// Distances in km, never the viewer's map settings (their API isn't mocked here)
vi.mock('@/hooks/useViewerDistanceUnit', () => ({ default: () => 'km' }));

vi.mock('@/hooks/useMustVerifyEmail', () => ({ default: vi.fn(() => false) }));

const MAPS = [
  { id: 'm-own', name: 'My map', role: 'OWNER' },
  { id: 'm-edit', name: 'Our trips', role: 'EDITOR' },
  { id: 'm-view', name: 'Their map', role: 'VIEWER' },
];

const member = (over) => ({ name: 'Jo', rank: 1, count: 3, isYou: false, startedIt: false, counting: true, reachedTarget: false, ...over });

const challenge = (over = {}) => ({
  id: 'ch-1',
  title: 'Two years on the road',
  status: 'RUNNING',
  measure: 'NEW_COUNTRIES',
  startsOn: '2025-01-01',
  endsOn: '2026-12-31',
  target: 10,
  joinCode: 'CHA2-YR5R-DTRP',
  memberLimit: 50,
  youStartedIt: false,
  myMap: { id: 'm-own', name: 'My map' },
  members: [member({ name: 'Charlie', isYou: true, rank: 1, count: 2 }), member({ name: 'Sam', rank: 2, count: 0, startedIt: true })],
  ...over,
});

const failure = (message) => Object.assign(new Error('no'), { friendlyMessage: message });

const AT = '/challenges/ch-1';
const inPage = (element) => renderPage(element, { path: AT });

// The challenges page's list, as kept for the visit (hooks/useMyChallenges.js)
const keptList = () => recall('my-challenges', FOR_THE_VISIT);
// The list kept as the background load after signing in keeps it, a minute ago unless `ago` says
// otherwise: an answer from the last few seconds isn't asked for again as the page opens
// (panelCache justAnswered; 2 Jan 2027, the browser test run's finding 3)
const keepList = async (challenges, { ago = 60 * 1000 } = {}) => {
  getMyChallenges.mockResolvedValueOnce({ challenges });
  const then = vi.spyOn(Date, 'now').mockReturnValue(Date.now() - ago);
  try {
    await preloadMyChallenges();
  } finally {
    then.mockRestore();
  }
};

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  getMyChallenges.mockResolvedValue({ challenges: [] });
  getMyMaps.mockResolvedValue({ maps: MAPS });
  useMustVerifyEmail.mockReturnValue(false);
});

describe('ChallengeLeaderboard', () => {
  it('keeps the order it is given, with ordinals, counts in words and who is who', () => {
    const { container } = render(
      <ChallengeLeaderboard
        measure='NEW_COUNTRIES'
        members={[
          member({ name: 'Jo', rank: 1, count: 10, reachedTarget: true }),
          member({ name: 'Charlie', rank: 2, count: 1, isYou: true }),
          member({ name: 'Sam', rank: 3, count: 0, startedIt: true, counting: false }),
          member({ name: 'Alex', rank: 11, count: 0, counting: false }),
        ]}
      />,
    );
    const list = container.querySelector('ol[aria-label="Leaderboard"]');
    const rows = [...list.querySelectorAll('li')];
    expect(rows.map((li) => li.querySelector('span').textContent)).toEqual(['1st', '2nd', '3rd', '11th']);
    expect(rows[0].textContent).toContain('Reached the target:10 new countries');
    expect(rows[0].querySelector('svg[aria-hidden="true"]')).toBeTruthy();
    expect(rows[1].textContent).toContain('Charlie (you)');
    expect(rows[1].textContent).toContain('1 new country');
    // You marked by a brighter gold edge on your ticket (19 Dec 2026, the site's look)
    expect(rows[1].hasAttribute('data-you')).toBe(true);
    expect(rows[1].classList.contains('stub-ticket-you')).toBe(true);
    expect(rows[0].hasAttribute('data-you')).toBe(false);
    expect(rows[0].classList.contains('stub-ticket-you')).toBe(false);
    expect(rows[2].textContent).toContain('Started it · No map counting');
    expect(rows[3].textContent).toContain('No map counting');
    expect(rows[3].textContent).not.toContain('Started it');
  });

  // 19 Dec 2026, the user's wish: "a slightly different one for 1st, 2nd and 3rd"
  it('draws each place as a slim ticket: 1st, 2nd and 3rd their medal on the stub, everyone else a stamp, nought no medal', () => {
    const { container } = render(
      <ChallengeLeaderboard
        measure='COUNTRIES'
        members={[
          member({ name: 'Jo', rank: 1, count: 9 }),
          member({ name: 'Charlie', rank: 2, count: 4 }),
          member({ name: 'Sam', rank: 3, count: 2 }),
          member({ name: 'Alex', rank: 4, count: 1 }),
          member({ name: 'Priya', rank: 5, count: 0 }),
        ]}
      />,
    );
    const rows = [...container.querySelectorAll('ol[aria-label="Leaderboard"] li')];
    expect(rows.map((li) => li.dataset.leaderboardRow)).toEqual(['gold', 'silver', 'bronze', 'rest', 'rest']);
    expect(rows.map((li) => li.querySelector('[data-medal-art]')?.dataset.medalArt ?? null)).toEqual(['gold', 'silver', 'bronze', null, null]);
    // Every row the site's ticket, never a metal's tint or glow (the user: "dont like it glowing")
    for (const row of rows) expect(row.classList.contains('stub-ticket')).toBe(true);
    for (const row of rows) expect(row.className).not.toMatch(/medal|shadow-\[0_0/);
    // The place on a stub behind a dashed perforation, punched at both ends
    expect(rows[0].querySelector('.stub-ticket-stub').className).toContain('border-dashed');
    expect(rows[0].querySelectorAll('.stub-ticket-notch')).toHaveLength(2);
    expect(rows[3].querySelector('.stub-ticket-stub .border-double').textContent).toBe('4th');
    // The medals are pictures with no words: the place says it
    expect(rows[0].querySelector('[data-medal-art]').getAttribute('alt')).toBe('');
    expect(rows[0].querySelector('[data-leaderboard-medal]').textContent).toBe('1st');
    // The number big over its words, read as one phrase
    expect(rows[0].querySelector('[data-leaderboard-count]').textContent).toBe('9 countries');
    expect(rows[3].querySelector('[data-leaderboard-count]').textContent).toBe('1 country');
  });
});

describe('ChallengeListCard', () => {
  it('shows a loading state, then each challenge with its link, status and counts', async () => {
    let answer;
    getMyChallenges.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    const { container } = inPage(<ChallengeListCard />);
    expect(container.querySelector('[role="status"]').textContent).toContain('Loading your challenges…');
    await act(async () =>
      answer({
        challenges: [
          { ...challenge(), counting: true, myCount: 2, memberCount: 3, reachedTarget: false },
          { ...challenge({ id: 'ch-2', title: 'Summer of landmarks', status: 'UPCOMING', measure: 'LANDMARKS', target: null }), counting: false, memberCount: 1 },
        ],
      }),
    );
    const items = [...container.querySelectorAll('li')];
    expect(items.length).toBe(2);
    expect(items[0].querySelector('a').getAttribute('href')).toBe('/challenges/ch-1');
    expect(items[0].textContent).toContain('On now');
    // What it counts, its dates and its target as a boarding pass's fields
    const field = (item, key) => item.querySelector(`[data-challenge-field="${key}"]`);
    expect(field(items[0], 'counts').textContent).toBe('CountsNew countries');
    expect(field(items[0], 'dates').querySelector('dd').textContent).toMatch(/^1 Jan\w* 2025 to 31 Dec\w* 2026$/);
    expect(field(items[0], 'target').textContent).toBe('TargetFirst to 10');
    expect(items[0].textContent).toContain('You: 2 new countries · 3 people');
    expect(items[1].textContent).toContain('Starts soon');
    expect(field(items[1], 'target')).toBeNull();
    expect(items[1].textContent).toContain('You: no map counting · just you so far');
    // 19 Dec 2026, the redesign: the heading on the page's ground; then "in our cool style for
    // tickets": each a ticket the whole of which opens it, its title an h3, its status a stamp
    expect(container.querySelector('section[aria-labelledby="your-challenges-heading"] h2').className).toContain('text-ground-title');
    expect(items[0].className).toContain('stub-ticket');
    expect(items[0].className).toContain('relative');
    const stub = items[0].querySelector('[data-tear-off]');
    expect(stub.getAttribute('aria-hidden')).toBe('true');
    expect(stub.textContent).toBe('No. 01');
    expect(items[1].querySelector('[data-tear-off]').textContent).toBe('No. 02');
    expect(items[0].querySelector('h3 a').className).toContain('after:inset-0');
    expect(items[0].getAttribute('data-challenge-row')).toBe('RUNNING');
    expect(items[0].querySelector('[data-challenge-status]').dataset.challengeStatus).toBe('RUNNING');
    expect(items[0].querySelector('[data-challenge-status]').className).toContain('border-double');
    expect(items[1].querySelector('[data-challenge-status]').dataset.challengeStatus).toBe('UPCOMING');
  });

  // 19 Dec 2026, the user's wish: "always capitalise the first letter of the name"
  it('shows each title with its first letter a capital', async () => {
    getMyChallenges.mockResolvedValue({ challenges: [{ ...challenge({ title: 'sdacs' }), counting: true, myCount: 1, memberCount: 1 }] });
    const { container } = inPage(<ChallengeListCard />);
    await waitFor(() => expect(container.querySelector('li h3 a')?.textContent).toBe('Sdacs'));
  });

  // 24 Dec 2026, the user's wish: the medal under the status stamp made the ticket too tall; on a
  // phone it goes in the middle of the stub's strip before the barcode, on bigger screens after
  // the name
  it('puts a finished challenge’s medal in the stub on a phone and after the name from sm, never under the stamp', async () => {
    getMyChallenges.mockResolvedValue({
      challenges: [
        { ...challenge({ status: 'ENDED' }), counting: true, myCount: 13, memberCount: 4, myRank: 1, reachedTarget: true, medal: 'GOLD' },
        { ...challenge({ id: 'ch-2', title: 'Summer of landmarks' }), counting: true, myCount: 1, memberCount: 2, medal: null },
      ],
    });
    const { container } = inPage(<ChallengeListCard />);
    await waitFor(() => expect(container.querySelectorAll('li').length).toBe(2));
    const [finished, running] = container.querySelectorAll('li');
    // In the stub, between the number and the barcode, hidden from sm
    const stub = finished.querySelector('[data-tear-off]');
    const inStub = stub.querySelector('[data-challenge-medal]');
    expect(inStub.dataset.medalPlace).toBe('stub');
    expect(inStub.querySelector('[data-medal-art]').dataset.medalArt).toBe('gold');
    expect(inStub.closest('[data-stub-mark]').className).toContain('sm:hidden');
    expect(inStub.closest('[data-stub-mark]').nextElementSibling.hasAttribute('data-barcode')).toBe(true);
    // Right after the title from sm, no taller than its line
    const afterTitle = finished.querySelector('[data-medal-place="title"]');
    expect(afterTitle.previousElementSibling.tagName).toBe('H3');
    expect(afterTitle.className).toContain('hidden');
    expect(afterTitle.className).toContain('sm:grid');
    expect(afterTitle.querySelector('[data-medal-art]').dataset.medalArt).toBe('gold');
    expect(afterTitle.querySelector('[data-medal-art]').getAttribute('class')).toContain('size-7.5');
    // Not with the status stamp any more
    expect(finished.querySelector('[data-challenge-status]').parentElement.querySelector('[data-challenge-medal]')).toBeNull();
    expect(finished.querySelectorAll('[data-challenge-medal]')).toHaveLength(2);
    // None on a challenge with no medal
    expect(running.querySelector('[data-challenge-medal]')).toBeNull();
    expect(running.querySelector('[data-stub-mark]')).toBeNull();
  });

  // 19 Dec 2026, the user's wish: the plain card "needs some better styling to match the sites
  // theme": a blank ticket in the rows' look
  it('says when there are none on a blank ticket in the rows’ look, with a way to start one', async () => {
    getMyChallenges.mockResolvedValue({ challenges: [] });
    const onStart = vi.fn();
    const { container } = inPage(<ChallengeListCard onStart={onStart} />);
    expect(await screen.findByText(/None yet\. Start one below/)).toBeTruthy();
    const ticket = container.querySelector('[data-challenge-none]');
    // A ticket on its own, not a list of one
    expect(ticket.tagName).toBe('DIV');
    expect(container.querySelector('ul, li')).toBeNull();
    expect(ticket.className).toContain('stub-ticket');
    expect(ticket.className).not.toContain('stub-ticket-link');
    const stub = ticket.querySelector('[data-tear-off]');
    expect(stub.getAttribute('aria-hidden')).toBe('true');
    expect(stub.textContent).toBe('No. 01');
    expect(ticket.querySelector('h3').textContent).toBe('Your first challenge goes here');
    // The faded stamp and the blank fields are only a picture
    const stamp = ticket.querySelector('[data-challenge-none-stamp]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.textContent).toBe('On your marks');
    expect(stamp.className).toContain('border-double');
    const blanks = ticket.querySelector('[data-challenge-none-blanks]');
    expect(blanks.getAttribute('aria-hidden')).toBe('true');
    expect(blanks.textContent).toBe('CountsDatesTarget');
    expect(blanks.querySelectorAll('.border-dashed')).toHaveLength(3);
    fireEvent.click(screen.getByRole('button', { name: 'Start a challenge' }));
    expect(onStart).toHaveBeenCalledTimes(1);
  });

  it('has no button on the blank ticket when there’s nowhere to start one', async () => {
    getMyChallenges.mockResolvedValue({ challenges: [] });
    const { container } = inPage(<ChallengeListCard />);
    await screen.findByText(/None yet\. Start one below/);
    expect(container.querySelector('[data-challenge-none] button')).toBeNull();
  });

  it('shows why the list failed', async () => {
    getMyChallenges.mockRejectedValue(failure('Challenges are resting.'));
    inPage(<ChallengeListCard />);
    expect((await screen.findByText('Challenges are resting.')).getAttribute('role')).toBe('alert');
  });

  // 14 Dec 2026, the user's wish: no spinner every time the page opens, but a quiet check
  it('shows the list kept for the visit at once, with no spinner, then the fresh one quietly', async () => {
    await keepList([{ ...challenge(), counting: true, myCount: 2, memberCount: 3 }]);
    let answer;
    getMyChallenges.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    const { container } = inPage(<ChallengeListCard />);
    expect(container.querySelector('[role="status"]')).toBeNull();
    expect(container.querySelector('li').textContent).toContain('You: 2 new countries · 3 people');
    // Asked again behind it
    expect(getMyChallenges).toHaveBeenCalledTimes(2);
    await act(async () => answer({ challenges: [{ ...challenge(), counting: true, myCount: 3, memberCount: 4 }] }));
    expect(container.querySelector('li').textContent).toContain('You: 3 new countries · 4 people');
    expect(keptList()[0].myCount).toBe(3);
  });

  it('keeps showing the kept list when the quiet check fails', async () => {
    await keepList([{ ...challenge(), counting: true, myCount: 2, memberCount: 3 }]);
    getMyChallenges.mockRejectedValue(failure('Challenges are resting.'));
    const { container } = inPage(<ChallengeListCard />);
    await waitFor(() => expect(getMyChallenges).toHaveBeenCalledTimes(2));
    await act(async () => {});
    expect(container.querySelectorAll('li').length).toBe(1);
    expect(screen.queryByText('Challenges are resting.')).toBeNull();
  });

  // 2 Jan 2027, the browser test run's finding 3 ("we dont want to double call apis"): the map's
  // challenges tag asked again a moment after the background load once signed in had answered
  it('doesn’t ask again for a list answered a moment ago', async () => {
    await keepList([{ ...challenge(), counting: true, myCount: 2, memberCount: 3 }], { ago: 0 });
    const { container } = inPage(<ChallengeListCard />);
    expect(container.querySelector('li').textContent).toContain('You: 2 new countries · 3 people');
    // The check would start as the list mounts (its effect, run by render)
    expect(getMyChallenges).toHaveBeenCalledTimes(1);
  });

  // 19 Dec 2026, the user's wish: no plain spinner, and a challenge's page opening whole
  it('loads with its stamp, and starts loading a challenge as its row is pointed at or focused', async () => {
    let answer;
    getMyChallenges.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    const { container } = inPage(<ChallengeListCard />);
    const loader = container.querySelector('[data-list-loading="challenges"]');
    expect(loader.getAttribute('role')).toBe('status');
    expect(loader.querySelector('[data-busy-ring]')).toBeTruthy();
    await act(async () => answer({ challenges: [{ ...challenge(), counting: true, myCount: 2, memberCount: 3 }] }));
    getChallenge.mockResolvedValue({ challenge: challenge() });
    const link = container.querySelector('li a');
    fireEvent.pointerEnter(link);
    expect(getChallenge).toHaveBeenCalledWith('ch-1');
    await waitFor(() => expect(recall('challenge:ch-1', FOR_THE_VISIT)?.title).toBe('Two years on the road'));
    // Kept: focusing it asks no more
    fireEvent.focus(link);
    expect(getChallenge).toHaveBeenCalledTimes(1);
  });

  // 1 Jan 2027, the user's wish: five at first, then a button to show more
  it('shows the first five, then five more each press of “Show more challenges”, focusing the first new one', async () => {
    const many = Array.from({ length: 12 }, (_, i) => ({
      ...challenge({ id: `ch-${i + 1}`, title: `Challenge ${i + 1}` }),
      counting: true,
      myCount: 1,
      memberCount: 2,
    }));
    getMyChallenges.mockResolvedValue({ challenges: many });
    const { container } = inPage(<ChallengeListCard />);
    await waitFor(() => expect(container.querySelectorAll('li').length).toBe(5));
    const more = () => screen.queryByText('Show more challenges');
    // The site's navy button, under the list
    expect(more().tagName).toBe('BUTTON');
    expect(more().className).toContain('btn-paper');
    expect(container.querySelector('ul').nextElementSibling).toBe(more());
    fireEvent.click(more());
    expect(container.querySelectorAll('li').length).toBe(10);
    expect(document.activeElement.textContent).toBe('Challenge 6');
    // Numbered on from the first five
    expect(container.querySelectorAll('li')[5].querySelector('[data-tear-off]').textContent).toBe('No. 06');
    fireEvent.click(more());
    expect(container.querySelectorAll('li').length).toBe(12);
    expect(document.activeElement.textContent).toBe('Challenge 11');
    // All shown: no button
    expect(more()).toBeNull();
  });

  it('has no “Show more challenges” with five or fewer', async () => {
    const five = Array.from({ length: 5 }, (_, i) => ({ ...challenge({ id: `ch-${i + 1}` }), counting: true, myCount: 1, memberCount: 2 }));
    getMyChallenges.mockResolvedValue({ challenges: five });
    const { container } = inPage(<ChallengeListCard />);
    await waitFor(() => expect(container.querySelectorAll('li').length).toBe(5));
    expect(screen.queryByText('Show more challenges')).toBeNull();
  });

  it('waits for the background load on its way instead of asking twice', async () => {
    let answer;
    getMyChallenges.mockReturnValueOnce(new Promise((resolve) => (answer = resolve)));
    const preloading = preloadMyChallenges();
    const { container } = inPage(<ChallengeListCard />);
    expect(container.querySelector('[role="status"]')).not.toBeNull();
    await act(async () => answer({ challenges: [{ ...challenge(), counting: false, memberCount: 1 }] }));
    await preloading;
    expect(getMyChallenges).toHaveBeenCalledTimes(1);
    expect(container.querySelectorAll('li').length).toBe(1);
  });
});

describe('ChallengeFields', () => {
  const form = {
    title: 'Race',
    kind: 'MAP',
    measure: 'COUNTRIES',
    when: 'dates',
    startsOn: '2027-01-01',
    endsOn: '2027-12-31',
    target: '',
    photosOnly: false,
    oneShotList: '',
    resultName: '',
    things: [{ title: '', oneShotKey: '' }],
    mapId: '',
  };

  it('names each field and reports each change by field', () => {
    const onChange = vi.fn();
    render(<ChallengeFields idPrefix='x' form={form} onChange={onChange} errors={{ title: 'Give it a title.' }} />);
    expect(document.getElementById('x-title').value).toBe('Race');
    expect(document.getElementById('x-measure').value).toBe('COUNTRIES');
    expect(screen.getByText('Countries been to between the dates: a photo taken there, a trip, or the day you first went.')).toBeTruthy();
    expect(screen.getByText('Give it a title.')).toBeTruthy();
    fireEvent.change(document.getElementById('x-target'), { target: { value: '5' } });
    expect(onChange).toHaveBeenCalledWith('target', '5');
    fireEvent.change(document.getElementById('x-ends'), { target: { value: '2027-06-30' } });
    expect(onChange).toHaveBeenCalledWith('endsOn', '2027-06-30');
    fireEvent.click(document.getElementById('x-photos-only'));
    expect(onChange).toHaveBeenCalledWith('photosOnly', true);
    // No map list unless given one
    expect(document.getElementById('x-map')).toBeNull();
  });

  // 20 Dec 2026 (docs/history/HISTORY.md job 23): three kinds, dates or all time
  it('offers the three kinds and all time, and changes by them', () => {
    const onChange = vi.fn();
    render(<ChallengeFields idPrefix='k' form={form} onChange={onChange} />);
    expect(screen.getByText('From your maps')).toBeTruthy();
    fireEvent.click(document.getElementById('k-kind-CHECKLIST'));
    expect(onChange).toHaveBeenCalledWith('kind', 'CHECKLIST');
    fireEvent.click(document.getElementById('k-when-allTime'));
    expect(onChange).toHaveBeenCalledWith('when', 'allTime');
  });

  it('asks a list for its things, with a way to add one of Life’s One Shots', () => {
    const onChange = vi.fn();
    render(<ChallengeFields idPrefix='l' form={{ ...form, kind: 'CHECKLIST' }} onChange={onChange} />);
    expect(document.querySelector('[data-challenge-things]')).toBeTruthy();
    expect(document.getElementById('l-measure')).toBeNull();
    fireEvent.change(document.getElementById('l-thing-0'), { target: { value: 'The Mongol Rally' } });
    expect(onChange).toHaveBeenCalledWith('things', [{ title: 'The Mongol Rally', oneShotKey: '' }]);
    fireEvent.click(screen.getByText('Add a thing'));
    expect(onChange).toHaveBeenLastCalledWith('things', [{ title: '', oneShotKey: '' }, { title: '', oneShotKey: '' }]);
    // What people add always has a photo: no "Only count what has a photo"
    expect(document.getElementById('l-photos-only')).toBeNull();
  });

  it('asks what own results count, and a distance target in the viewer’s unit', () => {
    render(<ChallengeFields idPrefix='o' form={{ ...form, kind: 'OWN_RESULTS' }} onChange={() => {}} />);
    expect(document.getElementById('o-result-name')).toBeTruthy();
    render(<ChallengeFields idPrefix='d' form={{ ...form, measure: 'DISTANCE' }} onChange={() => {}} unit='miles' />);
    expect(screen.getByText('First to… (miles, optional)')).toBeTruthy();
  });

  it('keeps what it counts and its dates’ kind as made, and offers the maps when given', () => {
    const existing = { measure: 'COUNTRIES', allTime: false };
    render(<ChallengeFields idPrefix='y' form={form} onChange={() => {}} existing={existing} mapOptions={[{ value: 'm1', label: 'My map' }]} />);
    expect(document.getElementById('y-measure')).toBeNull();
    expect(document.querySelector('[data-challenge-counts-fixed]').textContent).toContain('This stays as it was made.');
    expect(document.getElementById('y-map').textContent).toContain('My map');
  });
});

describe('ChallengeCreateCard', () => {
  // 19 Dec 2026, the user's wish: "a form like the bucket list"
  it('is the site’s boarding pass, its title naming the section', () => {
    const { container } = inPage(<ChallengeCreateCard />);
    const section = container.querySelector('section[aria-labelledby="start-challenge-heading"]');
    expect(section.querySelector('[data-boarding-pass]')).toBeTruthy();
    expect(section.querySelector('h2#start-challenge-heading').textContent).toBe('Start a challenge');
    expect(section.textContent).toContain('Finish line');
  });

  it('asks an unverified person to verify first, with no form', () => {
    const { container } = inPage(<ChallengeCreateCard locked />);
    expect(container.querySelector('form')).toBeNull();
    expect(container.textContent).toContain('Verify your email address to start a challenge.');
  });

  it('offers only the maps you own or edit, the first chosen', async () => {
    inPage(<ChallengeCreateCard />);
    await waitFor(() => expect(document.getElementById('new-challenge-map').value).toBe('m-own'));
    const options = [...document.getElementById('new-challenge-map').querySelectorAll('option')].map((o) => o.textContent);
    expect(options).toContain('My map');
    expect(options).toContain('Our trips (you edit it)');
    expect(options).not.toContain('Their map');
  });

  it('checks the form before sending', async () => {
    inPage(<ChallengeCreateCard />);
    await waitFor(() => expect(screen.getByText('Start it').closest('button').disabled).toBe(false));
    fireEvent.click(screen.getByText('Start it'));
    expect(await screen.findByText('Give it a title.')).toBeTruthy();
    expect(createChallenge).not.toHaveBeenCalled();
  });

  it('starts the challenge and opens it', async () => {
    createChallenge.mockResolvedValue({ challenge: { id: 'ch-new' } });
    inPage(<ChallengeCreateCard />);
    await waitFor(() => expect(document.getElementById('new-challenge-map').value).toBe('m-own'));
    fireEvent.change(document.getElementById('new-challenge-title'), { target: { value: '  Most  new countries ' } });
    fireEvent.change(document.getElementById('new-challenge-measure'), { target: { value: 'NEW_COUNTRIES' } });
    fireEvent.change(document.getElementById('new-challenge-target'), { target: { value: '5' } });
    fireEvent.click(screen.getByText('Start it'));
    await waitFor(() => expect(elsewhere()?.getAttribute('data-elsewhere')).toBe('/challenges/ch-new'));
    const body = createChallenge.mock.calls[0][0];
    expect(body).toMatchObject({ title: 'Most new countries', measure: 'NEW_COUNTRIES', target: 5, mapId: 'm-own', photosOnly: false });
    expect(body.startsOn).toMatch(/^\d{4}-01-01$/);
    expect(body.endsOn).toMatch(/^\d{4}-12-31$/);
    // The challenges page's kept list is asked for again, with the new one in it
    expect(getMyChallenges).toHaveBeenCalledTimes(1);
  });

  it('says why a start failed and stays', async () => {
    createChallenge.mockRejectedValue(failure('You are in 30 challenges.'));
    inPage(<ChallengeCreateCard />);
    await waitFor(() => expect(document.getElementById('new-challenge-map').value).toBe('m-own'));
    fireEvent.change(document.getElementById('new-challenge-title'), { target: { value: 'Race' } });
    fireEvent.click(screen.getByText('Start it'));
    expect(await screen.findByText('You are in 30 challenges.')).toBeTruthy();
    expect(elsewhere()).toBeNull();
  });
});

describe('ChallengeInviteCard', () => {
  beforeEach(() => {
    Object.defineProperty(navigator, 'clipboard', { value: { writeText: vi.fn().mockResolvedValue() }, configurable: true });
  });

  it('shows the join link on this site and copies it', async () => {
    render(<ChallengeInviteCard challenge={challenge()} onChanged={() => {}} />);
    const input = screen.getByLabelText('Join link');
    expect(input.value).toBe(`${window.location.origin}/challenges/join/CHA2-YR5R-DTRP`);
    expect(input.readOnly).toBe(true);
    // The copy icon inside the field
    const copy = input.parentElement.querySelector('[data-share-link-copy]');
    fireEvent.click(copy);
    await waitFor(() => expect(copy.getAttribute('data-copied')).toBe('true'));
    expect(navigator.clipboard.writeText).toHaveBeenCalledWith(input.value);
    // Only the starter can make a new link
    expect(screen.queryByText('Make a new link')).toBeNull();
  });

  it('says when the challenge is full', () => {
    const { container } = render(<ChallengeInviteCard challenge={challenge({ memberLimit: 2 })} onChanged={() => {}} />);
    expect(container.textContent).toContain('This challenge has 2 people, the most it can have.');
  });

  it('the starter makes a new link after confirming, or keeps this one', async () => {
    const onChanged = vi.fn();
    resetChallengeLink.mockResolvedValue({ challenge: challenge({ joinCode: 'NEW2-CODE-HERE' }) });
    render(<ChallengeInviteCard challenge={challenge()} canReset onChanged={onChanged} />);
    fireEvent.click(screen.getByText('Make a new link'));
    expect(screen.getByText(/The old one stops working/)).toBeTruthy();
    fireEvent.click(screen.getByText('Keep this one'));
    expect(screen.queryByText(/The old one stops working/)).toBeNull();
    fireEvent.click(screen.getByText('Make a new link'));
    // The confirming box's own button now
    fireEvent.click(screen.getByText('Make a new link'));
    await waitFor(() => expect(onChanged).toHaveBeenCalled());
    expect(resetChallengeLink).toHaveBeenCalledWith('ch-1');
    expect(onChanged.mock.calls[0][0].joinCode).toBe('NEW2-CODE-HERE');
  });

  it('says why a new link failed', async () => {
    resetChallengeLink.mockRejectedValue(failure('Try later.'));
    render(<ChallengeInviteCard challenge={challenge()} canReset onChanged={() => {}} />);
    fireEvent.click(screen.getByText('Make a new link'));
    fireEvent.click(screen.getByText('Make a new link'));
    expect(await screen.findByText('Try later.')).toBeTruthy();
  });
});

describe('ChallengeMyMapCard', () => {
  it('says which map counts, and changes it', async () => {
    const onChanged = vi.fn();
    setMyChallengeMap.mockResolvedValue({ challenge: challenge({ myMap: { id: 'm-edit', name: 'Our trips' } }) });
    const { container } = inPage(<ChallengeMyMapCard challenge={challenge()} onChanged={onChanged} />);
    expect(container.textContent).toContain('Counting “My map”. Only the count is shown to the others.');
    const button = screen.getByText('Count this map').closest('button');
    // The map already counting can't be chosen again
    await waitFor(() => expect(document.getElementById('challenge-my-map').querySelectorAll('option').length).toBeGreaterThan(1));
    expect(button.disabled).toBe(true);
    fireEvent.change(document.getElementById('challenge-my-map'), { target: { value: 'm-edit' } });
    expect(button.disabled).toBe(false);
    fireEvent.click(button);
    await waitFor(() => expect(onChanged).toHaveBeenCalled());
    expect(setMyChallengeMap).toHaveBeenCalledWith('ch-1', 'm-edit');
    // Your count there changes: the challenges page's kept list is asked for again
    expect(getMyChallenges).toHaveBeenCalledTimes(1);
  });

  it('says when no map counts', () => {
    const lost = challenge({ members: [member({ isYou: true, counting: false })] });
    const { container } = inPage(<ChallengeMyMapCard challenge={lost} onChanged={() => {}} />);
    expect(container.textContent).toContain('No map is counting for you');
  });

  it('locked until verified, with no map list', () => {
    const { container } = inPage(<ChallengeMyMapCard challenge={challenge()} locked onChanged={() => {}} />);
    expect(container.textContent).toContain('Verify your email address to change the map that counts.');
    expect(document.getElementById('challenge-my-map')).toBeNull();
  });

  it('leaving goes back to your challenges; the starter has no way to leave', async () => {
    await keepList([challenge(), challenge({ id: 'ch-2', title: 'Summer of landmarks' })]);
    leaveChallenge.mockResolvedValue({});
    getMyChallenges.mockReturnValue(new Promise(() => {}));
    const first = inPage(<ChallengeMyMapCard challenge={challenge()} onChanged={() => {}} />);
    fireEvent.click(screen.getByText('Leave the challenge'));
    await waitFor(() => expect(elsewhere()?.getAttribute('data-elsewhere')).toBe('/challenges'));
    expect(leaveChallenge).toHaveBeenCalledWith('ch-1');
    // Off the kept list before the challenges page opens, and the list asked for again
    expect(keptList().map((c) => c.id)).toEqual(['ch-2']);
    expect(getMyChallenges).toHaveBeenCalledTimes(2);
    first.unmount();
    inPage(<ChallengeMyMapCard challenge={challenge({ youStartedIt: true })} onChanged={() => {}} />);
    expect(screen.queryByText('Leave the challenge')).toBeNull();
  });

  it('says why leaving failed', async () => {
    leaveChallenge.mockRejectedValue(failure('Not now.'));
    inPage(<ChallengeMyMapCard challenge={challenge()} onChanged={() => {}} />);
    fireEvent.click(screen.getByText('Leave the challenge'));
    expect(await screen.findByText('Not now.')).toBeTruthy();
  });
});

describe('ChallengeSettingsCard', () => {
  it('saved untouched, says saved and sends nothing (the server refuses a change naming nothing)', async () => {
    updateChallenge.mockClear();
    const onChanged = vi.fn();
    inPage(<ChallengeSettingsCard challenge={challenge()} onChanged={onChanged} />);
    fireEvent.click(screen.getByText('Save changes'));
    expect(await screen.findByText('Saved.')).toBeTruthy();
    expect(updateChallenge).not.toHaveBeenCalled();
    expect(onChanged).not.toHaveBeenCalled();
  });

  it('starts from the challenge and saves only what changed', async () => {
    const onChanged = vi.fn();
    updateChallenge.mockResolvedValue({ challenge: challenge({ title: 'New title' }) });
    inPage(<ChallengeSettingsCard challenge={challenge()} onChanged={onChanged} />);
    expect(document.getElementById('edit-challenge-title').value).toBe('Two years on the road');
    expect(document.getElementById('edit-challenge-target').value).toBe('10');
    // What it counts stays as made: said, never a field
    expect(document.getElementById('edit-challenge-measure')).toBeNull();
    expect(document.querySelector('[data-challenge-counts-fixed]')).toBeTruthy();
    fireEvent.change(document.getElementById('edit-challenge-title'), { target: { value: 'New title' } });
    fireEvent.click(screen.getByText('Save changes'));
    expect(await screen.findByText('Saved.')).toBeTruthy();
    expect(updateChallenge).toHaveBeenCalledWith('ch-1', { title: 'New title' });
    expect(onChanged).toHaveBeenCalled();
    // On the site's boarding pass, as starting one (19 Dec 2026)
    expect(document.querySelector('section[aria-labelledby="challenge-settings-heading"] [data-boarding-pass]')).toBeTruthy();
    // Its new title for the challenges page's kept list
    expect(getMyChallenges).toHaveBeenCalledTimes(1);
  });

  it('shows a problem by its field, and the server’s refusal', async () => {
    updateChallenge.mockRejectedValue(failure('Too long a challenge.'));
    inPage(<ChallengeSettingsCard challenge={challenge()} onChanged={() => {}} />);
    fireEvent.change(document.getElementById('edit-challenge-ends'), { target: { value: '2024-01-01' } });
    fireEvent.click(screen.getByText('Save changes'));
    expect(await screen.findByText('The last day comes after the first.')).toBeTruthy();
    expect(updateChallenge).not.toHaveBeenCalled();
    fireEvent.change(document.getElementById('edit-challenge-ends'), { target: { value: '2026-06-30' } });
    fireEvent.click(screen.getByText('Save changes'));
    expect(await screen.findByText('Too long a challenge.')).toBeTruthy();
  });

  it('deletes it after confirming, then goes to your challenges', async () => {
    await keepList([challenge(), challenge({ id: 'ch-2', title: 'Summer of landmarks' })]);
    getMyChallenges.mockReturnValue(new Promise(() => {}));
    deleteChallenge.mockResolvedValue({});
    inPage(<ChallengeSettingsCard challenge={challenge({ title: 'two years on the road' })} onChanged={() => {}} />);
    // 19 Dec 2026, the user's wishes: "Edit the challenge", the delete button named for it, on the
    // save button's row (delete at one end, save at the other), never on a row of its own
    expect(document.getElementById('challenge-settings-heading').textContent).toBe('Edit the challenge');
    const row = document.querySelector('[data-challenge-settings-buttons]');
    expect([...row.querySelectorAll('button')].map((button) => button.textContent)).toEqual(['Delete Two years on the road', 'Save changes']);
    expect(row.closest('form')).not.toBeNull();
    fireEvent.click(screen.getByText('Delete Two years on the road'));
    // The question takes the row's place
    expect(document.querySelector('[data-challenge-settings-buttons]')).toBeNull();
    expect(screen.getByText('Delete “Two years on the road” for everyone in it? It can’t be undone.')).toBeTruthy();
    fireEvent.click(screen.getByText('Keep it'));
    expect(deleteChallenge).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Delete Two years on the road'));
    fireEvent.click(screen.getByText('Delete it'));
    await waitFor(() => expect(elsewhere()?.getAttribute('data-elsewhere')).toBe('/challenges'));
    expect(deleteChallenge).toHaveBeenCalledWith('ch-1');
    // Off the kept list before the challenges page opens, and the list asked for again
    expect(keptList().map((c) => c.id)).toEqual(['ch-2']);
    expect(getMyChallenges).toHaveBeenCalledTimes(2);
  });
});

describe('ChallengeDetail', () => {
  it('with nothing known, draws its top saying it’s opening, then the challenge with its one h1 and leaderboard', async () => {
    getChallenge.mockResolvedValue({ challenge: challenge() });
    const { container } = inPage(<ChallengeDetail challengeId='ch-1' />);
    // 19 Dec 2026, the user's wish: the page drawn at once, never a page of spinner
    expect(container.querySelector('[data-challenges-hero] h1').textContent).toContain('Opening the challenge…');
    expect(container.querySelector('[data-challenges-print]')).toBeTruthy();
    expect(container.querySelector('#challenge-board-heading')).toBeTruthy();
    expect(container.querySelector('[data-list-loading="leaderboard"]').textContent).toContain('Loading the leaderboard…');
    await waitFor(() => expect(container.querySelector('h1')?.textContent).toContain('Two years on the road'));
    expect(container.querySelector('[data-list-loading]')).toBeNull();
    expect(getChallenge).toHaveBeenCalledWith('ch-1');
    expect(container.querySelectorAll('h1').length).toBe(1);
    expect(container.textContent).toMatch(/New countries, 1 Jan\w* 2025 to 31 Dec\w* 2026\. First to 10\./);
    expect(container.querySelector('ol[aria-label="Leaderboard"]').querySelectorAll('li').length).toBe(2);
    expect(container.querySelector('#challenge-invite-heading')).toBeTruthy();
    expect(container.querySelector('#challenge-my-map-heading')).toBeTruthy();
    // Not the starter: no settings
    expect(container.querySelector('#challenge-settings-heading')).toBeNull();
    // 19 Dec 2026, the user's wish: the challenges page's top, its status over its title, the
    // prints under them, then the cards three quarters of its width from xl, all of it but 2rem a
    // side from lg to xl (25 Dec 2026, the user: "all the other pages need to match these width
    // changes to the main content on the home page")
    const hero = container.querySelector('[data-challenges-hero]');
    expect(hero.querySelector('h1').id).toBe('challenge-page-heading');
    expect(hero.textContent).toContain('On now');
    expect(hero.querySelectorAll('[data-challenges-print]')).toHaveLength(4);
    const width = container.querySelector('[data-challenge-content]').className.split(' ');
    expect(width).toEqual(expect.arrayContaining(['lg:w-[calc(100%-4rem)]', 'xl:w-3/4']));
    expect(width).not.toContain('lg:w-3/4');
  });

  // 19 Dec 2026, the user's wish: "always capitalise the first letter of the name"
  it('titles the page with the name’s first letter a capital', async () => {
    getChallenge.mockResolvedValue({ challenge: challenge({ title: 'sdacs', youStartedIt: true }) });
    const { container } = inPage(<ChallengeDetail challengeId='ch-1' />);
    await waitFor(() => expect(container.querySelector('h1')?.textContent).toBe('Sdacs'));
  });

  it('gives the starter the settings, but not while unverified', async () => {
    getChallenge.mockResolvedValue({ challenge: challenge({ youStartedIt: true }) });
    const first = inPage(<ChallengeDetail challengeId='ch-1' />);
    await waitFor(() => expect(first.container.querySelector('#challenge-settings-heading')).toBeTruthy());
    expect(screen.getByText('Make a new link')).toBeTruthy();
    first.unmount();
    useMustVerifyEmail.mockReturnValue(true);
    const second = inPage(<ChallengeDetail challengeId='ch-1' />);
    await waitFor(() => expect(second.container.querySelector('h1')).toBeTruthy());
    expect(second.container.querySelector('#challenge-settings-heading')).toBeNull();
    expect(screen.queryByText('Make a new link')).toBeNull();
  });

  it('a finished challenge has no invite card', async () => {
    getChallenge.mockResolvedValue({ challenge: challenge({ status: 'ENDED', target: null }) });
    const { container } = inPage(<ChallengeDetail challengeId='ch-1' />);
    await waitFor(() => expect(container.querySelector('h1')).toBeTruthy());
    expect(container.textContent).toContain('Finished');
    expect(container.textContent).toMatch(/31 Dec\w* 2026\./);
    expect(container.querySelector('#challenge-invite-heading')).toBeNull();
  });

  // 19 Dec 2026, the user's wish: "they should just load and then wait for the stuff to populate"
  it('draws its top at once from the kept challenges list, the leaderboard and the other cards filling in', async () => {
    await keepList([{ ...challenge(), counting: true, myCount: 2, memberCount: 3 }]);
    let answer;
    getChallenge.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    const { container } = inPage(<ChallengeDetail challengeId='ch-1' />);
    const hero = container.querySelector('[data-challenges-hero]');
    expect(hero.querySelector('h1').textContent).toContain('Two years on the road');
    expect(hero.textContent).toContain('On now');
    expect(container.textContent).toMatch(/New countries, 1 Jan\w* 2025 to 31 Dec\w* 2026\. First to 10\./);
    expect(container.querySelector('[data-list-loading="leaderboard"]')).toBeTruthy();
    expect(container.querySelector('#challenge-my-map-heading')).toBeNull();
    await act(async () => answer({ challenge: challenge() }));
    expect(container.querySelector('[data-list-loading]')).toBeNull();
    expect(container.querySelector('ol[aria-label="Leaderboard"]').querySelectorAll('li').length).toBe(2);
    expect(container.querySelector('#challenge-my-map-heading')).toBeTruthy();
    expect(container.querySelectorAll('h1').length).toBe(1);
  });

  it('shows a challenge opened before at once, whole, and checks it quietly', async () => {
    getChallenge.mockResolvedValue({ challenge: challenge() });
    const first = inPage(<ChallengeDetail challengeId='ch-1' />);
    await waitFor(() => expect(first.container.querySelector('ol[aria-label="Leaderboard"]')).toBeTruthy());
    first.unmount();
    let answer;
    getChallenge.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    const { container } = inPage(<ChallengeDetail challengeId='ch-1' />);
    expect(container.querySelector('[data-list-loading]')).toBeNull();
    expect(container.querySelector('ol[aria-label="Leaderboard"]').querySelectorAll('li').length).toBe(2);
    expect(getChallenge).toHaveBeenCalledTimes(2);
    await act(async () => answer({ challenge: challenge({ members: [member({ name: 'Charlie', isYou: true })] }) }));
    expect(container.querySelector('ol[aria-label="Leaderboard"]').querySelectorAll('li').length).toBe(1);
  });

  it('a challenge gone (the quiet check’s 404) shows the error over its kept copy; another failure keeps the copy', async () => {
    getChallenge.mockResolvedValue({ challenge: challenge() });
    const first = inPage(<ChallengeDetail challengeId='ch-1' />);
    await waitFor(() => expect(first.container.querySelector('ol[aria-label="Leaderboard"]')).toBeTruthy());
    first.unmount();
    getChallenge.mockRejectedValue(failure('Offline.'));
    const second = inPage(<ChallengeDetail challengeId='ch-1' />);
    await act(async () => {});
    expect(second.container.querySelector('ol[aria-label="Leaderboard"]')).toBeTruthy();
    expect(screen.queryByText('Offline.')).toBeNull();
    second.unmount();
    getChallenge.mockRejectedValue(Object.assign(failure('Challenge not found.'), { response: { status: 404 } }));
    inPage(<ChallengeDetail challengeId='ch-1' />);
    expect(await screen.findByText('Challenge not found.')).toBeTruthy();
  });

  it('leaving or deleting a challenge forgets its kept copy', async () => {
    getChallenge.mockResolvedValue({ challenge: challenge() });
    const first = inPage(<ChallengeDetail challengeId='ch-1' />);
    await waitFor(() => expect(recall('challenge:ch-1', FOR_THE_VISIT)).toBeTruthy());
    first.unmount();
    await challengesChanged('ch-1');
    expect(recall('challenge:ch-1', FOR_THE_VISIT)).toBeNull();
  });

  it('an error keeps an h1 and links back to your challenges', async () => {
    getChallenge.mockRejectedValue(failure('Challenge not found.'));
    const { container } = inPage(<ChallengeDetail challengeId='ch-1' />);
    expect(await screen.findByText('Challenge not found.')).toBeTruthy();
    expect(container.querySelector('h1').textContent).toContain('Challenge');
    expect(screen.getByText('Your challenges').getAttribute('href')).toBe('/challenges');
  });
});
