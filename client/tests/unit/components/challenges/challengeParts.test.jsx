// The challenge page's new parts (docs/history/HISTORY.md job 23): "since you last looked", a list's things,
// the photos added as proof, what of yours has no photo, the leaderboard's gains and photo counts,
// a finished challenge's celebration and marking it seen, the map's note and the site bar's dot.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import ChallengeNews from '@/components/challenges/ChallengeNews';
import ChallengeThings from '@/components/challenges/ChallengeThings';
import ChallengeProofs from '@/components/challenges/ChallengeProofs';
import ChallengeUnproved from '@/components/challenges/ChallengeUnproved';
import ChallengeLeaderboard from '@/components/challenges/ChallengeLeaderboard';
import ChallengeDetail from '@/components/challenges/ChallengeDetail';
import ChallengeNewsTag from '@/components/challenges/ChallengeNewsTag';
import { deleteChallengeProof, getChallenge, getMyChallenges, markChallengeSeen } from '@/api/challengesApi';
import { challengeNewsNow, listHasNews, setChallengeNews } from '@/utils/challenges/challengeNews';
import { challengeCardOptions } from '@/utils/shareCard/cardOptions';
import { clearPanelCache } from '@/utils/data/panelCache';
import { renderPage } from '../../pages/renderPage';

vi.mock('@/api/challengesApi', () => ({
  getChallenge: vi.fn(),
  getMyChallenges: vi.fn(),
  markChallengeSeen: vi.fn(() => Promise.resolve(null)),
  deleteChallengeProof: vi.fn(),
  addChallengeProof: vi.fn(),
  finishChallenge: vi.fn(),
  updateChallenge: vi.fn(),
  deleteChallenge: vi.fn(),
  leaveChallenge: vi.fn(),
  resetChallengeLink: vi.fn(),
  setMyChallengeMap: vi.fn(),
}));
vi.mock('@/api/travelApi', () => ({ getMyMaps: vi.fn(() => Promise.resolve({ maps: [] })) }));
vi.mock('@/hooks/useViewerDistanceUnit', () => ({ default: () => 'km' }));
vi.mock('@/hooks/useMustVerifyEmail', () => ({ default: vi.fn(() => false) }));

const member = (over) => ({ name: 'Jo', rank: 1, count: 3, provedCount: 3, isYou: false, startedIt: false, counting: true, reachedTarget: false, medal: null, gain: null, ...over });
const challenge = (over = {}) => ({
  id: 'ch-1',
  title: 'Most landmarks ever',
  status: 'RUNNING',
  measure: 'LANDMARKS',
  startsOn: null,
  endsOn: null,
  allTime: true,
  target: null,
  aim: null,
  photosOnly: false,
  settled: false,
  joinCode: 'CHA2-YR5R-DTRP',
  memberLimit: 50,
  youStartedIt: false,
  myMap: { id: 'm-own', name: 'My map' },
  members: [member({ name: 'Charlie', isYou: true, count: 4, provedCount: 2 }), member({ name: 'Sam', rank: 2, count: 1 })],
  news: null,
  items: null,
  proofs: [],
  unproved: { total: 0, items: [] },
  result: null,
  ...over,
});
const inPage = (element) => renderPage(element, { path: '/challenges/ch-1' });

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  setChallengeNews(false);
  getMyChallenges.mockResolvedValue({ challenges: [] });
});

describe('ChallengeNews', () => {
  it('says what changed since you last looked, and nothing when nothing did', () => {
    const news = { since: '2027-01-10T00:00:00.000Z', rankBefore: 3, rankNow: 2, gains: [{ name: 'Sam', isYou: false, gain: 2 }], joined: ['Jo'], newProofs: 1 };
    const { container, rerender } = render(<ChallengeNews challenge={challenge({ news })} unit='km' />);
    const lines = [...container.querySelectorAll('[data-news-line]')].map((li) => li.textContent);
    expect(lines).toEqual(['You moved up to 2nd', 'Sam: +2 landmarks', 'Jo joined', '1 new photo']);
    expect(container.querySelector('h3').textContent).toContain('Since you last looked');
    rerender(<ChallengeNews challenge={challenge()} unit='km' />);
    expect(container.querySelector('[data-challenge-news]')).toBeNull();
  });
});

describe('ChallengeLeaderboard', () => {
  it('shows each gain since you last looked and how much has a photo', () => {
    const { container } = render(
      <ChallengeLeaderboard challenge={challenge()} members={[member({ name: 'Charlie', isYou: true, count: 4, provedCount: 2, gain: 2 }), member({ name: 'Sam', rank: 2, count: 1, provedCount: 1 })]} />,
    );
    const rows = container.querySelectorAll('li');
    expect(rows[0].querySelector('[data-leaderboard-gain]').textContent).toBe('+2 since you last looked');
    expect(rows[0].textContent).toContain('2 with a photo');
    expect(rows[1].textContent).toContain('All with a photo');
  });

  it('shows a settled challenge’s own medals, none for a place the server gave none', () => {
    const settled = challenge({ settled: true });
    const { container } = render(
      <ChallengeLeaderboard challenge={settled} members={[member({ name: 'A', medal: 'GOLD' }), member({ name: 'B', rank: 2, count: 2, medal: null })]} />,
    );
    expect([...container.querySelectorAll('li')].map((li) => li.getAttribute('data-leaderboard-row'))).toEqual(['gold', 'rest']);
  });
});

