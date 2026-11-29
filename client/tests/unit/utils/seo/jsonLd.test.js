import { describe, it, expect } from 'vitest';

import { serializeJsonLd } from '@/utils/seo/jsonLd';

/**
 * ── A DISPLAY NAME MUST NOT BE ABLE TO CLOSE THE SCRIPT TAG ──
 *
 * The discussion page and the public profile put a member's name into
 * `<script type="application/ld+json">`. With a bare JSON.stringify, a name of
 * `</script><img src=x onerror=…>` ended the script element early and the rest
 * ran as HTML for every visitor (28 November 2026 audit). These tests run the
 * exact shape the thread page builds through the real serialiser, and check what
 * an HTML parser would see.
 */

const ATTACK = '</script><img src=x onerror=alert(document.cookie)>';

// Built from code points, not typed as escapes: see the note in src/utils/seo/jsonLd.js.
const LS = String.fromCharCode(0x2028);
const PS = String.fromCharCode(0x2029);

const threadJsonLd = {
  '@context': 'https://schema.org',
  '@type': 'DiscussionForumPosting',
  headline: 'Is the Tower always bad?',
  text: 'Asking for a friend & their reading.',
  author: { '@type': 'Person', name: ATTACK },
  comment: [{ '@type': 'Comment', text: 'No.', author: { '@type': 'Person', name: ATTACK } }],
};

describe('serializeJsonLd', () => {
  const out = serializeJsonLd(threadJsonLd);

  it('never emits anything an HTML parser could read as a tag', () => {
    expect(out).not.toContain('<');
    expect(out).not.toContain('>');
    expect(out.toLowerCase()).not.toContain('</script');
  });

  it('writes the characters as JSON unicode escapes', () => {
    expect(out).toContain('\\u003c/script\\u003e');
  });

  it('parses back to exactly the same data', () => {
    expect(JSON.parse(out)).toEqual(threadJsonLd);
  });

  it('escapes ampersands and the two JavaScript line separators', () => {
    expect(out).not.toContain('&');
    const text = `one${LS}two${PS}three`;
    const lines = serializeJsonLd({ text });
    expect(lines.includes(LS) || lines.includes(PS)).toBe(false);
    expect(lines).toContain('\\u2028');
    expect(JSON.parse(lines).text).toBe(text);
  });

  it('leaves ordinary JSON-LD byte for byte as JSON.stringify would', () => {
    const plain = { '@type': 'Organization', name: 'Example Studio', url: 'https://www.example.com' };
    expect(serializeJsonLd(plain)).toBe(JSON.stringify(plain));
  });
});
