import { describe, expect, it } from 'vitest';
import {
  dateRangeWords,
  parsePreviewPath,
  pictureWords,
  placesWords,
  previewHead,
  previewImagePath,
  previewImageToken,
  previewPage,
  previewTokenMatches,
  previewVersion,
  previewWords,
  withPreviewHead,
} from '../src/utils/linkPreviews.js';
import { redactUrl } from '../src/utils/redactUrl.js';

const CODE = 'K7QX-M2PA-9RTW';

describe('parsePreviewPath', () => {
  it('knows each link with a preview, its code normalised', () => {
    expect(parsePreviewPath(`/shared/${CODE}`)).toEqual({ path: `/shared/${CODE}`, code: 'K7QXM2PA9RTW', kind: 'shared' });
    expect(parsePreviewPath(`/challenges/join/${CODE}/`)).toMatchObject({ path: `/challenges/join/${CODE}`, kind: 'challenge' });
    expect(parsePreviewPath(`/travel-showdown/join/${CODE}`)).toMatchObject({ path: `/travel-showdown/join/${CODE}`, kind: 'vs' });
    expect(parsePreviewPath(`/show/${CODE}?x=1#top`)).toMatchObject({ path: `/show/${CODE}`, kind: 'show' });
    expect(parsePreviewPath(`/postcard/${CODE.toLowerCase()}`)).toMatchObject({ kind: 'postcard', code: 'K7QXM2PA9RTW' });
    expect(parsePreviewPath(`/guess/${CODE}`)).toMatchObject({ kind: 'guess' });
  });

  it('nothing else: other pages, a share link’s own pages, invites, bad codes', () => {
    for (const path of [
      '/',
      '/map',
      `/shared/${CODE}/passport`,
      `/invite/${CODE}`,
      `/gift/${CODE}`,
      '/shared/not-a-code',
      '/shared/%E0%A4%A',
      `/challenges/${CODE}`,
      // Vs mode's old address (until 19 Dec 2026): the site's host sends it on with a 301 first
      `/vs/join/${CODE}`,
      null,
      undefined,
      42,
      `/shared/${'A'.repeat(300)}`,
    ]) {
      expect(parsePreviewPath(path)).toBeNull();
    }
  });
});

describe('the words', () => {
  it('dates and places read as a person would write them', () => {
    expect(dateRangeWords('2026-01-01', '2026-12-31')).toBe('1 Jan – 31 Dec 2026');
    expect(dateRangeWords('2025-12-28', '2026-01-03')).toBe('28 Dec 2025 – 3 Jan 2026');
    expect(dateRangeWords(null, '2026-01-03')).toBe('');
    expect(placesWords(['France'])).toBe('France');
    expect(placesWords(['France', 'Italy'])).toBe('France and Italy');
    expect(placesWords(['France', 'Italy', 'Spain', 'Portugal', 'Greece'])).toBe('France, Italy, Spain and 2 more');
    expect(placesWords([])).toBe('');
  });

  it('a map: its name and counts, never its places or photos', () => {
    const words = previewWords({ kind: 'map', name: 'Sam & Alex’s travels', countries: 20, continents: 5, photos: 16 });
    expect(words.title).toBe('Sam & Alex’s travels');
    expect(words.description).toBe('20 countries · 5 continents · 16 photos. A travel map on My Planet View.');
    expect(words.label).toBe('Travel map');
    expect(previewWords({ kind: 'map', name: 'M', countries: 1, continents: 1, photos: 0 }).detail).toBe('1 country · 1 continent');
  });

  it('a trip, a challenge, Vs mode, a slideshow, a postcard and a guess game', () => {
    expect(previewWords({ kind: 'trip', title: 'Japan in spring', startDate: '2026-04-01', endDate: '2026-04-14', placeNames: ['Japan'] }).description).toBe(
      '1 Apr – 14 Apr 2026 · Japan. A trip on My Planet View.',
    );
    const challenge = previewWords({ kind: 'challenge', title: 'Two years on the road', startsOn: '2025-01-01', endsOn: '2026-12-31', memberCount: 3, startedBy: 'Sam' });
    expect(challenge.title).toBe('Sam challenges you: Two years on the road');
    expect(challenge.description).toBe('A friends challenge on My Planet View, 1 Jan 2025 – 31 Dec 2026. 3 people in the race so far: join and try to win.');
    // The picture's title is the challenge's alone: who started it is on the line under it
    expect(pictureWords(challenge).title).toBe('Two years on the road');
    expect(previewWords({ kind: 'vs', title: 'Who has travelled most?', memberCount: 3, memberLimit: 8, startedBy: null }).title).toBe('Who has travelled most?');
    expect(previewWords({ kind: 'show', title: 'Paris and Rome', photoCount: 1 }).description).toBe('A slideshow of 1 photo on My Planet View.');
    expect(previewWords({ kind: 'postcard', placeName: 'France', fromName: 'Charlie' })).toMatchObject({
      title: 'A postcard from France',
      description: 'From Charlie, sent with My Planet View. Open it to turn it over.',
    });
    expect(previewWords({ kind: 'guess', title: 'Where in the world?', rounds: 6, mapName: 'Our map' }).description).toBe(
      'Guess where 6 photos were taken, then see where you rank. A game from Our map on My Planet View.',
    );
    expect(previewWords({ kind: 'nothing' })).toBeNull();
  });

  it('the picture’s words are cut to fit, its heading in capitals', () => {
    const words = pictureWords({ label: 'Travel map', title: 'A'.repeat(60), detail: 'B'.repeat(100) });
    expect(words.label).toBe('TRAVEL MAP');
    expect(words.title).toHaveLength(38);
    expect(words.title.endsWith('…')).toBe(true);
    expect(words.detail).toHaveLength(76);
  });
});

