// Vs mode's cards (26 Nov 2026; docs/API.md "Vs mode")
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import VsBadges from '@/components/vs/VsBadges';
import VsCategories from '@/components/vs/VsCategories';
import VsCreateCard from '@/components/vs/VsCreateCard';
import VsDetail from '@/components/vs/VsDetail';
import VsInviteCard from '@/components/vs/VsInviteCard';
import VsListCard from '@/components/vs/VsListCard';
import VsMedal from '@/components/vs/VsMedal';
import VsMedalTable from '@/components/vs/VsMedalTable';
import VsMyMapCard from '@/components/vs/VsMyMapCard';
import VsSettingsCard from '@/components/vs/VsSettingsCard';
import { createVsGroup, deleteVsGroup, getMyVsGroups, getVsGroup, leaveVsGroup, renameVsGroup, resetVsLink, setMyVsMap } from '@/api/vsApi';
import { getMyMaps } from '@/api/travelApi';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import { VS_CATEGORIES } from '@/utils/vs/vsRules';
import { medalUrl } from '@/utils/achievements/medalArt';
import { elsewhere, renderPage } from '../../pages/renderPage';

// The sender's first name goes in the share dialog's message
vi.mock('@/auth/AuthContext', async (importOriginal) => ({ ...(await importOriginal()), useAuth: () => ({ user: { name: 'Charlie Reid' } }) }));
vi.mock('@/api/vsApi', () => ({
  createVsGroup: vi.fn(),
  deleteVsGroup: vi.fn(),
  getMyVsGroups: vi.fn(),
  getVsGroup: vi.fn(),
  leaveVsGroup: vi.fn(),
  renameVsGroup: vi.fn(),
  resetVsLink: vi.fn(),
  setMyVsMap: vi.fn(),
}));
vi.mock('@/api/travelApi', () => ({ getMyMaps: vi.fn() }));
vi.mock('@/hooks/useMustVerifyEmail', () => ({ default: vi.fn(() => false) }));
// The share picture's dialog: what it was handed
vi.mock('@/components/map/lazyMapPanels', () => ({
  ShareCardDialog: ({ card, title, onClose }) => (
    <div data-share-dialog={title}>
      {card.shareText}
      <button type='button' onClick={onClose}>
        Close it
      </button>
    </div>
  ),
}));

const MAPS = [
  { id: 'm-own', name: 'My map', role: 'OWNER' },
  { id: 'm-edit', name: 'Our trips', role: 'EDITOR' },
  { id: 'm-view', name: 'Their map', role: 'VIEWER' },
];

const values = (n) => Object.fromEntries(VS_CATEGORIES.map((c) => [c, n]));
const medals = (medal) => Object.fromEntries(VS_CATEGORIES.map((c) => [c, medal]));
const member = (over) => ({
  name: 'Jo',
  isYou: false,
  startedIt: false,
  counting: true,
  values: values(1),
  badges: [],
  medals: medals(null),
  gold: 0,
  silver: 0,
  bronze: 0,
  place: 1,
  ...over,
});
const group = (over = {}) => ({
  id: 'vs-1',
  title: 'Who has travelled most?',
  joinCode: 'VS22-FRND-8MAX',
  youStartedIt: false,
  myMap: { id: 'm-own', name: 'My map' },
  categories: VS_CATEGORIES,
  memberLimit: 8,
  members: [
    member({ name: 'Charlie', isYou: true, values: values(5), medals: medals('gold'), gold: 10, place: 1, badges: ['first-steps', 'globetrotter'] }),
    member({ name: 'Sam', startedIt: true, values: values(2), medals: medals('silver'), silver: 10, place: 2, badges: ['first-steps'] }),
  ],
  ...over,
});
const failure = (message) => Object.assign(new Error('no'), { friendlyMessage: message });

beforeEach(() => {
  vi.clearAllMocks();
  getMyMaps.mockResolvedValue({ maps: MAPS });
  useMustVerifyEmail.mockReturnValue(false);
});

