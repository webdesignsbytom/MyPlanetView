// The hosts' permanent redirects for pages that moved, written into the build by
// scripts/prerender.mjs.
import { describe, expect, it } from 'vitest';
import { htaccessMoveRules, netlifyMoveRules } from '@/utils/seo/movedPages';

describe('the moved pages’ redirects', () => {
  it('sends /daily on to the daily landmark game’s address, and /vs and every page under it on to Vs mode’s, on Netlify, as 301s', () => {
    expect(netlifyMoveRules()).toEqual([
      '/daily  /daily-landmark-game  301',
      '/vs  /travel-showdown  301',
      '/vs/*  /travel-showdown/:splat  301',
    ]);
  });

  it('does the same on Apache, with or without the slash', () => {
    expect(htaccessMoveRules()).toBe(
      'RewriteRule ^daily/?$ /daily-landmark-game [R=301,L]\n  RewriteRule ^vs(/.*)?$ /travel-showdown$1 [R=301,L]',
    );
  });

  it('moves a page with what’s under it only within its own address', () => {
    const rule = new RegExp(htaccessMoveRules([{ from: '/vs', to: '/new', under: true }]).split(' ')[1]);
    for (const path of ['vs', 'vs/', 'vs/vs-1', 'vs/join/VS22-FRND-8MAX']) expect(rule.test(path), path).toBe(true);
    for (const path of ['vsx', 'versus', 'travel-showdown/vs-1']) expect(rule.test(path), path).toBe(false);
    expect('vs/join/X'.replace(rule, '/new$1')).toBe('/new/join/X');
  });

  it('matches an old address exactly, its dots and all, one rule a line', () => {
    const moved = [
      { from: '/a.b', to: '/new-a' },
      { from: '/old/page', to: '/new-page' },
    ];
    expect(htaccessMoveRules(moved)).toBe('RewriteRule ^a\\.b/?$ /new-a [R=301,L]\n  RewriteRule ^old/page/?$ /new-page [R=301,L]');
    expect(new RegExp(htaccessMoveRules(moved).split(' ')[1]).test('aXb')).toBe(false);
    expect(htaccessMoveRules([])).toBe('');
    expect(netlifyMoveRules([])).toEqual([]);
  });
});
