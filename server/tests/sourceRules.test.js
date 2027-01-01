// Rules over the server's own code, read from src/ itself (docs/design/SECURITY-BASELINE.md, "This site", rows 1,
// 10 and 14; 31 Dec 2026): checked on every file, a rule also covers the routes not written yet. Each rule is tried
// first on made-up code, so a scan that finds nothing can't pass by accident. Comment lines are left out.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

const SRC = fileURLToPath(new URL('../src/', import.meta.url));

// Every .js file in src/: its path from src/, and its lines with their numbers, comment lines left out
function readSource(dir = SRC) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) return readSource(full);
    if (!/\.m?js$/.test(entry.name)) return [];
    const lines = fs
      .readFileSync(full, 'utf8')
      .split(/\r?\n/)
      .map((text, index) => ({ number: index + 1, text }))
      .filter(({ text }) => !/^\s*(\/\/|\/\*|\*)/.test(text));
    return [{ file: path.relative(SRC, full).split(path.sep).join('/'), lines }];
  });
}

const SOURCE = readSource();

// What a rule finds in src/, line by line, as "file:line  code"
const foundInLines = (rule) =>
  SOURCE.flatMap(({ file, lines }) =>
    lines.filter(({ text }) => rule(text).length > 0).map(({ number, text }) => `${file}:${number}  ${text.trim()}`),
  );

// What a rule finds in src/, file by file (for code across several lines), as "file  code"
const foundInFiles = (rule) =>
  SOURCE.flatMap(({ file, lines }) => rule(lines.map(({ text }) => text).join('\n')).map((code) => `${file}  ${code}`));