describe('ChallengeThings', () => {
  const items = [
    { id: 'rally', title: 'The Mongol Rally', oneShotKey: null, doneByYou: true, doneCount: 2 },
    { id: 'zip', title: 'A zipline', oneShotKey: null, doneByYou: false, doneCount: 0 },
    { id: 'jump', title: 'A skydive', oneShotKey: 'skydive', doneByYou: false, doneCount: 1 },
  ];

  it('marks what you’ve done, how many have, and ticks the rest off with a photo', () => {
    const onTick = vi.fn();
    const { container } = inPage(<ChallengeThings challenge={challenge({ measure: 'CHECKLIST', items })} canTick onTick={onTick} />);
    const rows = container.querySelectorAll('[data-challenge-thing-row]');
    expect([...rows].map((r) => r.getAttribute('data-challenge-thing-row'))).toEqual(['done', 'todo', 'todo']);
    expect(rows[0].textContent).toContain('2 of 2 done');
    expect(rows[1].textContent).toContain('Nobody yet');
    fireEvent.click(screen.getByRole('button', { name: 'Tick off A zipline with a photo' }));
    expect(onTick).toHaveBeenCalledWith(items[1]);
    // One of Life's One Shots ticks itself: its link opens it on your map
    const link = rows[2].querySelector('[data-challenge-thing-one-shot]');
    expect(link.getAttribute('href')).toBe('/maps/m-own');
  });

  it('offers no ticking when it can’t take results', () => {
    const { container } = inPage(<ChallengeThings challenge={challenge({ measure: 'CHECKLIST', items })} canTick={false} onTick={() => {}} />);
    expect(container.querySelector('button')).toBeNull();
  });
});

