// The features switched off for now (utils/constants/features.js): the client's copy matches the
// server's, so the site and the API never disagree about one.
import { describe, expect, it } from 'vitest';
import * as client from '@/utils/constants/features';
import * as server from '../../../../../server/src/utils/constants/features.js';

describe('the features switched off', () => {
  it('match the server’s', () => {
    expect({ ...client }).toEqual({ ...server });
  });

  // 14 Dec 2026, the user's wish: "turn off the monthly theme code completely"
  it('have the monthly photo themes off', () => {
    expect(client.PHOTO_THEMES_ON).toBe(false);
  });
});
