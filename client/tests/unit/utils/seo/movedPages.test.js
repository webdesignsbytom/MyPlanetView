// The hosts' permanent redirects for pages that moved, written into the build by
// scripts/prerender.mjs.
import { describe, expect, it } from 'vitest';
import { htaccessMoveRules, netlifyMoveRules } from '@/utils/seo/movedPages';

describe('the moved pages’ redirects', () => {
  it('sends /daily on to the daily landmark game’s address on Netlify, as a 301', () => {
    expect(netlifyMoveRules()).toEqual(['/daily  /daily-landmark-game  301']);
  });

  it('does the same on Apache, with or without the slash', () => {
    expect(htaccessMoveRules()).toBe('RewriteRule ^daily/?$ /daily-landmark-game [R=301,L]');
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
