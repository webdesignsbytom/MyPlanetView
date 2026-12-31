// @vitest-environment node
// What the built site gives away (docs/design/SECURITY-BASELINE.md, "This site", row 12; 31 Dec 2026). Vite writes
// each VITE_ setting the code names into the bundle, where anyone can read it, so each one is listed here with why
// it's safe to show. A new one joins the list only if every visitor may see it: a secret stays on the server.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

const CLIENT = fileURLToPath(new URL('../../', import.meta.url));

const PUBLIC_SETTINGS = {
  VITE_API_URL: 'the API’s address, which every request names',
  VITE_MEDIA_CDN: 'the public bucket’s address, in every picture’s address',
  VITE_ANALYTICS_ID: 'the analytics id, in the tag every page loads once cookies are agreed',
};

// A setting named like a secret, which no list of public ones should hold
const SECRET_LOOKING = /SECRET|PRIVATE|PASSWORD|TOKEN|CREDENTIAL|_KEY\b|_KEY_|DATABASE|DSN/;

// The VITE_ settings some code names, and whether it reads the env object whole, which puts every VITE_ setting in
// the bundle, named or not
const settingsIn = (code) => [...new Set(code.match(/\bVITE_[A-Z0-9_]+/g) ?? [])];
const readsWholeEnv = (code) => /import\.meta\.env(?!\??\.|\w)/.test(code);

// Every .js, .jsx and .mjs file in src/, and index.html (where Vite fills in %VITE_…%)
function sourceFiles(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) return sourceFiles(full);
    return /\.(?:jsx?|mjs)$/.test(entry.name) ? [full] : [];
  });
}

const FILES = [...sourceFiles(path.join(CLIENT, 'src')), path.join(CLIENT, 'index.html')].map((full) => ({
  file: path.relative(CLIENT, full).split(path.sep).join('/'),
  code: fs.readFileSync(full, 'utf8'),
}));

describe('the settings the bundle carries', () => {
  it('are found by name, and so is a read of the whole env object', () => {
    expect(settingsIn('const key = import.meta.env.VITE_STRIPE_SECRET;')).toEqual(['VITE_STRIPE_SECRET']);
    expect(settingsIn('<script src="https://example.com/?id=%VITE_TAG_ID%"></script>')).toEqual(['VITE_TAG_ID']);
    expect(settingsIn('export const INVITE_AFTER_MS = 60_000;')).toEqual([]);
    expect(readsWholeEnv('const env = import.meta.env;')).toBe(true);
    expect(readsWholeEnv('const { VITE_API_URL } = import.meta.env;')).toBe(true);
    expect(readsWholeEnv('const value = import.meta.env[name];')).toBe(true);
    expect(readsWholeEnv('if (import.meta.env.DEV) start();')).toBe(false);
  });

  it('are read from every source file', () => {
    const files = FILES.map(({ file }) => file);
    expect(files.length).toBeGreaterThan(500);
    expect(files).toEqual(expect.arrayContaining(['index.html', 'src/main.jsx', 'src/api/client.js']));
  });

  it('are only the public ones listed here, and each listed one is used', () => {
    const used = [...new Set(FILES.flatMap(({ code }) => settingsIn(code)))].sort();
    expect(used).toEqual(Object.keys(PUBLIC_SETTINGS).sort());
  });

  it('list nothing named like a secret', () => {
    expect(Object.keys(PUBLIC_SETTINGS).filter((name) => SECRET_LOOKING.test(name))).toEqual([]);
    expect(['VITE_STRIPE_SECRET', 'VITE_DATABASE_URL', 'VITE_R2_ACCESS_KEY', 'VITE_API_KEY'].every((name) => SECRET_LOOKING.test(name))).toBe(true);
  });

  it('never come from reading the env object whole', () => {
    expect(FILES.filter(({ code }) => readsWholeEnv(code)).map(({ file }) => file)).toEqual([]);
  });

  it('keep Vite’s own prefix, with no setting passed in by the config', () => {
    const config = fs.readFileSync(path.join(CLIENT, 'vite.config.js'), 'utf8');
    expect(config).not.toMatch(/\benvPrefix\b/);
    expect(config).not.toMatch(/\bloadEnv\b/);
  });
});