// Row 1, SQL injection. Raw SQL only as a tagged template, whose values Prisma sends as parameters, or a Prisma.sql
// one; Prisma.raw only with a fixed string; never the Unsafe calls, which take the SQL as a string.
function rawSqlProblems(code) {
  const unsafe = [...code.matchAll(/\$(?:queryRawUnsafe|executeRawUnsafe)\b/g)];
  const rawText = [...code.matchAll(/Prisma\.raw\(([^)]*)\)/g)].filter(([, given]) => !/^\s*(['"])[^'"\\]*\1\s*$/.test(given));
  const asFunction = [...code.matchAll(/\$(?:queryRaw|executeRaw)\s*\((?!\s*Prisma\.sql`)/g)];
  return [...unsafe, ...rawText, ...asFunction].map(([found]) => found);
}

// Row 10, timing. A secret is compared with crypto.timingSafeEqual, never === or !==, whose time tells a guesser how
// much of a guess was right. A side counts as a secret when it reads a setting named for one (…SECRET, …TOKEN, …KEY,
// …PASSWORD) or names one (a secret, signature, digest, hmac, token or password; sig, mac, expected or sign).
// Lengths, sizes, types and literals are fine to compare.
const OPERAND = String.raw`(?:typeof\s+)?(?:[\w$]+(?:\??\.[\w$]+|\[[^\]]*\]|\([^()]*\))*|'[^']*'|"[^"]*"|\x60[^\x60]*\x60)`;
const COMPARISON = new RegExp(String.raw`(${OPERAND})\s*[!=]==\s*(${OPERAND})`, 'g');
const LITERAL = /^(?:null|undefined|true|false|-?\d[\d_.]*|'[^']*'|"[^"]*"|`[^`$]*`)$/;
const SECRET_SETTING = /\benv\.[A-Z0-9_]*(?:SECRET|TOKEN|PASSWORD|KEY)\b/;
const SECRET_NAME = /(?:secret|signature|digest|hmac|token|password|apikey)$|^(?:sig|mac|expected|sign)$/i;

const isSecret = (side) => SECRET_SETTING.test(side) || (side.match(/[\w$]+/g) ?? []).some((name) => SECRET_NAME.test(name));
const isHarmless = (side) => LITERAL.test(side) || /^typeof\s/.test(side) || /\.(?:length|size)$/.test(side);

function secretComparisons(code) {
  return [...code.matchAll(COMPARISON)]
    .filter(([, left, right]) => !isHarmless(left) && !isHarmless(right) && (isSecret(left) || isSecret(right)))
    .map(([found]) => found);
}

// Row 14, mass assignment. What a Prisma write stores (its data:, create: or update:) is never the request's own
// body, query or params, a copy of one, or a spread of either: controllers name each field they take. A raw body is
// called `body` throughout, so that name always counts as one. A reply's `data:` is no write, so only what sits in
// a write's own brackets counts.
const FROM_REQUEST = String.raw`\s*=\s*req\.(?:body|query|params)\b`;
const WRITE_CALL = /\.(?:create|update|upsert)(?:Many(?:AndReturn)?)?\s*$/;

// Whether the code at `index` is in a Prisma write's arguments: the nearest bracket still open before it is that of
// a .create(, .update( or .upsert( call (…Many and …ManyAndReturn too)
function inWrite(code, index) {
  let depth = 0;
  for (let i = index - 1; i >= 0; i -= 1) {
    if (code[i] === ')') depth += 1;
    else if (code[i] === '(') {
      if (depth === 0) return WRITE_CALL.test(code.slice(Math.max(0, i - 60), i));
      depth -= 1;
    }
  }
  return false;
}

function requestInputNames(code) {
  const names = new Set(['body']);
  for (const [, name] of code.matchAll(new RegExp(String.raw`(?:const|let|var)\s+([\w$]+)${FROM_REQUEST}`, 'g'))) names.add(name);
  for (const [, inside] of code.matchAll(new RegExp(String.raw`(?:const|let|var)\s*\{([^{}]*)\}${FROM_REQUEST}`, 'g'))) {
    for (const part of inside.split(',')) {
      const name = part.split('=')[0].split(':').pop().replace('...', '').trim();
      if (name) names.add(name);
    }
  }
  return names;
}

function requestWriteProblems(code) {
  const names = requestInputNames(code);
  const input = String.raw`(?:req\.(?:body|query|params)|${[...names].map((name) => name.replaceAll('$', '\\$')).join('|')})\b`;
  const stored = String.raw`\b(?:data|create|update)\s*:\s*`;
  const shorthand = ['data', 'create', 'update'].filter((name) => names.has(name)).map((name) => String.raw`[{,]\s*${name}\s*(?=[,}])`);
  const inWrites = [`${stored}${input}`, String.raw`${stored}\{[^{}]*\.\.\.${input}`, ...shorthand]
    .flatMap((pattern) => [...code.matchAll(new RegExp(pattern, 'g'))])
    .filter((match) => inWrite(code, match.index));
  const assigned = [...code.matchAll(new RegExp(String.raw`Object\.assign\([^)]*,\s*${input}\s*[,)]`, 'g'))];
  return [...inWrites, ...assigned].map(([found]) => found.replace(/\s+/g, ' ').trim());
}

describe('the scan of src/', () => {
  it('reads every file, so a rule that finds nothing has looked everywhere', () => {
    const files = SOURCE.map(({ file }) => file);
    expect(files.length).toBeGreaterThan(100);
    expect(files).toEqual(expect.arrayContaining(['server.js', 'auth.js', 'controllers/photos.js', 'domain/photoTags.js']));
  });
});

describe('raw SQL (row 1)', () => {
  it('is found wherever the SQL could be built from a string', () => {
    expect(rawSqlProblems('const rows = await prisma.$queryRawUnsafe(sql);')).toHaveLength(1);
    expect(rawSqlProblems("await tx.$executeRawUnsafe('DELETE FROM photo WHERE id = ' + id);")).toHaveLength(1);
    expect(rawSqlProblems('const column = Prisma.raw(sortBy);')).toHaveLength(1);
    expect(rawSqlProblems('const table = Prisma.raw(`"${name}"`);')).toHaveLength(1);
    expect(rawSqlProblems('const rows = await prisma.$queryRaw(text);')).toHaveLength(1);
  });

  it('passes tagged templates, a fixed Prisma.raw and Prisma.sql', () => {
    expect(rawSqlProblems('const rows = await prisma.$queryRaw`SELECT "id" FROM "photo" WHERE "mapId" = ${mapId}`;')).toEqual([]);
    expect(rawSqlProblems("const visibleSql = (includeHidden, alias = Prisma.raw('p')) =>")).toEqual([]);
    expect(rawSqlProblems('await prisma.$executeRaw(Prisma.sql`DELETE FROM "photo" WHERE "id" = ${id}`);')).toEqual([]);
    expect(rawSqlProblems('Prisma.sql`"id" IN (${Prisma.join(ids)})`')).toEqual([]);
  });

  it('is nowhere in src/', () => {
    expect(foundInLines(rawSqlProblems)).toEqual([]);
  });
});

describe('comparing a secret (row 10)', () => {
  it('is found with === or !== on a secret setting, or on a value named like a secret', () => {
    expect(secretComparisons('if (req.headers.authorization !== `Bearer ${process.env.CRON_SECRET}`) return deny(res);')).toHaveLength(1);
    expect(secretComparisons('if (req.query.key === process.env.ADMIN_API_KEY) return next();')).toHaveLength(1);
    expect(secretComparisons('return token === expected;')).toHaveLength(1);
    expect(secretComparisons('if (header !== computeSignature(rawBody)) throw new Error();')).toHaveLength(1);
    expect(secretComparisons('const ok = given === sign(payload, secret());')).toHaveLength(1);
  });

  it('passes lengths, types, literals and values that are no secret', () => {
    expect(secretComparisons('return given.length === expected.length && crypto.timingSafeEqual(given, expected);')).toEqual([]);
    expect(secretComparisons("if (typeof secret !== 'string' || !secret) return false;")).toEqual([]);
    expect(secretComparisons('if (body.signature !== undefined) {')).toEqual([]);
    expect(secretComparisons("if (process.env.NODE_ENV === 'production') throw new Error('Not set');")).toEqual([]);
    expect(secretComparisons("if (video?.status === 'ready') return 'READY';")).toEqual([]);
    expect(secretComparisons('if (photo.mapId !== map.id) return notFound(res);')).toEqual([]);
  });

  it('is nowhere in src/', () => {
    expect(foundInLines(secretComparisons)).toEqual([]);
  });
});

describe('request input stored as it came (row 14)', () => {
  const found = (code) => requestWriteProblems(code).length;

  it('is found when the body, query or params, or a copy of one, goes into a write', () => {
    expect(found('await prisma.user.update({ where: { id }, data: req.body });')).toBe(1);
    expect(found('await tx.map.create({ data: { ...req.body, ownerId } });')).toBe(1);
    expect(found("const body = req.body || {};\nawait prisma.trip.update({\n  where,\n  data: {\n    name: 'x',\n    ...body,\n  },\n});")).toBe(1);
    expect(found('const { settings } = req.body;\nawait prisma.map.update({ where, data: settings });')).toBe(1);
    expect(found('const { id, ...rest } = req.body || {};\nawait prisma.photo.create({ data: { ...rest } });')).toBe(1);
    expect(found('await prisma.visit.upsert({ where, create: { ...req.query }, update: {} });')).toBe(1);
    expect(found('Object.assign(row, req.body);')).toBe(1);
    expect(found('const data = req.body;\nawait prisma.goal.create({ data });')).toBe(1);
    expect(found('await prisma.map.update({ where, data: { photos: { create: { ...body } } } });')).toBe(1);
    expect(found('await tx.photo.createMany({ data: req.body.photos });')).toBe(1);
  });

  it('passes fields named one by one, and objects that are no write', () => {
    expect(found("const { name } = req.body || {};\nawait prisma.map.update({ where, data: { name: sanitizeText(name) } });")).toBe(0);
    expect(found('await prisma.map.update({ where: { id: mapId }, data });')).toBe(0);
    expect(found('body = { ...body, kind: BUCKET_MOMENT_KIND, title: item.title };')).toBe(0);
    expect(found('return res.status(statusCode).json({ status: STATUS_MESSAGES[statusCode], data: payload });')).toBe(0);
    expect(found('Object.assign(summary, { photos: body.photos.length });')).toBe(0);
    expect(found("const { onThisDay } = req.body || {};\nreturn res.json({ status: 'success', data: { ...onThisDay, deals } });")).toBe(0);
  });

  it('is nowhere in src/', () => {
    expect(foundInFiles(requestWriteProblems)).toEqual([]);
  });
});
