import { configDefaults, defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    environment: 'node',
    testTimeout: 15000,
    // The database tests have their own config (vitest.integration.config.js)
    exclude: [...configDefaults.exclude, 'tests/integration/**'],
    // npm run test:coverage (CI too): the lines of src/ no unit test runs, as a total and an
    // HTML report in coverage/ (31 Dec 2026, the audit's TST-2)
    coverage: {
      provider: 'v8',
      include: ['src/**/*.js'],
      reporter: ['text-summary', 'html'],
    },
  },
});