describe('the page', () => {
  const words = { title: 'Tom & “Gigie”', description: 'A <b>map</b>', imageAlt: 'A map' };
  const head = previewHead({ words, url: 'https://myplanetview.me/shared/X', image: 'https://api.example/api/previews/image/map/1.png?v=a&t=b' });

  it('has every tag a chat app reads, its words escaped', () => {
    expect(head).toContain('<title>Tom &amp; “Gigie” | My Planet View</title>');
    expect(head).toContain('<meta property="og:title" content="Tom &amp; “Gigie”" />');
    expect(head).toContain('<meta name="description" content="A &lt;b&gt;map&lt;/b&gt;" />');
    expect(head).toContain('<meta property="og:url" content="https://myplanetview.me/shared/X" />');
    expect(head).toContain('<meta property="og:image" content="https://api.example/api/previews/image/map/1.png?v=a&amp;t=b" />');
    expect(head).toContain('<meta property="og:image:width" content="1200" />');
    expect(head).toContain('<meta name="twitter:card" content="summary_large_image" />');
    expect(head).toContain('<meta name="robots" content="noindex" />');
  });

  it('replaces the app shell’s own title and tags, keeping the rest of the page', () => {
    const shell = [
      '<!doctype html><html><head>',
      '<meta charset="UTF-8" />',
      '<title>My Planet View | Your Private Travel Map</title>',
      '<meta data-rh="" name="description" content="The site." />',
      '<meta name="robots" content="noindex, nofollow" />',
      '<meta data-rh="" property="og:title" content="The site" />',
      '<meta data-rh="" name="twitter:image" content="https://x/og.jpg" />',
      '<link rel="canonical" href="https://myplanetview.me/" />',
      '<script type="module" src="/assets/index-abc.js"></script>',
      '</head><body><div id="root"></div></body></html>',
    ].join('\n');
    const page = withPreviewHead(shell, head);
    expect(page).not.toContain('Your Private Travel Map');
    expect(page).not.toContain('The site');
    expect(page).not.toContain('https://x/og.jpg');
    expect(page).not.toContain('rel="canonical"');
    expect(page).toContain('<meta charset="UTF-8" />');
    expect(page).toContain('<script type="module" src="/assets/index-abc.js"></script>');
    expect(page).toContain('<div id="root"></div>');
    expect(page.match(/<title>/g)).toHaveLength(1);
    expect(withPreviewHead('not a page', head)).toBeNull();
    expect(withPreviewHead(null, head)).toBeNull();
  });

  it('a page of its own without the app shell: the head and a link to the page', () => {
    const page = previewPage({ head, url: 'https://myplanetview.me/shared/X', words });
    expect(page).toContain(head);
    expect(page).toContain('<a href="https://myplanetview.me/shared/X">Tom &amp; “Gigie”</a>');
  });
});

describe('the picture’s address', () => {
  const id = '0b6c1d6e-1f7a-4a53-9a5e-2f8d6f1c9a10';

  it('changes with what it shows, and is signed', () => {
    const one = previewVersion({ facts: { kind: 'map', name: 'A' }, highlight: ['FR'] });
    expect(one).toMatch(/^[A-Za-z0-9_-]{12}$/);
    expect(previewVersion({ facts: { kind: 'map', name: 'A' }, highlight: ['FR'] })).toBe(one);
    expect(previewVersion({ facts: { kind: 'map', name: 'A' }, highlight: ['FR', 'IT'] })).not.toBe(one);
    const token = previewImageToken({ kind: 'map', id, version: one }, 'secret');
    expect(previewImagePath({ kind: 'map', id, version: one }, 'secret')).toBe(`/api/previews/image/map/${id}.png?v=${one}&t=${token}`);
    expect(previewImageToken({ kind: 'map', id, version: one }, 'other')).not.toBe(token);
    expect(previewImageToken({ kind: 'trip', id, version: one }, 'secret')).not.toBe(token);
    expect(previewTokenMatches(token, token)).toBe(true);
    expect(previewTokenMatches(`${token.slice(0, -1)}x`, token)).toBe(false);
    expect(previewTokenMatches(undefined, token)).toBe(false);
  });

  it('never puts a link’s code in the logs', () => {
    expect(redactUrl(`/api/previews/page?path=%2Fshared%2F${CODE}`)).toBe('/api/previews/page?path=:redacted');
    expect(redactUrl(`/api/previews/image/map/${id}.png?v=abc&t=def`)).toBe(`/api/previews/image/map/${id}.png?v=:redacted&t=:redacted`);
  });
});
