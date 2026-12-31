// What a production build's Tailwind leaves out (31 Dec 2026, the audit's SPD-3). The /dev labs and
// mock mode never ship (lazyPages.js and main.jsx load them in dev only), but Tailwind made a class
// for everything it found under src/, so theirs went into the live stylesheet too. A build adds a
// `@source not` line for each of these folders to src/styles/main.css (vite.config.js); the dev
// server still reads them, so the labs and mock mode keep every class there.
// tests/unit/scripts/shippedTailwindSources.test.js checks that nothing that ships imports them.

/** The dev-only folders, from src/ */
export const DEV_ONLY_FOLDERS = [
  'pages/dev',
  'components/buttonColourLab',
  'components/celebrationLab',
  'components/designLab',
  'components/dev',
  'components/heroLab',
  'dev/mock',
];

const MAIN_STYLESHEET = /\/src\/styles\/main\.css$/;
const TAILWIND_IMPORT = /@import\s+["']tailwindcss["']/;

/** main.css's text with a `@source not` line for each dev-only folder after it */
export function withShippedSources(css) {
  if (!TAILWIND_IMPORT.test(css)) throw new Error('main.css no longer imports tailwindcss: update scripts/lib/shippedTailwindSources.mjs');
  const lines = DEV_ONLY_FOLDERS.map((folder) => `@source not "../${folder}";`);
  return `${css.trimEnd()}\n\n/* Added by the build: the dev-only folders */\n${lines.join('\n')}\n`;
}

/** The Vite plugin: in a build, main.css's Tailwind skips the dev-only folders */
export const shippedTailwindSources = () => ({
  name: 'shipped-tailwind-sources',
  apply: 'build',
  // Before Vite's own CSS step, which runs Tailwind on the result
  enforce: 'pre',
  transform(code, id) {
    const file = id.split('?')[0].replace(/\\/g, '/');
    return MAIN_STYLESHEET.test(file) ? { code: withShippedSources(code), map: null } : null;
  },
});
