// @vitest-environment node
import fs from 'node:fs';
import { describe, expect, it } from 'vitest';

// The line-by-line fact checks of the draft guides (27 Dec 2026, at the user's word "yes get all the
// guides ready to be published"). Each guide's verdicts are in docs/guides/fact-checks/<code>-<slug>.md:
// a line that two sources couldn't back was given a small fix ("So it now says ...") or taken out.
// These tests keep the notes and the guides in step: every fix is in the guide, and every line the
// notes say was taken out is gone from it.
const NOTES = new URL('../../../../../docs/guides/fact-checks/', import.meta.url);
const GUIDES = new URL('../../../../src/content/countries/', import.meta.url);

const notes = fs.existsSync(NOTES) ? fs.readdirSync(NOTES).filter((f) => /^[a-z]{2}-[a-z0-9-]+\.md$/.test(f)) : [];

const strings = (value) =>
  typeof value === 'string' ? [value] : Array.isArray(value) ? value.flatMap(strings) : value && typeof value === 'object' ? Object.values(value).flatMap(strings) : [];

const verdicts = (file) => {
  const text = fs.readFileSync(new URL(file, NOTES), 'utf8');
  const lines = text.split('\n').filter((line) => line.startsWith('- **'));
  const fixed = lines.map((line) => line.match(/So it now says "(.*)"\.?(?: Sources?: |$)/)).filter(Boolean).map((m) => m[1]);
  const cut = lines
    .map((line) => line.match(/^- \*\*"(.*)"\*\* Taken out:/))
    .filter(Boolean)
    .map((m) => m[1].trim())
    .filter((words) => words.length >= 12 && !words.endsWith('…'));
  return { text, lines, fixed, cut };
};

describe('the line-by-line fact checks of the draft guides', () => {
  it('has a page of verdicts for each guide checked so far', () => {
    expect(notes.length).toBeGreaterThan(0);
  });

  describe.each(notes)('%s', (file) => {
    const code = file.slice(0, 2);
    const guide = JSON.parse(fs.readFileSync(new URL(`${code}.json`, GUIDES), 'utf8'));
    const words = strings(guide);
    const has = (phrase) => words.some((s) => s.includes(phrase));
    const { text, lines, fixed, cut } = verdicts(file);

    it('names its guide and the day of the check, and gives every line a verdict', () => {
      expect(text).toContain(`client/src/content/countries/${code}.json`);
      expect(text).toMatch(/checked against at least two sources on \d{1,2} (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) 20\d\d/);
      expect(lines.length).toBeGreaterThan(20);
      for (const line of lines) {
        expect(line).toMatch(/Confirmed|With a small fix|Taken out|Weak|judgement call|Advice|left as it is|A heading|A label|A summary/);
      }
    });

    it('cites only pages that were read, each as a link', () => {
      for (const line of lines.filter((l) => /Sources?: /.test(l))) {
        expect(line).toMatch(/Sources?: \[[^\]]+\]\(https:\/\/[^)]+\)/);
      }
    });

    it('keeps every fix in the guide', () => {
      for (const phrase of fixed) expect(has(phrase), phrase).toBe(true);
    });

    it('quotes each fix as words a reader can follow, never a lone full stop or a clause cut loose', () => {
      for (const phrase of fixed) expect(phrase, phrase).toMatch(/^["'(“‘¿¡]*[\p{L}\p{N}]/u);
    });

    it('leaves out of the guide every line it took out', () => {
      for (const phrase of cut) expect(has(phrase), phrase).toBe(false);
    });

    it('never shows a placeholder such as {NB} in place of words', () => {
      expect(text).not.toMatch(/\{[A-Za-z_]+\}/);
    });

    // The user's choice for the stamps (29 Dec 2026), "Swap to a backed hello": a changed stamp is
    // quoted as the guide has it, and greets with words the guide's checked lines have.
    it('quotes a changed stamp as the guide has it, greeting with the guide’s own checked words', () => {
      const changed = lines.map((line) => line.match(/the stamp now reads '(.*)', using only the guide's checked greeting/)).find(Boolean);
      if (!changed) return;
      expect(changed[1]).toBe(guide.stamp.join(' / '));
      const { stamp, ...rest } = guide;
      expect(strings(rest).some((s) => s.includes(stamp[0])), stamp[0]).toBe(true);
    });

    it('gives no travel advice: no government warnings, and the facts box notes only name sources', () => {
      const { facts, ...rest } = guide;
      const shown = (item) => Object.fromEntries(Object.entries(item).filter(([key]) => key !== 'note' && key !== 'sources'));
      const read = [...strings(rest), ...strings((facts?.items ?? []).map(shown))];
      for (const s of read) expect(s, s).not.toMatch(/advises? against|UK government|your (own )?government|governments? (tell|advise|warn)|travel advice|FCDO|GOV\.UK/i);
    });
  });
});
