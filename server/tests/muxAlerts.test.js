// Mux refusing a person's video (utils/muxAlerts.js; 2 Jan 2027, the browser test run's finding 49:
// Mux's account was full, so it refused every upload, and nothing told an admin): what counts as
// Mux's own refusal, its reason made safe to keep, and the admins' warning's words.
import { describe, expect, it } from 'vitest';
import {
  MUX_ALERT_WINDOW_MS,
  cleanMuxReason,
  isMuxRefusal,
  muxAlertWords,
  muxReasonFrom,
  muxRefusalOf,
} from '../src/utils/muxAlerts.js';

const muxError = (muxStatus, muxReason = null) => Object.assign(new Error('Mux POST /video/v1/uploads failed'), { name: 'StreamApiError', muxStatus, muxReason });

describe('what counts as Mux’s own refusal', () => {
  it('is Mux answering with a 4xx or 5xx', () => {
    for (const status of [400, 401, 403, 429, 500, 502, 503]) expect(isMuxRefusal(muxError(status))).toBe(true);
  });

  it('is Mux not answering at all (no status)', () => {
    expect(isMuxRefusal(muxError(null))).toBe(true);
    expect(isMuxRefusal(muxError(undefined))).toBe(true);
  });

  it('is never anything else: our own errors, a status that isn’t a failure, or nothing', () => {
    expect(isMuxRefusal(new Error('database down'))).toBe(false);
    expect(isMuxRefusal(Object.assign(new Error('too big'), { status: 413 }))).toBe(false);
    expect(isMuxRefusal(muxError(200))).toBe(false);
    expect(isMuxRefusal(muxError(302))).toBe(false);
    expect(isMuxRefusal(muxError('400'))).toBe(false);
    expect(isMuxRefusal(null)).toBe(false);
    expect(isMuxRefusal(undefined)).toBe(false);
  });
});

describe('Mux’s reason', () => {
  it('is its error’s type and words', () => {
    expect(muxReasonFrom({ error: { type: 'invalid_parameters', messages: ['Free plan limit reached.', 'Delete assets to continue.'] } })).toBe(
      'invalid_parameters: Free plan limit reached. Delete assets to continue.'
    );
    expect(muxReasonFrom({ error: { type: 'unauthorized' } })).toBe('unauthorized');
    expect(muxReasonFrom({ error: { message: 'Something broke' } })).toBe('Something broke');
  });

  it('is null when Mux gave none', () => {
    for (const answer of [null, undefined, {}, { error: null }, { error: 'x' }, { error: {} }, { error: { type: '', messages: [' ', 7] } }]) {
      expect(muxReasonFrom(answer)).toBeNull();
    }
  });

  it('never keeps an id, an address or a second line, and stops at 300 characters', () => {
    const reason = cleanMuxReason(
      'Asset a4nOgmxGWg6gULfcBbAa00gXyfcwPnAFldF8RdsNyk8M for photo 3f2b6c1e-8d4a-4f7e-9b1a-2c3d4e5f6a7b\nbelongs to hannah@example.test'
    );
    expect(reason).toBe('Asset [id] for photo [id] belongs to [address]');
    expect(cleanMuxReason('max_resolution_tier invalid_parameters 1080p')).toBe('max_resolution_tier invalid_parameters 1080p');
    const long = cleanMuxReason('word '.repeat(100));
    expect(long).toHaveLength(300);
    expect(long.endsWith('…')).toBe(true);
    expect(cleanMuxReason('   ')).toBeNull();
    expect(cleanMuxReason(undefined)).toBeNull();
  });
});

describe('a refusal in words', () => {
  it('says what failed, Mux’s status and its reason', () => {
    expect(muxRefusalOf('Start video upload', muxError(400, 'invalid_parameters: Free plan limit reached.'))).toEqual({
      step: 'upload',
      muxStatus: 400,
      reason: 'invalid_parameters: Free plan limit reached.',
      line: 'Mux refused a new upload (400): invalid_parameters: Free plan limit reached.',
    });
    expect(muxRefusalOf('Save video', muxError(500)).line).toBe('Mux refused to check an uploaded video before it was saved (500): Mux gave no reason.');
    expect(muxRefusalOf('Something new', muxError(401)).line).toMatch(/^Mux refused a request for a video \(401\)/);
  });

  it('says when Mux didn’t answer', () => {
    expect(muxRefusalOf('Start video upload', muxError(null, 'fetch failed (ECONNREFUSED)')).line).toBe(
      'Mux didn’t answer when asked for a new upload: fetch failed (ECONNREFUSED)'
    );
  });

  it('cleans a reason that wasn’t cleaned yet', () => {
    expect(muxRefusalOf('Start video upload', muxError(400, 'for ada@example.test')).reason).toBe('for [address]');
  });
});

describe('the admins’ warning', () => {
  const refusal = muxRefusalOf('Start video upload', muxError(400, 'invalid_parameters: Free plan limit reached.'));
  const words = muxAlertWords(refusal);

  it('says what failed and Mux’s reason, what it may mean and that videos stop until it’s sorted', () => {
    expect(words.subject).toBe('Mux is refusing videos');
    expect(words.lines[0]).toBe('Mux refused a new upload (400): invalid_parameters: Free plan limit reached.');
    const all = words.lines.join('\n');
    expect(all).toMatch(/Mux account is full/);
    expect(all).toMatch(/API key has stopped working/);
    expect(all).toMatch(/No one can add videos to the site until it’s sorted/);
    expect(all).toMatch(/only warning for 6 hours/);
    expect(all).toMatch(/mux-refused/);
  });

  it('names the window it was given', () => {
    expect(MUX_ALERT_WINDOW_MS).toBe(6 * 60 * 60 * 1000);
    expect(muxAlertWords(refusal, { windowMs: 2 * 60 * 60 * 1000 }).lines.join(' ')).toMatch(/only warning for 2 hours/);
  });

  it('carries nothing about the person: no address, name, map or id', () => {
    const fromPerson = muxRefusalOf('Start video upload', muxError(400, 'photo 3f2b6c1e-8d4a-4f7e-9b1a-2c3d4e5f6a7b of hannah@example.test'));
    const text = JSON.stringify(muxAlertWords(fromPerson));
    expect(text).not.toMatch(/@example\.test|3f2b6c1e|hannah/i);
    expect(text).toContain('photo [id] of [address]');
  });
});
