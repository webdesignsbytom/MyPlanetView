import js from '@eslint/js'
import globals from 'globals'
import reactHooks from 'eslint-plugin-react-hooks'
import reactRefresh from 'eslint-plugin-react-refresh'
import { defineConfig, globalIgnores } from 'eslint/config'

export default defineConfig([
  globalIgnores(['dist', 'coverage']),
  {
    files: ['**/*.{js,jsx}'],
    extends: [
      js.configs.recommended,
      reactHooks.configs['recommended-latest'],
      reactRefresh.configs.vite,
    ],
    languageOptions: {
      ecmaVersion: 2020,
      globals: globals.browser,
      parserOptions: {
        ecmaVersion: 'latest',
        ecmaFeatures: { jsx: true },
        sourceType: 'module',
      },
    },
    rules: {
      'no-unused-vars': ['error', { varsIgnorePattern: '^[A-Z_]' }],
      // JSON-LD goes through serializeJsonLd, never a bare JSON.stringify.
      // JSON.stringify leaves `</script>` intact, so user text in a JSON-LD block
      // can close the tag and run as HTML (a live hole on one site, 28 Nov 2026;
      // a pre-rendered page saved with outerHTML is exposed the same way).
      // Item 13 of SECURITY-BASELINE.md.
      'no-restricted-syntax': [
        'error',
        {
          selector:
            "JSXElement[openingElement.name.name='script'] > JSXExpressionContainer > CallExpression[callee.object.name='JSON'][callee.property.name='stringify']",
          message: 'Write JSON-LD with serializeJsonLd(data), not JSON.stringify (SECURITY-BASELINE.md, item 13).',
        },
        {
          selector:
            "JSXAttribute[name.name='dangerouslySetInnerHTML'] Property[key.name='__html'] > CallExpression[callee.object.name='JSON'][callee.property.name='stringify']",
          message: 'Write JSON-LD with serializeJsonLd(data), not JSON.stringify (SECURITY-BASELINE.md, item 13).',
        },
      ],
    },
  },
  {
    // Config files, build scripts and the Playwright tests run under Node, not the browser
    // (the tests' page.evaluate callbacks keep the browser globals from above).
    files: ['*.config.js', 'scripts/**/*.{js,mjs}', 'tests/**/*.js'],
    languageOptions: {
      globals: globals.node,
    },
  },
])