describe('VsMedal', () => {
  it('is a named disc in its metal, or nothing', () => {
    const { container, rerender } = render(<VsMedal medal='silver' />);
    expect(screen.getByRole('img').getAttribute('aria-label')).toBe('Silver');
    expect(container.querySelector('[data-medal="silver"]')).not.toBeNull();
    // The site's medal (19 Dec 2026), its disc alone, hidden from screen readers under the name
    const art = container.querySelector('[data-medal="silver"] img[data-medal-art="silver"]');
    expect(art.getAttribute('aria-hidden')).toBe('true');
    expect(art.getAttribute('src')).toBe(medalUrl('silver', { ribbon: false }));
    rerender(<VsMedal medal={null} />);
    expect(container.innerHTML).toBe('');
  });
});

describe('VsMedalTable', () => {
  it('lists everyone by place with their medals, someone with no map last', () => {
    const { container } = render(
      <VsMedalTable
        members={[
          member({ name: 'Zed', counting: false, values: null, place: null }),
          member({ name: 'Sam', silver: 3, place: 2 }),
          member({ name: 'Charlie', isYou: true, gold: 4, bronze: 1, place: 1 }),
        ]}
      />,
    );
    const rows = [...container.querySelectorAll('[data-vs-member]')].map((tr) => [...tr.querySelectorAll('td')].map((td) => td.textContent));
    expect(rows).toEqual([
      ['1st', 'Charlie (you)', '4', '0', '1'],
      ['2nd', 'Sam', '0', '3', '0'],
      ['–', 'ZedNo map counting', '0', '0', '0'],
    ]);
    expect([...container.querySelectorAll('thead [data-medal]')].map((m) => m.getAttribute('aria-label'))).toEqual(['Gold', 'Silver', 'Bronze']);
    // 21 Dec 2026, the user's wish ("now this page need style updates"): the first three's places
    // with their medal, your row marked
    expect([...container.querySelectorAll('[data-vs-place] img')].map((img) => img.getAttribute('src'))).toEqual([medalUrl('gold', { ribbon: false }), medalUrl('silver', { ribbon: false })]);
    expect(container.querySelector('[data-you]').getAttribute('data-vs-member')).toBe('Charlie');
  });
});

describe('VsCategories', () => {
  it('puts two people head to head, every category with its numbers and medals', () => {
    const { container } = render(<VsCategories categories={VS_CATEGORIES} members={group().members} />);
    expect(container.querySelector('[data-vs-head-to-head]')).not.toBeNull();
    const sections = container.querySelectorAll('[data-vs-category]');
    expect(sections).toHaveLength(VS_CATEGORIES.length);
    const distance = container.querySelector('[data-vs-category="distanceKm"]');
    expect(distance.querySelector('h3').textContent).toBe('Distance travelled');
    expect(distance.textContent).toContain('5 km');
    expect(distance.textContent).toContain('2 km');
    expect([...distance.querySelectorAll('[data-medal]')].map((m) => m.getAttribute('data-medal'))).toEqual(['gold', 'silver']);
    expect(container.textContent).toContain('Charlie (you)');
    // On one ticket, facing each other over a "Vs" stamp, each category with its icon
    expect(container.querySelector('[data-vs-head-to-head]').className).toContain('stub-ticket');
    expect(container.querySelector('[data-vs-stamp-versus]').textContent).toBe('Vs');
    expect(distance.querySelector('h3 svg')).not.toBeNull();
  });

  it('ranks three or more in each category, ties sharing a place, leaving out anyone with no map', () => {
    const members = [
      member({ name: 'Charlie', isYou: true, values: { ...values(1), countries: 4 }, medals: { ...medals(null), countries: 'gold' } }),
      member({ name: 'Sam', values: { ...values(1), countries: 2 } }),
      member({ name: 'Jo', values: { ...values(1), countries: 2 } }),
      member({ name: 'Zed', counting: false, values: null }),
    ];
    const { container } = render(<VsCategories categories={['countries']} members={members} />);
    expect(container.querySelector('[data-vs-head-to-head]')).toBeNull();
    const items = [...container.querySelectorAll('[data-vs-category="countries"] li')].map((li) => li.textContent);
    expect(items).toEqual(['1stCharlie (you)4', '2ndJo2', '2ndSam2']);
    // Each category a ticket of its own
    expect(container.querySelector('[data-vs-category="countries"]').className).toContain('stub-ticket');
  });
});

