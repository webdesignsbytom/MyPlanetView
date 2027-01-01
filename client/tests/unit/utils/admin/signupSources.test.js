// @vitest-environment node
// The admin's words for where sign-ups come from (src/utils/admin/signupSources.js; docs/API.md
// "Where sign-ups come from"): the server's funnel steps, each with its words, and the words.
import { describe, expect, it } from 'vitest';
import * as server from '../../../../../server/src/utils/signupSources.js';
import { FUNNEL_STEPS, STEP_WORDS, shareOf, sourceWords } from '@/utils/admin/signupSources';

describe('the funnel', () => {
  it('has the server’s steps, each with its words', () => {
    expect(FUNNEL_STEPS).toEqual(server.FUNNEL_STEPS);
    for (const step of FUNNEL_STEPS) expect(STEP_WORDS[step]).toBeTruthy();
  });
});

describe('the words', () => {
  it('names each kind, shows a tag as written, and says when none was noted', () => {
    for (const source of [...server.SHARE_PAGE_SOURCES, ...server.REFERRER_SOURCES, server.DIRECT_SOURCE]) {
      expect(sourceWords(source)).not.toMatch(/^Tag /);
    }
    expect(sourceWords('creator')).toBe('A creator’s link (tag “creator”)');
    expect(sourceWords('spring-post')).toBe('Tag “spring-post”');
    expect(sourceWords(null)).toBe('Not noted (before 10 Dec 2026)');
  });

  it('gives a share of the whole, or a dash with none', () => {
    expect(shareOf(1, 3)).toBe('33%');
    expect(shareOf(0, 0)).toBe('–');
  });
});
