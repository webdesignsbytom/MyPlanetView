// @vitest-environment node
// The landmark facts tools' text (images/src/tools/model-facts.mjs shortText and wholeSentences,
// which landmark-facts.mjs uses too): whole sentences from an article's start, never ending on an
// abbreviation's full stop or a line that leads into a list (audit 3, 23 Dec 2026: eight model
// cards ended mid-sentence, as the model tool never dropped an unfinished last sentence).
import { describe, expect, it } from 'vitest';
import { shortText, wholeSentences } from '../../../../images/src/tools/model-facts.mjs';

describe('whole sentences', () => {
  it('leaves finished sentences as they are, quotes and brackets after the stop included', () => {
    expect(wholeSentences('It was built in 1850. It is tall!')).toBe('It was built in 1850. It is tall!');
    expect(wholeSentences('It is called “the Rock.” It stands alone (on a hill.)')).toBe('It is called “the Rock.” It stands alone (on a hill.)');
    expect(wholeSentences('Was it? It was…')).toBe('Was it? It was…');
  });

  it('drops a last "sentence" that ends on an abbreviation', () => {
    expect(wholeSentences('Speyer Cathedral is a church. The cathedral, which is dedicated to St.')).toBe('Speyer Cathedral is a church.');
    expect(wholeSentences('Taos Pueblo is old. It is the only U.S.')).toBe('Taos Pueblo is old.');
    expect(wholeSentences('It has a wall. It was rebuilt in c.')).toBe('It has a wall.');
  });

  it('drops a line that leads into a list, and one with a bracket left open', () => {
    expect(wholeSentences('They are in the Alps. The three peaks are: Cima Piccola ("little peak")')).toBe('They are in the Alps.');
    expect(wholeSentences('It has churches. The ten include: Church of Agios Nikolaos (St. Nicholas')).toBe('It has churches.');
    expect(wholeSentences('It is near the ruins, within Kavala, in turn a')).toBe('');
  });

  it('keeps an abbreviation inside a sentence that goes on', () => {
    expect(wholeSentences('St. Peter’s Basilica is in Rome. It is large.')).toBe('St. Peter’s Basilica is in Rome. It is large.');
  });
});

describe('a short text from an article’s start', () => {
  it('stops after enough whole sentences', () => {
    const sentence = 'This sentence is about the landmark and is exactly long enough to count for something here.';
    const text = shortText(Array.from({ length: 10 }, () => sentence).join(' '));
    expect(text.length).toBeGreaterThanOrEqual(320);
    expect(text.length).toBeLessThanOrEqual(720);
    expect(text.endsWith('here.')).toBe(true);
  });

  it('with wholeSentences, never ends on the line that leads into a list', () => {
    const extract = 'The Tre Cime are three peaks in Italy. They are well known.\nThe three peaks are: Cima Piccola ("little peak")\nCima Grande';
    expect(wholeSentences(shortText(extract))).toBe('The Tre Cime are three peaks in Italy. They are well known.');
  });
});