describe('VsBadges', () => {
  it('lists the badges only some have, with who, and counts the ones everyone has', () => {
    const { container } = render(<VsBadges members={group().members} />);
    expect(container.textContent).toContain('1 badge you all have');
    const items = [...container.querySelectorAll('[data-vs-badge]')];
    expect(items.map((li) => li.getAttribute('data-vs-badge'))).toEqual(['globetrotter']);
    expect(items[0].textContent).toContain('Only you');
    expect(items[0].querySelector('svg')).not.toBeNull();
    expect(container.querySelector('[data-vs-badges]').className).toContain('stub-ticket');
  });

  it('waits for a friend, and says when everyone has the same', () => {
    const { container, rerender } = render(<VsBadges members={[group().members[0]]} />);
    expect(container.textContent).toContain('Once a friend joins');
    rerender(<VsBadges members={[member({ name: 'A', badges: ['first-steps'] }), member({ name: 'B', badges: ['first-steps'] })]} />);
    expect(container.textContent).toBe('You all have the same badge.');
  });

  it('shows twelve, then all', () => {
    const many = Array.from({ length: 14 }, (_, i) => `collect-p${i}-gold`);
    render(<VsBadges members={[member({ name: 'A', badges: many }), member({ name: 'B' })]} />);
    expect(document.querySelectorAll('[data-vs-badge]')).toHaveLength(12);
    fireEvent.click(screen.getByText('Show all 14'));
    expect(document.querySelectorAll('[data-vs-badge]')).toHaveLength(14);
  });
});

describe('VsListCard', () => {
  it('lists the comparisons you’re in, each a link', async () => {
    getMyVsGroups.mockResolvedValue({
      groups: [
        { id: 'vs-1', title: 'The gang', memberCount: 3, youStartedIt: true, hasMap: true },
        { id: 'vs-2', title: 'Work', memberCount: 1, youStartedIt: false, hasMap: false },
      ],
    });
    renderPage(<VsListCard />);
    const link = await screen.findByText('The gang');
    expect(link.getAttribute('href')).toBe('/travel-showdown/vs-1');
    // Each a ticket (21 Dec 2026, the user's wish: the challenges list's look), the whole ticket
    // pressing its link, who's in it, who started it and your map as fields
    const fields = (id) => [...document.querySelectorAll(`[data-vs-group="${id}"] [data-vs-field] dd`)].map((dd) => dd.textContent);
    expect(document.querySelector('[data-vs-group="vs-1"]').className).toContain('stub-ticket');
    expect(link.className).toContain('after:absolute');
    expect(fields('vs-1')).toEqual(['3 of 8', 'You', 'Counting']);
    expect(fields('vs-2')).toEqual(['1 of 8', 'A friend', 'None counting']);
    expect(document.querySelector('#your-vs-heading').textContent).toBe('Your comparisons');
  });

  it('shows a blank ticket when there are none, whose button goes to the start form, or says they couldn’t load', async () => {
    getMyVsGroups.mockResolvedValue({ groups: [] });
    const onStart = vi.fn();
    const { unmount } = renderPage(<VsListCard onStart={onStart} />);
    expect(await screen.findByText(/None yet/)).toBeTruthy();
    expect(document.querySelector('[data-vs-none]').className).toContain('stub-ticket');
    fireEvent.click(screen.getByText('Start a comparison'));
    expect(onStart).toHaveBeenCalled();
    unmount();
    getMyVsGroups.mockRejectedValue(failure('Offline.'));
    renderPage(<VsListCard />);
    expect((await screen.findByRole('alert')).textContent).toBe('Offline.');
  });
});

