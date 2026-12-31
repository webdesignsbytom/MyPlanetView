// @vitest-environment node
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { globFiles, importsOf, publicPageFiles, publicPageImports, resolveImport } from '../../../scripts/lib/publicPageFiles.mjs';
import { DEV_ONLY_FOLDERS } from '../../../scripts/lib/shippedTailwindSources.mjs';

// The files the public pages can load, which a build makes their own stylesheet from (31 Dec 2026,
// the audit's SPD-3; scripts/lib/siteSheets.mjs)

const CLIENT = path.resolve(fileURLToPath(new URL('../../../', import.meta.url))).replace(/\\/g, '/');
const SRC = `${CLIENT}/src/`;
const rel = (file) => file.slice(SRC.length);

describe('importsOf', () => {
  it('finds static imports, re-exports, side-effect imports, dynamic imports and glob patterns', () => {
    const code = [
      "import React from 'react';",
      'import {',
      '  A,',
      '  B,',
      "} from '../constants/routes';",
      "import './styles/main.css';",
      "export { C } from './c.js';",
      "export * from '@/d';",
      "const Page = lazy(() => import('@/pages/e/E'));",
      "const shapes = import.meta.glob('./shapes/*.js', { import: 'default' });",
      "const pictures = import.meta.glob(['/src/a/**/*.webp', '!/src/a/old/*.webp']);",
      "export const name = 'not an import';",
    ].join('\n');
    expect(importsOf(code)).toEqual({
      imports: ['react', '../constants/routes', './styles/main.css', './c.js', '@/d'],
      dynamic: ['@/pages/e/E'],
      globs: ['./shapes/*.js', '/src/a/**/*.webp', '!/src/a/old/*.webp'],
    });
  });
});

describe('publicPageImports', () => {
  it("finds the import in every publicPage(...) call, and nothing in lazyPage's or a comment's", () => {
    const code = [
      'const publicPage = lazyLoaded;',
      "// a publicPage(() => import('@/pages/old/Old')) in a comment",
      "export const AboutPage = publicPage(() => import('@/pages/about/AboutPage'));",
      "export const MapPage = lazyPage(() => import('@/pages/map/MapPage'));",
      'export const Guide = publicPage(',
      '  withContent(',
      "    () => import('@/pages/countries/CountryPage'),",
      "    () => loadCountryPage('fr'),",
      "    'page',",
      '  ),',
      ');',
    ].join('\n');
    expect(publicPageImports(code)).toEqual(['@/pages/about/AboutPage', '@/pages/countries/CountryPage']);
  });

  it('refuses a publicPage(...) call with no import in it', () => {
    expect(() => publicPageImports('export const Page = publicPage(load);')).toThrow(/no import/);
  });
});

describe('resolveImport', () => {
  const from = `${SRC}utils/navigation/lazyPages.js`;

  it('finds a file under src/ by the alias, a relative path or a root path, with its extension', () => {
    expect(resolveImport('@/utils/navigation/fullSheet', from, CLIENT)).toBe(`${SRC}utils/navigation/fullSheet.js`);
    expect(resolveImport('./fullSheet', from, CLIENT)).toBe(`${SRC}utils/navigation/fullSheet.js`);
    expect(resolveImport('../constants/routes?used', from, CLIENT)).toBe(`${SRC}utils/constants/routes.js`);
    expect(resolveImport('/src/main.jsx', from, CLIENT)).toBe(`${SRC}main.jsx`);
  });

  it('gives null for a package, a virtual module or a missing file', () => {
    for (const spec of ['react', 'virtual:country-pages', './noSuchFile']) expect(resolveImport(spec, from, CLIENT), spec).toBeNull();
  });
});

describe('globFiles', () => {
  it("finds what a glob matches, from the file's folder or the client's", () => {
    const from = `${SRC}utils/map/countryMapGeo.js`;
    const maps = globFiles('./countryMaps/*.js', from, CLIENT);
    expect(maps.length).toBeGreaterThan(100);
    expect(maps.every((file) => /\/src\/utils\/map\/countryMaps\/[^/]+\.js$/.test(file))).toBe(true);
    expect(globFiles('/src/utils/map/countryMaps/{FR,GB}.js', from, CLIENT).map(rel)).toEqual(
      expect.arrayContaining(['utils/map/countryMaps/FR.js', 'utils/map/countryMaps/GB.js']),
    );
    expect(globFiles('!./countryMaps/*.js', from, CLIENT)).toEqual([]);
    expect(globFiles('./noSuchFolder/*.js', from, CLIENT)).toEqual([]);
  });
});

describe('publicPageFiles (the real site)', () => {
  const { files, publicPages } = publicPageFiles(CLIENT);
  const found = new Set(files.map(rel));

  it('takes in main.jsx, the app, the home page and each public page', () => {
    for (const file of ['main.jsx', 'App.jsx', 'utils/navigation/lazyPages.js', 'utils/navigation/fullSheet.js', 'pages/home/HomePage.jsx']) {
      expect(found.has(file), file).toBe(true);
    }
    expect(publicPages.map(rel)).toEqual(
      expect.arrayContaining([
        'pages/about/AboutPage.jsx',
        'pages/faq/FaqPage.jsx',
        'pages/contact/ContactPage.jsx',
        'pages/pricing/PricingPage.jsx',
        'pages/daily/DailyLandmarkPage.jsx',
        'pages/policies/TermAndPoliciesPage.jsx',
        'pages/error/Error404.jsx',
        'pages/countries/CountryPage.jsx',
        'users/login/LoginPage.jsx',
        'users/register/RegisterPage.jsx',
      ]),
    );
    for (const page of publicPages) expect(found.has(rel(page)), page).toBe(true);
  });

  it("leaves out the app's pages, the /dev labs and mock mode", () => {
    for (const page of ['pages/map/MapPage.jsx', 'pages/account/AccountPage.jsx', 'pages/admin/AdminDashboardPage.jsx', 'pages/contact/admin/ContactFormAdminPage.jsx']) {
      expect(found.has(page), page).toBe(false);
    }
    expect(files.filter((file) => DEV_ONLY_FOLDERS.some((folder) => rel(file).startsWith(`${folder}/`)))).toEqual([]);
  });

  it("lists only code and data under src/, which main.css's Tailwind reads too", () => {
    expect(files.every((file) => file.startsWith(SRC) && /\.(jsx?|mjs|json)$/.test(file))).toBe(true);
    expect([...files].sort()).toEqual(files);
  });
});
