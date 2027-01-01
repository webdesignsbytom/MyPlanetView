// The file sizes the upload limits count in, kept the same as the server's copy
// (server/src/utils/sizes.js): a limit shown on screen must be the one the server enforces.
import { describe, expect, it } from 'vitest';
import * as client from '@/utils/functions/sizes';
import * as server from '../../../../../server/src/utils/sizes.js';

describe('file sizes', () => {
  it('counts a megabyte as 1,048,576 bytes', () => {
    expect(client.MB).toBe(1_048_576);
  });

  it('matches the server’s copy, export for export', () => {
    expect(Object.keys(client).sort()).toEqual(Object.keys(server).sort());
    for (const name of Object.keys(server)) expect(client[name], name).toBe(server[name]);
  });
});