describe('VsCreateCard', () => {
  it('starts one with the map that counts, then opens it', async () => {
    createVsGroup.mockResolvedValue({ group: { id: 'vs-new' } });
    renderPage(<VsCreateCard />, { path: '/travel-showdown' });
    const select = await screen.findByLabelText('The map that counts for you');
    await waitFor(() => expect(select.value).toBe('m-own'));
    expect([...select.querySelectorAll('option')].map((o) => o.value).filter(Boolean)).toEqual(['m-own', 'm-edit']);
    fireEvent.change(select, { target: { value: 'm-edit' } });
    fireEvent.change(screen.getByLabelText('Title'), { target: { value: ' The gang ' } });
    fireEvent.click(screen.getByText('Start the comparison'));
    await waitFor(() => expect(elsewhere().getAttribute('data-elsewhere')).toBe('/travel-showdown/vs-new'));
    expect(createVsGroup).toHaveBeenCalledWith({ title: 'The gang', mapId: 'm-edit' });
  });

  it('is on the site’s boarding pass, as the challenges page’s start form', () => {
    // 21 Dec 2026, the user's wish: "this page needs its containers updated as well to match the style"
    renderPage(<VsCreateCard />, { path: '/travel-showdown' });
    const section = document.querySelector('section[data-vs-start]');
    expect(section.getAttribute('aria-labelledby')).toBe('vs-create-heading');
    expect(section.querySelector('h2#vs-create-heading').textContent).toBe('Start a comparison');
  });

  it('uses the usual title when none is typed, and says why it failed', async () => {
    createVsGroup.mockRejectedValue(failure('You’re in 30 comparisons.'));
    renderPage(<VsCreateCard />, { path: '/travel-showdown' });
    await waitFor(() => expect(screen.getByLabelText('The map that counts for you').value).toBe('m-own'));
    fireEvent.click(screen.getByText('Start the comparison'));
    expect((await screen.findByRole('alert')).textContent).toBe('You’re in 30 comparisons.');
    expect(createVsGroup).toHaveBeenCalledWith({ title: 'Who has travelled most?', mapId: 'm-own' });
  });

  it('asks an unverified address to verify first', () => {
    renderPage(<VsCreateCard locked />, { path: '/travel-showdown' });
    expect(screen.getByText('Verify your email address to start one.')).toBeTruthy();
    expect(screen.queryByText('Start the comparison')).toBeNull();
  });
});

describe('VsInviteCard', () => {
  it('shows the link and how many are in, and copies it', async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', { value: { writeText }, configurable: true });
    render(<VsInviteCard group={group()} onChanged={vi.fn()} />);
    expect(screen.getByLabelText('Join link').value).toBe(`${window.location.origin}/travel-showdown/join/VS22-FRND-8MAX`);
    expect(document.querySelector('[data-vs-count]').textContent).toMatch(/^2 of 8 in\./);
    // The copy icon inside the field
    fireEvent.click(screen.getByLabelText('Join link').parentElement.querySelector('[data-share-link-copy]'));
    await waitFor(() => expect(writeText).toHaveBeenCalledWith(`${window.location.origin}/travel-showdown/join/VS22-FRND-8MAX`));
    expect(await screen.findByText('Copied: send it to the friends you want to compare with.')).toBeTruthy();
    expect(screen.queryByText('Make a new link')).toBeNull();
  });

  it('says when it’s full, and lets the starter make a new link after asking', async () => {
    const eight = Array.from({ length: 8 }, (_, i) => member({ name: `P${i}` }));
    resetVsLink.mockResolvedValue({ group: group({ joinCode: 'NEW2-LINK-HERE' }) });
    const onChanged = vi.fn();
    render(<VsInviteCard group={group({ members: eight })} canReset onChanged={onChanged} />);
    expect(screen.getByText('8 people are in, the most a comparison can have.')).toBeTruthy();
    fireEvent.click(screen.getByText('Make a new link'));
    expect(screen.getByText(/The old one stops working/)).toBeTruthy();
    fireEvent.click(screen.getAllByText('Make a new link')[0]);
    await waitFor(() => expect(onChanged).toHaveBeenCalledWith(expect.objectContaining({ joinCode: 'NEW2-LINK-HERE' })));
    expect(resetVsLink).toHaveBeenCalledWith('vs-1');
  });
});