describe('ChallengeProofs', () => {
  const proof = (over) => ({
    id: 'p1',
    name: 'Sam',
    isYou: false,
    itemId: 'rally',
    amount: null,
    note: 'Made it',
    addedAt: '2027-02-01T00:00:00.000Z',
    photo: { id: 'ph1', caption: null, width: 800, height: 600, thumbUrl: '/t.webp', displayUrl: '/d.webp', takenOn: '2027-01-30' },
    ...over,
  });

  it('shows each photo with who added it, the thing or the number, and their words', () => {
    const c = challenge({ measure: 'CHECKLIST', items: [{ id: 'rally', title: 'The Mongol Rally' }], proofs: [proof()] });
    const { container } = render(<ChallengeProofs challenge={c} onChanged={() => {}} />);
    const card = container.querySelector('[data-challenge-proof]');
    expect(card.textContent).toContain('Sam: The Mongol Rally');
    expect(card.textContent).toContain('“Made it”');
    expect(card.textContent).toContain('Taken 30 Jan 2027');
    expect(card.querySelector('img').getAttribute('src')).toBe('/d.webp');
    // Someone else's, not the starter: no way to take it off
    expect(card.querySelector('button')).toBeNull();
  });

  it('lets you take your own off, the board as it now is', async () => {
    const onChanged = vi.fn();
    deleteChallengeProof.mockResolvedValue({ challenge: challenge() });
    const c = challenge({ measure: 'OWN_RESULTS', resultName: 'dives', proofs: [proof({ isYou: true, itemId: null, amount: 3 })] });
    render(<ChallengeProofs challenge={c} onChanged={onChanged} />);
    expect(screen.getByText('You: +3 dives')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Take off your photo for +3 dives' }));
    await waitFor(() => expect(onChanged).toHaveBeenCalled());
    expect(deleteChallengeProof).toHaveBeenCalledWith('ch-1', 'p1');
  });

  it('says so when there are none yet', () => {
    render(<ChallengeProofs challenge={challenge({ measure: 'OWN_RESULTS' })} onChanged={() => {}} />);
    expect(screen.getByText(/No photos yet/)).toBeTruthy();
  });
});

describe('ChallengeUnproved', () => {
  it('asks for a photo of each, each a link to where its photo goes', () => {
    const unproved = {
      total: 4,
      items: [
        { kind: 'country', code: 'JP', name: null },
        { kind: 'landmark', landmarkId: 'lm-1', code: 'IT', name: 'Colosseum' },
        { kind: 'trip', tripId: 't1', name: 'Rome' },
      ],
    };
    const { container } = inPage(<ChallengeUnproved challenge={challenge({ unproved })} />);
    expect(container.querySelector('h3').textContent).toContain('4 of your landmarks have no photo yet');
    const links = [...container.querySelectorAll('[data-unproved] a')].map((a) => [a.textContent, a.getAttribute('href')]);
    expect(links).toEqual([
      ['Japan', '/maps/m-own'],
      ['Colosseum', '/maps/m-own'],
      ['Rome', '/trips/t1'],
    ]);
    expect(container.textContent).toContain('And 1 more.');
  });

  it('lays the list out in as many columns as fit, never a fixed two', () => {
    const unproved = { total: 1, items: [{ kind: 'country', code: 'JP', name: null }] };
    const { container } = inPage(<ChallengeUnproved challenge={challenge({ unproved })} />);
    const list = container.querySelector('[data-unproved-list]').className.split(' ');
    expect(list).toContain('grid-cols-[repeat(auto-fill,minmax(min(100%,11rem),1fr))]');
    expect(list).not.toContain('sm:grid-cols-2');
  });

  it('shows nothing when everything has a photo', () => {
    const { container } = inPage(<ChallengeUnproved challenge={challenge()} />);
    expect(container.querySelector('[data-challenge-unproved]')).toBeNull();
  });
});

describe('ChallengeDetail', () => {
  it('marks what you’ve seen once the server’s answer is in', async () => {
    getChallenge.mockResolvedValue({ challenge: challenge({ news: { since: '2027-01-10T00:00:00.000Z', rankBefore: 2, rankNow: 1, gains: [], joined: [], newProofs: 0 } }) });
    const { container } = inPage(<ChallengeDetail challengeId='ch-1' />);
    await waitFor(() => expect(container.querySelector('[data-challenge-news]')).toBeTruthy());
    await waitFor(() => expect(markChallengeSeen).toHaveBeenCalledWith('ch-1'));
  });

  it('celebrates a medal not yet seen, and marks it seen once closed', async () => {
    const result = { rank: 1, count: 4, medal: 'GOLD', memberCount: 2, seen: false };
    getChallenge.mockResolvedValue({ challenge: challenge({ settled: true, status: 'ENDED', result }) });
    inPage(<ChallengeDetail challengeId='ch-1' />);
    const dialog = await screen.findByRole('dialog', { name: 'You won Most landmarks ever!' });
    expect(dialog.querySelector('[data-challenge-won="GOLD"]')).toBeTruthy();
    expect(markChallengeSeen).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Carry on'));
    await waitFor(() => expect(markChallengeSeen).toHaveBeenCalledWith('ch-1'));
    expect(document.querySelector('[data-challenge-result="GOLD"]').textContent).toContain('You won!');
  });

  it('gives a list its things, and own results their button', async () => {
    getChallenge.mockResolvedValue({ challenge: challenge({ measure: 'OWN_RESULTS', resultName: 'dives' }) });
    const { container } = inPage(<ChallengeDetail challengeId='ch-1' />);
    await waitFor(() => expect(container.querySelector('[data-challenge-proofs-card]')).toBeTruthy());
    expect(screen.getByText('Add a result')).toBeTruthy();
  });
});

describe('a medal’s share card', () => {
  it('shows the medal, the place and the score; none without a medal', () => {
    const card = challengeCardOptions(challenge({ result: { rank: 1, count: 12, medal: 'GOLD', memberCount: 6 } }));
    expect(card).toMatchObject({ medal: 'gold', title: 'Most landmarks ever', kicker: 'Challenge won' });
    expect(card.shareText).toContain('12 landmarks');
    expect(challengeCardOptions(challenge({ result: { rank: 4, count: 1, medal: null, memberCount: 6 } }))).toBeNull();
  });
});

describe('news elsewhere: the site bar’s dot and the map’s note', () => {
  it('knows a list has news: a change since you last looked, or a result not yet seen', () => {
    expect(listHasNews([{ news: null }, { news: { rankBefore: 1, rankNow: 2 } }])).toBe(true);
    expect(listHasNews([{ news: null, medal: 'GOLD', resultSeen: false }])).toBe(true);
    expect(listHasNews([{ news: null, medal: 'GOLD', resultSeen: true }])).toBe(false);
    expect(listHasNews(null)).toBe(false);
  });

  it('sets the bar’s dot as the list arrives', async () => {
    getMyChallenges.mockResolvedValue({ challenges: [{ id: 'ch-1', title: 'x', news: { rankBefore: 2, rankNow: 1 }, myRank: 1 }] });
    inPage(<ChallengeNewsTag />);
    await waitFor(() => expect(challengeNewsNow()).toBe(true));
  });

  it('puts a note on the map for a challenge with news, opening it; closed, it goes', async () => {
    getMyChallenges.mockResolvedValue({ challenges: [{ id: 'ch-1', title: 'most countries 2027', news: { rankBefore: 3, rankNow: 2 }, myRank: 2 }] });
    const { container } = inPage(<ChallengeNewsTag />);
    const note = await waitFor(() => {
      const found = container.querySelector('[data-challenge-note="ch-1"]');
      expect(found).toBeTruthy();
      return found;
    });
    expect(note.textContent).toContain('You’re 2nd in Most countries 2027');
    expect(note.querySelector('a').getAttribute('href')).toBe('/challenges/ch-1');
    await act(async () => fireEvent.click(screen.getByRole('button', { name: 'Close: friends challenge news' })));
    expect(container.querySelector('[data-challenge-note]')).toBeNull();
  });
});
