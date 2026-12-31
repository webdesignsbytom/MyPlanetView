// The key of the site's own signatures (src/utils/signingSecret.js; 31 Dec 2026, the audit's
// SEC-5): BETTER_AUTH_SECRET, and on the live site never a fixed word in its place.
import crypto from 'node:crypto';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { signingSecret } from '../src/utils/signingSecret.js';
import { photoLinkToken, unsubscribeToken } from '../src/utils/onThisDay.js';
import { previewImageToken } from '../src/utils/linkPreviews.js';
import { emailRef } from '../src/utils/emailRef.js';

const hmac = (key, text) => crypto.createHmac('sha256', key).update(text).digest('base64url').slice(0, 32);
const preview = { kind: 'map', id: 'map-1', version: 'v1' };

afterEach(() => vi.unstubAllEnvs());

describe('signingSecret', () => {
  it('is the secret, when there is one', () => {
    expect(signingSecret('word', 's3cret')).toBe('s3cret');
  });

  it('outside production, lets the fixed word stand in, as before', () => {
    vi.stubEnv('NODE_ENV', 'test');
    vi.stubEnv('BETTER_AUTH_SECRET', '');
    expect(signingSecret('word')).toBe('word');
    expect(photoLinkToken('photo-1', 123, undefined)).toBe(hmac('on-this-day', 'memory-photo:photo-1:123'));
    expect(previewImageToken(preview, undefined)).toBe(hmac('link-preview:link-preview', 'map:map-1:v1'));
  });

  it('on the live site, signs nothing without the secret', () => {
    vi.stubEnv('NODE_ENV', 'production');
    vi.stubEnv('BETTER_AUTH_SECRET', '');
    expect(() => signingSecret('word')).toThrow('BETTER_AUTH_SECRET is not set');
    expect(() => photoLinkToken('photo-1', 123, undefined)).toThrow();
    expect(() => unsubscribeToken('user-1', undefined)).toThrow();
    expect(() => previewImageToken(preview, undefined)).toThrow();
    expect(() => emailRef('someone@example.test')).toThrow();
  });

  it('signs just as before with the secret, so links already sent keep working', () => {
    vi.stubEnv('NODE_ENV', 'production');
    expect(photoLinkToken('photo-1', 123, 'key')).toBe(hmac('key', 'memory-photo:photo-1:123'));
    expect(previewImageToken(preview, 'key')).toBe(hmac('link-preview:key', 'map:map-1:v1'));
    vi.stubEnv('BETTER_AUTH_SECRET', 'key');
    const hex = crypto.createHmac('sha256', 'key').update('someone@example.test').digest('hex');
    expect(emailRef('someone@example.test')).toBe(`email#${hex.slice(0, 12)}`);
  });
});