describe('VsMyMapCard', () => {
  it('changes the map that counts, and leaves', async () => {
    setMyVsMap.mockResolvedValue({ group: group({ myMap: { id: 'm-edit', name: 'Our trips' } }) });
    leaveVsGroup.mockResolvedValue({});
    const onChanged = vi.fn();
    renderPage(<VsMyMapCard group={group()} onChanged={onChanged} />, { path: '/travel-showdown/vs-1' });
    expect(screen.getByText(/Counting “My map”/)).toBeTruthy();
    const select = await screen.findByLabelText('The map that counts for you');
    await waitFor(() => expect(select.querySelectorAll('option').length).toBeGreaterThan(1));
    expect(screen.getByText('Count this map').closest('button').disabled).toBe(true);
    fireEvent.change(select, { target: { value: 'm-edit' } });
    fireEvent.click(screen.getByText('Count this map'));
    await waitFor(() => expect(onChanged).toHaveBeenCalled());
    expect(setMyVsMap).toHaveBeenCalledWith('vs-1', 'm-edit');
    fireEvent.click(screen.getByText('Leave the comparison'));
    await waitFor(() => expect(elsewhere().getAttribute('data-elsewhere')).toBe('/travel-showdown'));
  });

  it('says when no map counts, locks it while unverified, and the starter can’t leave', () => {
    const lost = group({ youStartedIt: true, myMap: null, members: [member({ isYou: true, counting: false, values: null })] });
    renderPage(<VsMyMapCard group={lost} locked onChanged={vi.fn()} />, { path: '/travel-showdown/vs-1' });
    expect(screen.getByText(/No map is counting for you/)).toBeTruthy();
    expect(screen.getByText('Verify your email address to change the map that counts.')).toBeTruthy();
    expect(screen.queryByText('Leave the comparison')).toBeNull();
  });
});

describe('VsSettingsCard', () => {
  it('renames it, and deletes it after asking', async () => {
    renameVsGroup.mockResolvedValue({ group: group({ title: 'Gang' }) });
    deleteVsGroup.mockResolvedValue({});
    const onChanged = vi.fn();
    renderPage(<VsSettingsCard group={group({ youStartedIt: true })} onChanged={onChanged} />, { path: '/travel-showdown/vs-1' });
    fireEvent.change(screen.getByLabelText('Title'), { target: { value: 'Gang' } });
    fireEvent.click(screen.getByText('Save changes'));
    expect(await screen.findByText('Saved.')).toBeTruthy();
    expect(renameVsGroup).toHaveBeenCalledWith('vs-1', 'Gang');
    // On the site's boarding pass (21 Dec 2026), as a challenge's "Edit the challenge"
    expect(document.querySelector('section[data-vs-settings] h2').textContent).toBe('Edit the comparison');
    fireEvent.click(screen.getByText('Delete the comparison'));
    expect(screen.getByText(/for everyone in it\? It can’t be undone/)).toBeTruthy();
    fireEvent.click(screen.getByText('Delete it'));
    await waitFor(() => expect(elsewhere().getAttribute('data-elsewhere')).toBe('/travel-showdown'));
    expect(deleteVsGroup).toHaveBeenCalledWith('vs-1');
  });
});

describe('VsDetail', () => {
  it('shows the medal table, everything compared, the badges, the link and your map', async () => {
    getVsGroup.mockResolvedValue({ group: group() });
    renderPage(<VsDetail groupId='vs-1' />, { path: '/travel-showdown/:groupId', at: '/travel-showdown/vs-1' });
    expect(await screen.findByText('Who has travelled most?')).toBeTruthy();
    expect(getVsGroup).toHaveBeenCalledWith('vs-1');
    expect(document.querySelector('h1').textContent).toBe('Who has travelled most?');
    expect(document.body.textContent).toContain('You’re 1st of 2: 10 gold.');
    expect(screen.getByText('Medal table')).toBeTruthy();
    expect(screen.getByText('Head to head')).toBeTruthy();
    expect(document.querySelector('[data-vs-badges]')).not.toBeNull();
    expect(screen.getByText('Bring your friends')).toBeTruthy();
    expect(screen.getByText('Your map')).toBeTruthy();
    // Only the starter changes it
    expect(screen.queryByText('Edit the comparison')).toBeNull();
  });

  // 21 Dec 2026, the user's wish: "now this page need style updates"; its photos its own ("you cant
  // use these images we already use them on pages")
  it('is drawn as Vs mode’s: its top with its own photos, each part on the ground, the link and your map on one ticket', async () => {
    getVsGroup.mockResolvedValue({ group: group() });
    renderPage(<VsDetail groupId='vs-1' />, { path: '/travel-showdown/:groupId', at: '/travel-showdown/vs-1' });
    const hero = await waitFor(() => {
      const top = document.querySelector('header[data-vs-hero]');
      expect(top.querySelector('h1').textContent).toBe('Who has travelled most?');
      return top;
    });
    // Four of its own, two either side (the same day, the user's wish: "make it 4 images in both")
    expect([...hero.querySelectorAll('[data-vs-print]')].map((print) => print.getAttribute('data-vs-print'))).toEqual([
      'hikers-climbing-mountain-peak',
      'friends-group-selfie',
      'friends-hiking-together',
      'friends-dancing-lake-sunset',
    ]);
    expect(hero.querySelectorAll('[data-vs-side]')).toHaveLength(2);
    expect(hero.querySelector('#vs-page-standing').textContent).toBe('You’re 1st of 2: 10 gold.');
    const content = document.querySelector('[data-vs-detail-content]');
    // As wide as every page's content: all but 2rem a side from lg to xl, then three quarters (25
    // Dec 2026, the user: "all the other pages need to match these width changes")
    expect(content.className.split(' ')).toEqual(expect.arrayContaining(['lg:w-[calc(100%-4rem)]', 'xl:w-3/4']));
    // Each part headed on the page's ground, a compass star between
    expect([...content.querySelectorAll('section.guide-paper > header h2')].map((h2) => h2.textContent)).toEqual(['Medal table', 'Head to head', 'Badges']);
    expect(content.querySelectorAll('[data-guide-divider]')).toHaveLength(2);
    expect(content.querySelector('[data-vs-medals] .stub-ticket [data-vs-medal-table]')).not.toBeNull();
    // The link and your map, two halves of one ticket, behind a punched perforation
    const ticket = content.querySelector('[data-vs-you-ticket]');
    expect(ticket.className).toContain('stub-ticket');
    expect([...ticket.querySelectorAll('section h2')].map((h2) => h2.textContent)).toEqual(['Bring your friends', 'Your map']);
    expect(ticket.querySelectorAll('[data-ticket-notch]')).toHaveLength(2);
  });

  // 21 Dec 2026, the user's wish: "need the back to map page cta at the bottom of this page"
  it('ends with the banner back to the map that counts for you, else to your map', async () => {
    getVsGroup.mockResolvedValue({ group: group() });
    const { unmount } = renderPage(<VsDetail groupId='vs-1' />, { path: '/travel-showdown/:groupId', at: '/travel-showdown/vs-1' });
    const banner = await waitFor(() => {
      const last = document.querySelector('[data-vs-detail-content]').lastElementChild;
      expect(last.matches('section[data-call-to-action]')).toBe(true);
      return last;
    });
    expect(banner.querySelector('h2#vs-back-to-map-title').textContent).toBe('Back to the map');
    expect(banner.textContent).toContain('Your numbers here come from My map.');
    const link = banner.querySelector('a.btn-atlas');
    expect(link.getAttribute('href')).toBe('/maps/m-own');
    expect(link.getAttribute('aria-label')).toBe('Go to My map');
    unmount();
    getVsGroup.mockResolvedValue({ group: group({ myMap: null }) });
    renderPage(<VsDetail groupId='vs-1' />, { path: '/travel-showdown/:groupId', at: '/travel-showdown/vs-1' });
    await waitFor(() => expect(document.querySelector('h2#vs-back-to-map-title').textContent).toBe('Back to your map'));
    expect(document.querySelector('section[data-call-to-action] a.btn-atlas').getAttribute('href')).toBe('/map');
  });

  it('opens with its top saying so and the list’s loading stamp', () => {
    getVsGroup.mockReturnValue(new Promise(() => {}));
    renderPage(<VsDetail groupId='vs-1' />, { path: '/travel-showdown/:groupId', at: '/travel-showdown/vs-1' });
    expect(document.querySelector('h1').textContent).toBe('Opening the comparison…');
    expect(document.querySelector('[data-list-loading="vs"]').textContent).toContain('Loading the comparison…');
    // The banner waits for the comparison
    expect(document.querySelector('[data-call-to-action]')).toBeNull();
  });

  it('shares a picture of your medals once you have one', async () => {
    getVsGroup.mockResolvedValue({ group: group() });
    renderPage(<VsDetail groupId='vs-1' />, { path: '/travel-showdown/:groupId', at: '/travel-showdown/vs-1' });
    fireEvent.click(await screen.findByText('Share a picture'));
    const dialog = await waitFor(() => document.querySelector('[data-share-dialog]'));
    expect(dialog.getAttribute('data-share-dialog')).toBe('Share your medals');
    expect(dialog.textContent).toContain('1st place in “Who has travelled most?”: 10 gold.');
    fireEvent.click(screen.getByText('Close it'));
    expect(document.querySelector('[data-share-dialog]')).toBeNull();
  });

  it('has no picture without a medal, ranks three, and gives the starter the changes', async () => {
    const three = group({
      youStartedIt: true,
      members: [
        member({ name: 'Charlie', isYou: true, place: 3 }),
        member({ name: 'Sam', gold: 1, place: 1 }),
        member({ name: 'Jo', silver: 1, place: 2 }),
      ],
    });
    getVsGroup.mockResolvedValue({ group: three });
    renderPage(<VsDetail groupId='vs-1' />, { path: '/travel-showdown/:groupId', at: '/travel-showdown/vs-1' });
    expect(await screen.findByText('Everything compared')).toBeTruthy();
    expect(screen.queryByText('Share a picture')).toBeNull();
    expect(screen.getByText('Edit the comparison')).toBeTruthy();
    expect(screen.getByText('Make a new link')).toBeTruthy();
  });

  it('alone: your numbers, and medals once a friend joins', async () => {
    getVsGroup.mockResolvedValue({ group: group({ members: [member({ name: 'Charlie', isYou: true })] }) });
    renderPage(<VsDetail groupId='vs-1' />, { path: '/travel-showdown/:groupId', at: '/travel-showdown/vs-1' });
    expect(await screen.findByText('Your numbers so far. Medals come once a friend joins.')).toBeTruthy();
    expect(document.body.textContent).toContain('Everyone’s travels compared');
  });

  it('says when it can’t be opened, as the page’s one heading', async () => {
    getVsGroup.mockRejectedValue(failure('That comparison doesn’t exist, or you’re not in it.'));
    renderPage(<VsDetail groupId='vs-1' />, { path: '/travel-showdown/:groupId', at: '/travel-showdown/vs-1' });
    expect((await screen.findByRole('alert')).textContent).toBe('That comparison doesn’t exist, or you’re not in it.');
    expect(document.querySelector('h1').textContent).toBe('Vs mode');
    expect(screen.getByText('Your comparisons').getAttribute('href')).toBe('/travel-showdown');
  });
});
