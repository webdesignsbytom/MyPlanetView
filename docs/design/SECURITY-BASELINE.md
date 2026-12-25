# Web app security baseline

A checklist of the attacks worth defending against, what the defence is, and how
to test that it stays. Written from a real audit, and deliberately generic: it
applies to any site with accounts, payments and an admin area.

**How to use it.** Work down the table. For each row, check the defence, then
add the test. The tests matter more than the audit: a codebase that is secure
today and has nothing enforcing it is secure until the next person adds a route.

Stack assumed: Next.js App Router, Prisma, Postgres, Better Auth, Stripe and
PayPal. The principles transfer; the exact code will not.

**One master, many copies.** Every project carries this file, and everything
above the "This site" section at the end is the same in all of them.
- **Where to edit:** only in `Dummys/NextDummy/docs/SECURITY-BASELINE.md`. The
  other templates (DummyApp, DummyFullstack) and every site get it from there.
- **How to sync:** run `node Dummys/sync-security-baseline.mjs --write`. It
  replaces the master part of every copy and never touches a copy's "This site"
  section.
- **Site notes:** notes that belong to one site (what has been done, what does
  not apply, what is still open) go in that section.
- **Lessons:** a lesson that would help any site goes into the master, not a
  site's notes. That is how the copies drifted before, and how lessons stayed
  stuck in the one site that learned them.

---

## The short version

| # | Attack | Defence | Test it |
| --- | --- | --- | --- |
| 1 | SQL injection | An ORM that parameterises. Never string-built SQL | Fail on `$queryRawUnsafe`, `$executeRawUnsafe` AND `Prisma.raw(` |
| 2 | Reading another user's records (IDOR) | Every query scoped to the session user, in routes AND server actions | Every `[id]` route, and every route that takes an id from the body, reads the session AND uses it in the query |
| 3 | Confirming a record exists | 404, never 403, on someone else's row; the same "Not found." from an action | No per-record 403 in user routes |
| 4 | Admin area reachable by users | One gate helper, on every admin route, page AND server action | Enumerate all three, assert each calls it |
| 5 | Making yourself an admin | Role, and any status field, not settable from client input | Assert the field config |
| 6 | Stale privileges | Read role from the database, not the session token | Session says admin, DB says user, expect refusal |
| 6a | An admin you hired removes you and keeps the site | Two tiers. Only `superadmin` deletes accounts or changes an admin | Assert an admin is refused on both, and that the last owner cannot be demoted or deleted |
| 7 | Credential stuffing | Rate limit auth, in shared storage; cap the mail any one address can be sent | Limit, key, message and fail-open all asserted |
| 8 | Password spraying, and targeted brute force | Per IP, per email from one caller, and a high per-email backstop. None covers the others | Assert all three, and that the IP key holds no address |
| 9 | Forged webhooks | Signature, or a URL secret. Fail closed. Each effect claimed once | Every webhook and cron route proves the sender |
| 10 | Leaking a secret by comparison timing | `timingSafeEqual` | Assert no `===` or `!==` on secrets |
| 11 | Open redirect after sign-in | Resolve `next` against the site origin; keep it only if the origin is unchanged | Feed one helper `//host`, `/\host` and a tab; assert every sign-in page uses it |
| 12 | Secrets in the JS bundle | Nothing private behind `NEXT_PUBLIC_` | Scan names, and client components for `process.env` |
| 13 | XSS | Framework escaping; audit what goes INTO every raw-HTML write; everything inside a `<script>` goes through one escaping helper; user links `http(s)` only and `ugc nofollow` | Every `__html` is a constant or the escaping helper, never a bare `JSON.stringify`; feed the helper `</script>` |
| 14 | Mass assignment | Name the fields; never spread the request body | Fail on `data: { ...body }`, in routes and actions |
| 15 | Changing the id in your own request | Identity comes from the session cookie ONLY | No route reads a user id from body, query or path; no action takes one as an argument |
| 16 | Locking a user out through the limiter | Key the tight limit by email AND caller; count failures only; clear on success | Assert a correct password spends no attempt |
| 17 | Injected script tag, clickjacking, `<base>` rewriting | A CSP, rolled out Report-Only first, plus the older headers | Assert each header, the directives that survive `unsafe-inline`, and no `unsafe-eval` in production |
| 18 | Rate limits that silently do nothing; vote stuffing | Counters in a shared store, and a limiter on every write, per account and per address; conditional vote writes | Assert no route, action OR HELPER uses the in-memory one, and that every write route and action is limited or listed |
| 19 | A vulnerable framework under correct code | Audit production deps; hold version floors | Assert the floor, and run `npm audit` on a schedule |
| 20 | Unbounded free text filling the database | A length ceiling on every text field | Post far too much, assert it is truncated |
| 21 | CSRF | SameSite=Lax, an origin allow-list, Fetch Metadata, the Server Action origin check | Assert nothing widens `sameSite` or wildcards the origins |
| 22 | Executable uploads; oversized and abandoned uploads | Per-resource type allow-lists with no SVG, HTML, XML or script; size signed into the upload; stored type checked on confirm; a sweep | Assert no list accepts those types, the signed size, and what the sweep deletes |
| 23 | Server-side request forgery (SSRF) | Resolve the address and refuse private ranges; walk redirects by hand | Assert the guard refuses loopback, link-local and IPv4-in-IPv6, and that `redirect: 'manual'` is used |

---

## The detail

### 1. SQL injection

**Probably not your problem, and worth saying why.** Any modern ORM sends the
statement and the values to the database separately, so a value can never be
parsed as SQL. `'; DROP TABLE users; --` typed into a form is stored as that
literal string.

The exposure is the raw escape hatches, and **there are three of them, not one.**
The first version of this section listed only the obvious two and was wrong,
which came out of checking the claim against Prisma's own documentation instead
of asserting it from memory:

1. **`$queryRawUnsafe` / `$executeRawUnsafe`** take a string. They *can* be used
   safely, with positional parameters (`$1`, `$2`), so banning them outright is
   stricter than strictly necessary. Ban them anyway unless you need them: the
   safe use is rare and the unsafe use is total.
2. **`Prisma.raw()`** is the one people miss, and it is the worst of the three
   because it works *inside* a tagged template. This looks exactly like the safe
   form and is a straight injection:

   ```js
   prisma.$queryRaw`SELECT * FROM "User" WHERE name = ${Prisma.raw(input)}`
   ```

3. **A hand-made object that mimics `TemplateStringsArray`.** Documented by
   Bounce Security: `$queryRaw` distinguishes safe from unsafe by the *shape* of
   what it is given, and JavaScript will happily let you fake that shape. Rare
   enough to be a curiosity rather than a test, but it means "we only use the
   tagged template" is not by itself a guarantee.

So the assertion is: fail on `$queryRawUnsafe`, `$executeRawUnsafe` **and**
`Prisma.raw(`. The equivalent in another ORM is whatever its own "I know what I
am doing" escape hatch is called; find it before writing the test.

Writing tests that post injection strings at your forms is theatre. They pass on
day one and tell you nothing about day two. Watch the escape hatches instead.

### 2 and 3. Reading another user's records

**The one that actually happens.** Every route that takes an id from the URL is
a place where the ownership check can be forgotten, and the bug is invisible in
review because the happy path is perfect. You only see it if you go looking with
somebody else's id.

Two things are needed and they are not the same:

```js
const userId = session?.user?.id;
if (!userId) return unauthorised();          // 1. are you signed in
const order = await prisma.order.findFirst({
  where: { id, userId },                     // 2. is it YOURS
});
```

Signed-in-only is the common half-fix: every account can then read every record.

**Return 404, not 403.** A 403 says "this exists but is not yours", which turns
the endpoint into an oracle for testing whether an id is real. 404 says nothing.

**Server actions are routes too.** A server action is a public POST endpoint
with a generated name: anybody can call it with any arguments, whatever the form
that normally calls it allows. An action that takes a record id scopes its query
by the owner from the session exactly as a route does, and answers the same
"Not found." for somebody else's record as for one that does not exist. A test
that enumerates `[id]` route files sees none of this, and a site that has moved
its writes into actions can be left with an ownership test that covers nothing.
Extend the test to actions, or write down that they are held by review.

**A page a guest must reach cannot scope by user**, so scope it by a signed
token instead. A checkout success page, for example, shows the order only to the
signed-in account that placed it, or to whoever holds the access token the
checkout redirect carried: an HMAC of the order id under a server secret,
compared in constant time. The order id on its own shows nothing.

**Testing this is harder than it looks.** The obvious test, "the route mentions
`userId`", passes on every route that reads a session, because that is where the
variable comes from. Ours passed while we had deliberately deleted the ownership
clause. Strip the session-reading lines first, then assert the id is still used:

```js
const withoutSessionLines = (src) => code(src)
  .replace(/const\s+userId\s*=\s*session\??\.?\.*user\??\.?\.*id;?/g, '')
  .replace(/if\s*\(!userId\)[^\n]*\n/g, '');
// then: every [id] route must still contain userId
```

That is the difference between knowing who is asking and letting it change the
answer.

Enumerate the routes that read an id from the request body as well as those with
an `[id]` segment: a body-supplied id is the same attack with the id moved. And
check each exported handler on its own, not the file (see "Why the tests look
the way they do").

A site with no member-facing `[id]` route at all (members never see each
other's records, and every `[id]` page is an admin one) passes this row on its
shape rather than on care taken everywhere. That is worth knowing rather than
taking credit for: the first member-facing `[id]` route makes the ownership
clause load-bearing for the first time, and the test is what is waiting for it.

### 4. The admin area

Three mistakes, all common:

- **Gating the API and forgetting the pages.** The page renders server-side with
  its data already in it. It looks protected because you test it signed in as
  yourself.
- **Gating the pages and forgetting the actions.** An admin form's server action
  is a public endpoint like any other (item 2). Gating the page that renders the
  form does nothing for the action behind it.
- **Checking the session instead of the role.** On an admin route, signed-in-only
  means every account is an admin.

Have exactly one helper, and assert that every admin route file, every admin
page file and every admin server action calls it. Enumerate them from the
filesystem so routes nobody has written yet are covered. For actions, keep an
explicit set of the ones that are public on purpose, and assert that every other
exported action calls the admin gate or at least a session check: a new action
then arrives gated unless somebody writes it into the public set.

### 5 and 6. Privilege escalation

**The worst bug you can have**, and it is one word of config.

If `role` is part of the user model your auth library exposes, the signup
endpoint may accept it. Somebody posts `{"role":"ADMIN"}` and is an admin. In
Better Auth the defence is `input: false`:

```js
user: { additionalFields: {
  role: { type: 'string', defaultValue: 'USER', input: false },
} }
```

Removing that produces no error and no warning. Test for it literally.

**The same goes for any field that grants or restores access**, not only
`role`. If the user model carries a `status` (active, suspended), it needs
`input: false` too: without it, registering again with `{"status":"active"}` is
how a suspended person comes back. And a suspension has to hold everywhere: a
suspended account cannot start a session, and reads as signed out to every route
and action, not only to the pages.

**Read the role from the database, not the session token.** Otherwise a demoted
admin keeps access until their token expires. The test worth having:

```js
getSession.mockResolvedValue({ user: { id: 'u1', role: 'ADMIN' } }); // token lies
findUnique.mockResolvedValue({ id: 'u1', role: 'USER' });            // db is truth
expect(await getAdminUser(headers)).toBeNull();
```

### 6a. The admin who is not an attacker yet

Threats 4 to 6 are about somebody who should not be an admin becoming one. This
is the one where the admin is real, was hired on purpose, and later stops being
trustworthy, which is the more likely of the two and the one a single admin role
cannot express at all.

With one tier, every admin can delete every other admin. Hiring somebody to
answer support means handing them the ability to remove the owner and keep the
site, and nothing in the code says otherwise.

So the irreversible things belong to one role:

| | `admin` | `superadmin` |
| --- | --- | --- |
| Members and content | yes | yes |
| Suspend a member, and undo it | yes | yes |
| Create or change an admin | no | yes |
| Delete an account | no | yes |
| Delete an owner | no | no, demote first |

Three properties make it hold, and each is worth a test on its own:

- **An admin cannot reach an admin.** Not to promote, not to demote, not to
  suspend, not to delete. The guard checks the *target's* role, not only the
  actor's, which is the half people forget.
- **Nobody can act on themselves.** No self-demotion, no self-deletion. This is
  what stops an accidental lockout rather than an attack.
- **The last owner survives.** Demoting or deleting them is refused while they
  are the only one, because a site with no owner has no way back. Count the
  other owners inside the same transaction as the change, or two owners
  demoting each other at once both succeed. And cover the auth library's own
  delete-account endpoint, not only the admin screen: refuse in its delete hook,
  reading the role from the database, or the last owner can delete themselves
  from their account page.

The screen hides the buttons; one module decides, and every admin route and
action asks it again. Hiding a button is a courtesy to the honest admin, not a
defence: the person this threat is about knows the URL.

The accounts that can do the most should be the hardest to take over. Where a
second factor exists, require it of a superadmin before they change a role or
act on another staff account (see two-factor under "Things this baseline does
not cover").

And record it. Every role change, suspension and deletion writes an entry to an
audit log naming who did it and to whom. Keep the actor's email address in the
entry rather than only a foreign key, so the record survives their account being
deleted. A permission system with no log tells you what is possible, never what
happened.

### 7 and 8. Rate limiting

**The attack is credential stuffing**: a list of email/password pairs leaked
from another site, tried against yours. Volume is the whole attack, so making
volume expensive defeats it.

**Serverless breaks in-memory limiters.** This is the trap, and it is worth
stating with sources because it sounds like a detail and is not.

Vercel's own guidance is that functions run in "short-lived, isolated
environments" and that it "may spin up hundreds of parallel instances under
load"; the standard advice for anything stateful is an external store. So a
`Map` of counters is per-instance, and an attacker gets a fresh allowance on
every cold one. It is not only serverless: any deployment where more than one
process handles requests, a cluster of workers on one box included, has the
same per-process counters.

Check your library's default rather than assuming it handles this. **Better
Auth's own documentation says rate limit data "is stored in memory by default"
and that this "may not be suitable for many use cases, particularly in
serverless environments", recommending database or secondary storage instead.**
It is also *enabled* by default in production and disabled in development, which
is the combination most likely to mislead: it looks protected, and in
development you never see it work at all.

One caveat worth knowing rather than glossing: Vercel's Fluid Compute lets
several invocations share one instance and its globals. That does not fix the
problem, since there are still many instances, and it introduces a different one
where module-level state is shared across concurrent requests.

A note on reading defaults: Better Auth's docs state a 60 second window, while
the installed 1.6.x source reads `window: options.rateLimit?.window || 10`. The
code is what runs. Set the values explicitly and the discrepancy stops
mattering, which is a good reason to set them explicitly.

And check that the values reach the library. On one site a rate-limit constant
was declared, named and documented, and passed to nothing: the auth config had
no rate-limit block at all, so the library ran its in-memory default while the
constants file read as configured. Assert on the auth config itself, not on the
constants it is meant to use.

Put the counters somewhere shared. A Postgres row per key is enough:

```prisma
model RateLimit {
  key     String   @id
  count   Int      @default(0)
  resetAt DateTime
  @@index([resetAt])
}
```

One upsert with an atomic increment, so two instances racing cannot both read
the same count and both write count+1:

```js
await prisma.rateLimit.upsert({
  where: { key },
  create: { key, count: 1, resetAt },
  update: { count: { increment: 1 } },   // atomic, not read-then-write
});
```

Note what the update does not touch: `resetAt`. The window starts when it is
opened and is left alone; rolling it over is a separate conditional update
(`updateMany` where `resetAt` has passed). A limiter that moves the window on
every hit lets a steady stream hold its own window open for ever, and the
counter never resets for the person it should be protecting. Test that too.

**Limit the whole area by default, and exempt by name.** This is the single
most valuable line in the config. A rule list of "these paths are limited"
leaves every endpoint nobody thought about wide open. A baseline plus an
explicit exemption list means a new auth endpoint arrives protected.

**`/get-session` must be one of the exemptions.** It is not an abuse surface:
you present your own cookie and get your own session back. But it fires on every
page load and every client-side navigation, so under a shared baseline a reader
browsing normally starts being told they are signed out. Note that it commonly
accepts POST as well as GET, so exempting it by HTTP method is not enough.
`/sign-out` is a reasonable second exemption: refusing to end somebody's session
protects nobody.

**Use both keys, because they catch different attacks.** Per IP catches password
spraying: one common password against many accounts from one place. Per email
catches a targeted brute force: many passwords against one account. Neither
covers the other.

**Better, split the per-email key in two.** Key the tight limit by the address
and the caller's IP together (5 failures in 15 minutes, say), and add a much
higher limit on the address alone (100 in 15 minutes) as a backstop. The tight
one still stops a brute force from one place, the backstop catches guessing
spread across many machines, and five failures now close the address only to
the IP that made them. That is three counters, and none of them covers the
others.

**The per-email rule has a real cost, and it should be stated rather than
discovered.** It lets somebody lock a named person out of their own account by
failing sign-in for them five times. That is a denial of service. It is usually
worth accepting, and three design choices keep the cost down:

- **Key the tight limit by caller as well**, as above. The owner signing in from
  anywhere else is unaffected, and shutting them out everywhere takes the
  backstop's hundred failures, which needs many machines rather than a grudge.
- **Count failures only.** Check the counter before calling the handler, and
  increment only when the handler rejects. A correct password then never spends
  an attempt.
- **Clear on success.** A user who gets in is immediately clean again.

Keep the per-IP allowance on sign-in deliberately loose (a school or an office
is one address) and let the per-email rule do the real work. Lower-case the
address before keying, or `Bob@x.com` buys a fresh allowance.

**Fail open.** If the limiter's storage is unreachable, allow the request. A
database blip should not become "nobody can sign in", which is both worse and
far likelier than the attack.

**Say nothing in the message.** No "3 attempts remaining", no "no such account",
and no hint about which rule applied.

**Cap the mail any one address can be sent.** Per-IP limits on password reset
and verification stop one caller. They do nothing against many callers each
asking the site to email the same person. Count sends per recipient as well
(5 an hour is plenty), whoever asks and from wherever, so no number of callers
can flood an inbox through the site. A request past the cap is dropped with the
usual answer, so the cap itself says nothing. And keep the account's name out of
confirmation and reset emails: the account behind them may have been made by
somebody else, with the victim's address and whatever name they chose.

Suggested limits: sign-in 10 per 5 minutes, sign-up 5 per hour, password reset
and verification emails 5 per 15 minutes. Limit POST only; limiting GET
throttles ordinary browsing.

### 9 and 10. Webhooks

Webhook routes are unauthenticated by necessity and they are the routes that
mark orders paid and shipped. A forged POST is a free order. Not only payment
webhooks: a forged delivery event to an email provider's webhook can put any
address on the suppression list and quietly stop the site emailing it.

- **Stripe**: `stripe.webhooks.constructEvent(raw, signature, secret)`. Needs the
  raw body, not the parsed one.
- **PayPal**: verify through their API.
- **Providers that sign a timestamp** (Svix, which several email providers use,
  is one): an HMAC of the message id, the timestamp and the raw body. Check the
  timestamp as well as the signature, and refuse one more than a few minutes
  off, or a captured delivery can be replayed for ever. Resend's bounce and spam
  notices are checked this way (`utils/emailBounces.js` `verifyResendWebhook`,
  503 while `RESEND_WEBHOOK_SECRET` is unset; docs/API.md "Bounces").
- **Providers with no signature at all** (Printful is one): a long random token
  in the URL, set once at registration. This is legitimate when there is no
  alternative, but document that it is a shared secret in a URL.
- **Scheduled jobs.** A cron route is a webhook from your own scheduler and gets
  the same treatment: a bearer secret compared in constant time, and a 404 to
  anybody without it, including everybody when the secret is unset.

**Fail closed when the secret is unset.** `if (!secret) return false`. Failing
open turns a missing environment variable into "anyone can mark any order
shipped", silently.

**Compare secrets in constant time.** `===` returns as soon as two characters
differ, so response time leaks the secret one character at a time:

```js
if (got.length !== expected.length) return false;   // length is not the secret
return timingSafeEqual(Buffer.from(got), Buffer.from(expected));
```

A test that bans `===` on secrets should ban `!==` too: `if (got !== secret)
return refuse()` is the same leak written the other way round.

Also make webhooks idempotent: providers retry, and a replayed event must not
grant a second month or a second refund.

**Claim each effect with a conditional write**, not a read followed by a write.
Marking an order paid is one `updateMany` that matches only while `paidAt` is
null, and only the delivery that changed a row sends the receipt. Fulfilment is
claimed the same way, on a paid order not yet sent, so a capture route and a
webhook racing on one order send it once, and a refunded order is never sent.
Refunds are deduplicated by the provider's refund reference.

That changes what the route should answer when it fails. Once every step is
safe to repeat, answer 500 when the handler throws, so the provider retries; a
200 there leaves a paid order unpaid with nothing coming back to fix it. An
event type the route does not handle is the opposite case: answer 200 and
ignore it, or the provider retries something you will never process.

### 11. Open redirect

Send somebody a link to *your* login page carrying
`?next=https://evil.example`. They sign in on the real site, see the real domain
in the bar, and get handed to a page asking them to confirm their password. The
phish borrows your credibility because the first hop was genuinely you.

The first version of this section offered a string check:

```js
const safeNext = (raw) =>
  raw?.startsWith('/') && !raw.startsWith('//') ? raw : '/account';
```

Both halves are needed, since `//evil.example` is protocol-relative and browsers
treat it as another origin. **But they are not enough.** `/\evil.example` and
`/<tab>/evil.example` start with a single slash and still reach another site,
because browsers read a backslash as a slash and drop tabs and newlines from a
URL. A string check is a guess at how the browser will parse the value. Ask the
parser instead: resolve `next` against the site's own origin, the way a browser
would, and keep it only when the origin is unchanged.

```js
function safeNext(raw, fallback = '/account') {
  try {
    const url = new URL(raw ?? '', SITE_ORIGIN);
    if (url.origin !== SITE_ORIGIN) return fallback;
    return url.pathname + url.search + url.hash; // a path, never a full URL
  } catch {
    return fallback; // anything the parser rejects
  }
}
```

**Have exactly one helper.** One site had its `safeNext` written out twice, once
on the sign-in page and once on registration, so the next fix would have
reached only one of them. Test the helper with `//evil.example`,
`/\evil.example` and a tab-split path, assert every sign-in and registration
page calls it, and fail if a second definition appears.

### 12. Secrets in the bundle

`NEXT_PUBLIC_*` is not a config setting, it is a public announcement: the value
is inlined into the JavaScript every visitor downloads. Nothing warns you.

Two checks: no public variable named like a credential (`SECRET`, `PRIVATE`,
`PASSWORD`, `_TOKEN`, `WEBHOOK`), and no client component (`'use client'`)
reading `process.env` for anything but a public name. Keep an explicit
allow-list for the genuinely-public keys, such as a browser Maps key that is
restricted by HTTP referrer rather than by being hidden.

### 13. XSS

React and similar frameworks escape everything they render, so the only way to
get raw HTML onto a page is the explicit escape hatch
(`dangerouslySetInnerHTML` here; `innerHTML`, `v-html` or `{@html}` elsewhere).
Audit every use, and trace what goes **into** each one, not which function
produced it.

**This section was wrong, and the hole was live.** The first version said ours
"were all `JSON.stringify` of JSON-LD we generated", treated that as safe, and
its test allowed any `__html: JSON.stringify(...)`. Both halves were false. Found
in a November 2026 audit and fixed the same day:

1. **The "generated" data carried user text.** A discussion thread's JSON-LD
   names its author and every person who replied; a public profile names its
   owner. Those names are whatever the member typed, and the auth library
   accepts any string as a name.
2. **`JSON.stringify` is not escaping.** It leaves `<` alone. The browser decides
   where a `<script>` element ends before anything parses the JSON inside it:
   at the first `</script`, even in the middle of a string. So a display name of
   `</script><img src=x onerror=...>` closed the tag, and the rest ran as HTML
   for every visitor to the thread.

**The rule: anything inside a `<script>` goes through one escaping helper.**
That means JSON-LD, inline state, any `window.__DATA__`. Write `<`, `>` and `&`
as JSON unicode escapes, plus the two line separators U+2028 and U+2029, which
are valid in a JSON string but end a line for older JavaScript parsers. The
parsed JSON is identical, so search engines read exactly the same data.

```js
const ESCAPED = { '<': '\\u003c', '>': '\\u003e', '&': '\\u0026' };

export const serializeJsonLd = (data) =>
  JSON.stringify(data).replace(/[<>&]/g, (ch) => ESCAPED[ch]);

// The real helper also escapes U+2028 and U+2029. Build those two characters
// with String.fromCharCode rather than typing their escapes: a raw separator
// inside a regex literal is a syntax error, and some editors and tools quietly
// decode a typed escape into the raw character.
```

Use it for **every** structured-data block, including the ones that look
site-written today. The next feature adds an author, a review or a product name
from a supplier's API, and nobody re-reads the serialiser when it does.

**Then keep markup out of names at the door.** Strip tags and control
characters from display names on sign-up and on every profile update, inside
the auth library's own create and update hooks, so every endpoint that writes
the user is covered rather than only the form you know about. This is the second
line, not the first: the pages are safe without it. But names are also read by
email templates, admin tools and exports, which do not escape the way React
does.

**The other raw sinks the framework does not cover:**

- **HTML email.** Templates are strings, not components, so nothing escapes for
  you. Every value goes through an escape function, attribute values such as
  `href` included. A tracking URL from a third-party API is still input.
- **Links a user supplies** (a profile website, a URL in a comment). Allow
  `http:` and `https:` only. A `javascript:` URL in an `href` is script. Check
  it where the address is saved, for every address stored outside Markdown, not
  only where it is rendered. And render it with `rel="ugc nofollow noopener
  noreferrer"`: `ugc` and `nofollow` tell search engines the site does not vouch
  for the link, which takes the reward out of link spam, and `noopener
  noreferrer` stops the target reaching back into the page that opened it.
- **Markdown from users.** Keep the renderer's raw-HTML support off (no
  `rehype-raw` or equivalent) and its default URL filter on. Give the links it
  renders the same `rel` as above.
- **Uploaded files served inline.** See item 22.

If you must render user HTML, sanitise with a maintained library. Never with a
regex.

**Test it:**

- A guard over every `__html` expression in the source. Allowed: module-level
  constants and the escaping helper. A bare `JSON.stringify(` fails.
- A unit test that puts `</script><img src=x onerror=alert(1)>` into an author
  name, runs the object through the helper, and asserts the output contains no
  `<` and no `>`, and that `JSON.parse` gives back the original object.
- Mutation-test the guard: put one call site back to `JSON.stringify` and
  confirm it fails.

### 14. Mass assignment

```js
await prisma.user.update({ where: { id }, data: { ...body } });  // no
```

Post `{"role":"ADMIN"}` or `{"userId":"someone-else"}` and the ORM persists it.
Name the fields you accept, and fail the build on `data: { ...body }`.

Check server actions as well as routes. An action's argument is a request body
by another name, and `data: { ...input }` in an action is the same bug.

---

### 15. "Somebody could intercept the request and change the id"

This is usually the first worry raised, and it is worth answering carefully
because the framing is wrong in a way that points at the wrong defence.

**Over HTTPS nobody can read or alter the request.** TLS both encrypts and
authenticates it. Wireshark on a shared network gets ciphertext: it can see that
a connection happened and to which host, and nothing else. There is no version
of this attack that involves editing a packet in flight.

**The real attack needs no interception at all.** The attacker is an ordinary
signed-in user with devtools open. They change the id in their *own* request and
send it themselves. There is no packet to catch, because the request is
legitimately theirs and only the id inside it is a lie.

So the defence is a rule about trust, not about transport:

> The session cookie is the only thing that says **who you are**.
> Every other id in the request says only **what you are asking for**.

A route may take a *record* id from the URL. It must never take a *user* id from
the URL, the query string or the body and use it to decide whose data to return,
because all three are typed by the caller. Nor may a write take the owner from
the payload: `userId: body.userId` lets a caller create a record in somebody
else's account. A server action's arguments are typed by the caller too, so no
action takes a `userId` argument either: it reads the session, like a route.

Test every one of those paths in, plus the cookie flags. A session cookie
readable by JavaScript can be taken by any XSS on the page (`httpOnly`), one
sent over plain HTTP can be read off the wire (`secure`), and `sameSite: 'none'`
re-opens CSRF.
Most auth libraries default these correctly, so the test is that nothing has
overridden them.

### 16. Locking somebody out through your own limiter

Covered in full under 7 and 8, and listed separately because it is the one place
where a security control becomes the attack. Per-email rate limiting is the
right call and it hands an attacker a way to keep a named person out of their
own account. Three things reduce it to a nuisance rather than a weapon: key the
tight limit by the address and the caller together, so failures close the
address only to the IP that made them; count only failed attempts, so submitting
the correct password never spends one; and clear the counter on success. Test
all three directly.

The same applies beyond sign-in. Any limit keyed on somebody else's address,
registration included, should count failures rather than requests: a limit
that counts requests lets somebody keep a named person from registering by
submitting their address five times.

---

### 17. Response headers, and an honest CSP

Six headers, each one line of config, each closing a real attack:
`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`,
`Permissions-Policy`, `Strict-Transport-Security` (production only, or it
forces an HTTPS upgrade on localhost) and `Content-Security-Policy`.

**The CSP needs an honest conversation about `unsafe-inline`.** On a framework
that server-renders, you will have inline scripts: a theme script that must run
before first paint, and the framework's own hydration scripts whose content
changes every build. That leaves three options:

1. **A per-request nonce.** The strongest, and it costs static generation:
   reading a nonce opts every page into dynamic rendering. On a content site
   whose whole performance model is static output, that is a bad trade.
2. **Hashes.** Unmaintainable once the framework's own inline scripts move.
3. **`'unsafe-inline'` on `script-src`**, and be clear about what remains.

We took the third. Write down what it still buys, because it is more than
people assume:

- `object-src 'none'` kills plugin and object embeds outright.
- `base-uri 'self'` stops an injected `<base>` rewriting every relative URL on
  the page, which is a full site takeover from one tag.
- `form-action 'self'` stops an injected form posting a password elsewhere.
- `frame-ancestors` handles clickjacking, and is stronger than X-Frame-Options.
- A named `script-src` still blocks `<script src="evil.example">`.

What it does not stop is an injected *inline* script, or an inline event
handler such as `onerror=`: `'unsafe-inline'` permits both. So the trade is only
defensible while nothing renders user-supplied HTML, and that includes user text
inside a JSON-LD block (item 13). **If that ever changes, the nonce
conversation reopens.**

Two things to forbid outright, because neither has an excuse:
`'unsafe-eval'`, and `script-src https:` or `script-src *`, which lets any host
on the internet serve you code. The one place `'unsafe-eval'` belongs is
development, where React uses it to rebuild server stack traces in the error
overlay. Add it by environment, never write it into the policy list itself, and
assert that the production header carries none.

**Verify it in a browser.** A too-strict CSP does not error on the server. It
silently stops a stylesheet or a script and the page looks subtly wrong. Load
the real pages headless and collect console violations; we checked 22 pages
across three sites before shipping.

**Name what the browser really talks to.** A browser that uploads straight to a
storage bucket needs the bucket's endpoint in `connect-src`, and a preview of
the chosen file needs `blob:` in `img-src`. Each new third-party script, frame
or API origin goes into its matching directive in the same change that adds it.

**Roll it out in stages, not in one change:**

1. **Ship what needs no decision first.** `base-uri 'self'`, `object-src
   'none'`, `form-action 'self'` and `frame-ancestors` do not touch inline
   scripts, so they can be enforced on day one while the `script-src` question
   is still open. Four directives are far better than none, and `base-uri` alone
   closes the one-tag takeover. `frame-ancestors` in particular cannot break a
   page a visitor opens directly.
2. **Send the full policy as `Content-Security-Policy-Report-Only`.** It blocks
   nothing and reports what it would have blocked to an endpoint you control.
   Store the reports.
3. **Generate the traffic rather than waiting for it.** Drive a real browser
   with the end-to-end suite across what a visitor touches (the home page,
   listings, profiles, the account area, admin, auth), then query the stored
   reports grouped by directive and blocked URI. Every row is something the
   policy does not yet allow. Widen it, and repeat until the reports go quiet.
4. **Switch to enforcing as its own change.** Rename the header to
   `Content-Security-Policy` and change nothing else in that change, so a
   breakage has only one possible cause.
5. **Tighten `script-src` last.** It is the directive that needs a nonce
   threaded through the layout, and the one most likely to break the
   framework's own bootstrap.

Do not store `script-sample`, the fragment of inline script a browser attaches
to a report. On a page that renders somebody's profile it can contain their
data, and a report table is one you keep.

**Strict-Transport-Security goes on last, and slowly.** It is the one header
that makes a site unreachable rather than merely insecure, and browsers remember
it for as long as `max-age` says. Turn it on once the TLS setup is settled, and
start at `max-age=300`, not a year. Raise it once nothing has broken.

### 18. Rate limits that silently do nothing

If you have an in-memory limiter and you move to serverless, **every limit you
have quietly stops working** and nothing tells you. Each request can land on an
instance with its own empty counter, so "5 per minute" becomes "5 per minute per
instance". The limiter still returns `{ ok: true }`. The tests still pass. The
comment at the top of the file still says it is fine, because it was, on the old
box.

Move the counters to something shared, and then **assert that no route or
server action uses the in-memory version**, because a single reverted import
puts one endpoint back to per-instance counting and looks completely normal.

Two failure modes to test for while you are there. An un-awaited async limiter
returns a Promise: `promise.ok` is `undefined`, so `if (!rl.ok)` is always true
and the route 429s everybody, or `if (rl.ok)` never limits at all. And a
positional call to an options-object function puts a string where the options
go, leaving `max` undefined and the route unlimited. We had exactly that on two
routes, green, until `no-undef` caught it during the migration.

**Per account is not enough when accounts are free.** A limit on signed-in
writes that counts only per account resets every time somebody makes another
account. Count the writes that create content (posts, comments, votes, reports,
uploads) twice: per account, and per address at a few accounts' worth (five,
say), so cycling through throwaway accounts from one address does not reset the
limit. Then make a throwaway account cost something: require a confirmed email
address before any of those writes, and put bans on the address rather than on
an account that can be replaced in a minute.

**Votes are the write most worth stuffing**, because the count is the whole
point of them. Two more rules there. Change a vote with a write conditional on
the value just read, so two racing requests move the counters once rather than
twice. And take an account's votes off the counters before the account is
deleted, on every deletion path (the user's own and the admin's), or the counts
keep the votes of people who are no longer there, and somebody who deletes their
account and registers again has voted twice.

Reads are usually left unlimited (items 7 and 8). The exception is a public
read that does real work on demand, such as the next page of a thread's
comments: limit that per address.

### 18b. The three ways a limiter goes missing

The first two were found on one site, weeks apart, and the third on another.
None of them showed up as a failure.

**A route with no limiter at all.** The obvious test asserts that every route
*already using* a limiter uses the shared one. It says nothing about a route
using none, so a new write endpoint ships green. This is the failure mode
concurrent work produces: a feature lands, follows most of the conventions, and
the one it misses is the one nothing checks. Ours was found only because
somebody happened to ask whether new work had landed while an audit was running.

The fix is an assertion with an **explicit exemption list carrying reasons**:

```js
const EXEMPT = {
  '/store/currency/route.js': 'sets a display preference, touches nothing',
  '/newsletter/subscribe/route.js': 'limited by the double opt-in send instead',
};
```

Metering everything would be silly, so the list is necessary. Requiring a reason
is what makes it useful: adding a route means either wiring a limiter or writing
down an argument. "Probably fine" is not a reason. And assert that no exemption
names a route that has since gained a limiter, or the list fills with lies and
stops being read.

**Server actions need the same assertion.** On a site where every write is a
server action, a test over route files covers nothing: one site had sixteen
action files and one of them was metered. Every exported action either meters
or is named in the exemption list with its reason, and a reason of "fine"
fails.

**Writing the list is an audit in itself.** On one site it turned up an admin
route that emails every member and cannot be recalled, with no limiter at all:
a double-click sent it twice. Being admin-only is not an exemption. Anything
irreversible wants a limit, or a claim that makes a repeat harmless (item 9),
whoever is allowed to call it.

**A limiter hidden in a helper.** This one is worse, because the route looks
clean:

```js
const limited = storeProxyLimit(request);   // in the route
```

A helper in a library file can call the in-memory limiter while every route that
uses it reads as correct. Each endpoint then counts per serverless instance, and
a scan that searches only `route.js` files sees nothing wrong.

So scan the library directory too, not just the routes. And assert that any
helper which meters is **async**: the shared store is a database call, so a
helper that is still synchronous cannot be using it, whatever it appears to say.

**A limiter bypassed rather than missing.** The auth library's limiter runs in
its own HTTP router, so it sees requests to `/api/auth/*` and nothing else. A
server action that registers or signs people in by calling the library's API in
process (`auth.api.signUpEmail(...)`) never reaches that router. One site had
two registration paths with different protection: the registration page went
over HTTP and was limited, and the sign-up funnel most people actually came
through was not limited at all. Nothing in the funnel's code looked wrong,
because the defence it was missing lives in another package. Meter every
in-process call to the auth library yourself, on the keys from items 7 and 8,
counting failures and clearing on success (item 16), and fail the test on any
such call that is not wrapped.

### 19. The framework under your correct code

**Do this one first.** Every other item on this list guards code somebody here
wrote. This one guards the far larger amount of code nobody here wrote, and on
our audit it was the single biggest finding: the sites were running Next 16.1.1
with **fourteen open advisories** against it. Not one line of our code was
wrong. The framework under it was, and nothing had ever looked.

**Read the severities rather than the count**, because fourteen sounds worse
than it is and the number is not the point. Checking each one:

- **The one that mattered: GHSA-26hh-7cqf-hhc6, CVSS 7.5 high.** A middleware
  and proxy bypass in App Router via segment-prefetch routes, described as
  enabling authentication bypass with high confidentiality impact. On a site
  where middleware gates anything, that is the whole ballgame.
- **Several genuine denial-of-service issues**, which matter but do not expose
  data.
- **GHSA-vfv6-92ff-j949, the RSC cache poisoning: CVSS 3.7, low**, and it needs
  a shared cache with weak response partitioning. It was described in an earlier
  draft of this document as one of the serious ones. It is not, and saying so
  wrongly is the sort of thing that gets a whole report discounted.

Note also that **each advisory has its own fix version** and they are not the
same: the middleware bypass was fixed in 16.2.6, the cache poisoning in 16.2.5.
The version your auditor reports is the lowest one that clears the *whole set*,
which is what belongs in the floor.

Dependency risk is invisible in a way the others are not. No test fails, no page
breaks, nothing logs. A version that was fine the day it was pinned quietly
stops being fine, and the only signal is a command nobody runs.

**Audit production dependencies, not everything.** `npm audit` on the full tree
is mostly noise from build and test tooling, and noise is why people stop
reading it. Ours reported nine high-severity issues; after excluding dev
dependencies and upgrading the framework, **zero reach production**. The rest
were the Prisma CLI, jsdom and an auth CLI, none of which ship. Add a script so
the honest number is one command away:

```json
"audit:prod": "npm audit --omit=dev --audit-level=high"
```

Be aware that `--omit=dev` still walks devDependencies' transitive trees, so
check what actually pulls a flagged package before treating it as live
(`npm ls <package>` shows the chain).

**Read npm's suggested fix before taking it.** It commonly proposes dropping a
direct dependency by a major version to escape a transitive one, which can break
the layer it sits under or fix nothing. Where a package pins a vulnerable
release of something it depends on, an `overrides` entry in `package.json` can
force the fixed release instead. Check the output is unchanged (a stylesheet
that compiles byte for byte the same, a CLI whose commands all still run), write
down beside it why it is there, and remove it once the package ships its own
fix. Where that is cheap, get the full `npm audit` clean as well as the
production one: a clean report makes a new advisory stand out, and a long
familiar one hides it.

**Then hold the line with a version floor test.** Do not run `npm audit` inside
a unit test: it needs the network, its answer changes without the repo changing,
and a suite that goes red on a quiet morning is a suite people learn to ignore.
Put the audit in CI on a schedule, and put in the unit suite the thing that IS a
fact about the repo:

```js
const FLOORS = {
  next: { min: '16.3.3', why: 'below this, 14 advisories including ...' },
};
```

Assert three things, because each fails differently:

1. **The declared range is at or above the floor.** This found a live gap for
   us: `package.json` said `^1.4.12` for the auth library while 1.6.23 was
   installed. The install was fine, the *declaration* was not, and a lockfile
   refresh could legitimately have resolved to a vulnerable version.
2. **The installed version is too.** A safe range means nothing if the lockfile
   was never refreshed.
3. **It is not pinned exactly.** A caret range is what lets the next patch
   arrive on its own; an exact pin silently stops receiving fixes.

Record the advisory IDs in the `why` string. When the test fails in a year,
whoever reads it needs to know what the floor was protecting against. When a new
advisory lands, move the floor up to the fixed release in the same change as the
upgrade, and add its ID to `why`.

### 20. Unbounded free text

The rate limiter caps how **often** somebody can post. Nothing caps how **much**.
A signed-in account posting one allowed request at a time can put arbitrary
megabytes into a `TEXT` or `Json` column, neither of which has a length of its
own, and every request looks completely normal.

This is the clearest example of the blind spot that matters most in this whole
document: **not a missing defence, a defence that was not applied everywhere.**
On our sites the comment route capped user text at 5,000 characters. The journal
beside it, which is the largest free-text surface on the site, capped nothing at
all. Both had been reviewed. Nobody had compared them.

So the useful audit question is not "do we sanitise input" but **"which of the
routes that accept text do not"**. Enumerate them and look at the difference:

```text
15 of 17 write routes sanitise   <- fine, look at the 2
 9 of 18 write routes sanitise   <- something is systematically missing
```

Truncate rather than reject. Somebody who has just typed out something long
should not lose it to a validation error.

And keep the ceiling separate from sanitising. Stripping `<...>` from a field
where somebody might reasonably write `the <thing> in the corner` eats their
words for a risk that does not exist when nothing renders it as HTML. The bound
is the security control; the stripping is a different decision.

**Put the ceiling where every writer passes.** A display name is written by your
profile form, and also by the auth library's own sign-up and update-user
endpoints, which never go through your action. Cap it in the library's create
and update hooks (the same place item 13 strips markup from names), or the form
is bounded and the endpoint beside it is not. A new text input gets its ceiling
in the same change that adds it.

### 21. CSRF

Usually already handled, and worth confirming rather than assuming. A modern
auth library will layer three things and have them all on by default:

- **`SameSite=Lax` session cookies**, so the browser will not send the cookie
  with a cross-site form post.
- **An Origin/Referer check** against an allow-list of trusted origins.
- **Fetch Metadata** (`Sec-Fetch-Site`) for the first-login case, where there is
  no cookie yet for SameSite to protect.

Server actions sit outside the auth library, so they get a fourth layer from the
framework: **Next.js compares a Server Action's `Origin` header to its `Host`**
and aborts the request when they differ. That is on by default too. If the site
is reached through a proxy or a second domain, `serverActions.allowedOrigins`
lists the extra origins; derive it from the site URL setting rather than typing
the domain in a second place. The check is the framework's own code, so it is
only as good as the framework version: at least one release has let a request
with a `null` Origin straight past it, which is another reason item 19 comes
first.

Nothing to build, then. But there are three one-line ways to switch it off, so
test for all of them: `sameSite: 'none'` sends the cookie on every cross-site
request and hands CSRF straight back, and a wildcard in either the trusted
origin list or `serverActions.allowedOrigins` trusts everybody. Confirm the
base URL is set too, since it is what the allow-list defaults to.

### 22. Executable uploads, and uploads nobody confirms

An upload feature lets a stranger put a file on a host that serves it under a
name the site gave it. Three things go wrong: the file is something a browser
will run, it is far bigger than anything the feature needs, or it is never used
and sits in the bucket for ever.

**Allow types per resource, and only what the feature needs.** Validate every
upload's key prefix and content type against a per-resource allow-list, in the
media service rather than in each route. And read that service when auditing,
not just the route: one audit reported that an upload route accepted any content
type it was given, when the service behind it had been validating all along.

**No SVG, HTML, XML or script type in any list.** An SVG is an XML document that
can carry `<script>`, and a bucket typically serves it inline with no
`Content-Disposition`, so an uploaded SVG is a page of somebody else's script at
an address you handed out. If the media host is a separate origin from the site
it is defacement and phishing rather than session theft, which is better but not
fine. Images are raster only (PNG, JPEG, WebP, GIF). A resource any member can
write to accepts raster images and playable video (MP4, WebM): nothing a browser
would run or open as a document.

**Say who may upload into each resource.** Mark each one for its uploader:
members, admins, or the server only. Mint an upload only into a resource marked
for whoever is asking, so a folder only the server writes (an approved copy, for
example) is uploaded into by nobody. A member uploads only into the folder of a
record they own, or of a new id nobody has used.

**Sign the limits into the upload.** With presigned URLs the browser uploads
straight to the bucket and no file passes through the site's own functions, so a
size checked when the upload is confirmed is checked too late: a caller who
never confirms has already stored the file. Check the size when minting the URL
and sign it into the upload as `Content-Length`, so storage itself refuses a
larger file. Sign the content type the same way. On confirm, check the type the
bucket actually stored, and confirm only a file the same account uploaded.

**Limit the mint, not only the confirm.** On one site the member upload action
minted a presigned URL for any signed-in member, and its only bound was a count
of photo rows. Rows were written on confirm, so a caller who never confirmed
never moved the count and could sign URLs in a loop, each good for ten minutes
and five megabytes of bucket. The staff version of the same action had been
metered for exactly that reason, with a comment saying so. The member-facing
one, reachable by anybody who had registered, had nothing: one had been looked
at, and the two had never been compared. Meter the mint per account (item 18).

**Sweep what nobody uses.** A storage lifecycle rule cannot tell a file in use
from one nothing will use, so a scheduled job does it: delete uploads not
confirmed within an hour, and, after a grace period of a couple of days, any
confirmed upload that no record refers to. Read uploads in upload order a page
at a time, so a backlog of files in use cannot hide the rest. An edit that drops
or replaces a file, and deleting a record, take the unused files down at once
rather than leaving them for the sweep; a record that is only taken down keeps
its files, so it can be restored. The sweep's route is a cron route (item 9): a
bearer secret compared in constant time, and 404 to anybody without it.

**Delete dead configuration.** On one set of sites, two of three configured
upload resources turned out to be referenced nowhere in any of the codebases.
Config that describes a feature nobody built still widens the surface a reader
thinks exists.

**Test it:**

- Every allow-list in the media config is free of SVG, HTML, XML and script
  types, and every member-writable resource lists only image and video types.
- The mint signs a `Content-Length`, refuses a size over the ceiling, and
  refuses a resource not marked for the caller.
- Confirm refuses a file another account uploaded and a stored type that is not
  on the list.
- The sweep deletes an unconfirmed upload past its hour and an unreferenced one
  past its grace period, and keeps a file a record still uses.

### 23. Making our server fetch an address a stranger chose

Any endpoint where somebody picks a URL and the server goes and fetches it: a
link preview, an import from a URL, a site scanner, an image proxy. Left alone
that reaches everything the server can reach and nobody else can: the cloud
metadata endpoint on 169.254.169.254 that hands out credentials, a database on
localhost, and every admin panel on the private network the box sits in.

Three things, in one guard that every such fetch goes through.

**Check the resolved address, not the hostname.** A blocklist of names does not
work, because the attacker owns the DNS. `evil.example` with an A record of
127.0.0.1 is a valid answer and costs nothing to arrange. So resolve the host
and check every address it answers with. Any private one refuses the whole name,
which also covers the rebinding pair where a name answers with one public
address and one private: validating the first while fetching the second is the
hole.

**Connect to the address you checked.** Resolving the name for the check and
then letting the fetch resolve it again leaves a gap between the two: an
attacker's DNS can answer with a public address for the check and a private one
a moment later for the fetch, with a time-to-live of zero. Pin the connection to
the address that passed (a custom `lookup` on the HTTP agent, or the HTTP
client's connect option), and keep the original host name for the `Host` header
and TLS.

**Walk redirects by hand.** `fetch` follows them by default, which means only
the first hop was ever checked. A public host answering `302` to
`http://169.254.169.254/` walks straight in. Follow the chain with
`redirect: 'manual'`, resolving and checking each hop, to a limit of five.

**Keep refusals vague.** "That address cannot be reached from the public
internet" for every rejection. Confirming "that one resolved but is internal"
turns the endpoint into a way of mapping the private network one guess at a
time. For the same reason a DNS failure and a private address give the same
class of answer rather than distinguishable ones.

Ranges refused, IPv4: `0/8`, `10/8`, `100.64/10`, `127/8`, `169.254/16`,
`172.16/12`, `192.0.0/24`, `192.0.2/24`, `192.88.99/24`, `192.168/16`,
`198.18/15`, `198.51.100/24`, `203.0.113/24`, and everything from `224/4` up.
IPv6: `::`, `::1`, `fc00::/7`, `fe80::/10`, multicast, and both spellings of an
IPv4-mapped address (`::ffff:127.0.0.1` and `::ffff:7f00:1`). Anything that does
not parse is refused, because "we could not tell" and "safe" are not the same
answer and only one of them is safe to guess.

**Every fetch path, not only the first.** One site's guard checked the address
and then handed the URL to a crawler library that followed redirects on its own,
so a server that answered `200` to the guard and `302` to the crawl a second
later still got one request out of it. Re-checking the address the crawler
finally landed on, and withholding the result when it is private, closes the
disclosure: the attacker learns nothing. Closing the blind request as well needs
`redirect: 'manual'` inside the library. Any library that fetches on its own is
a second fetch path; find each one, and write down the residual if it cannot be
closed yet.

**Two rate limits, not one.** Per IP, because a fetch costs seconds of a
request handler. Per target host, because the party at risk is the site being
fetched: without it, a page anybody can reach with no account will fetch any
site on demand, which is a small denial-of-service tool with your name in the
user agent.

**The fetch you did not write.** The framework's image optimiser fetches too.
In Next.js, `images.remotePatterns` is the allow-list for `/_next/image`, and
every host on it can be fetched and resized through your domain, on your
bandwidth, by anybody who can write a URL. One site still carried a template's
`*.amazonaws.com` entry there, which is every bucket on that service. List the
exact hosts you serve images from, no wildcard host, and remove an entry when
the feature that needed it goes. The framework has had SSRF advisories of its
own as well, which is item 19's job.

**Test it:**

- Feed the guard loopback, 169.254.169.254, the private ranges, both spellings
  of an IPv4-mapped address, a name that resolves to one public and one private
  address, and something that does not parse. Assert each is refused, all with
  the same message.
- Assert `redirect: 'manual'` on every fetch of a caller-supplied URL, and that
  the hop limit holds.
- Assert the fetch connects to the address the guard checked: stub DNS to answer
  public then private, and expect no connection to the private one.
- Assert `remotePatterns` names no wildcard host.

## Things this baseline does not cover

Stated so nobody reads the checklist as a clean bill of health:

- **New advisories.** Item 19 holds a floor against ones we know about. Only a
  scheduled `npm audit` finds ones published tomorrow. Nothing here looks at
  what you installed beyond those floors.
- **Denial of service.** Rate limiting slows credential stuffing; it is not DDoS
  protection. That belongs at the CDN.
- **Anything the host does**: TLS termination, WAF, DDoS. Check your platform's
  defaults rather than assuming them. Response headers are not in this list:
  they are yours to set, and item 17 covers them.
- **Penetration testing.** These are unit tests over source shape. They prove a
  pattern is present, not that a running system resists a determined attacker.
- **Social engineering and password reuse by your users**, which is what
  credential stuffing exploits in the first place. Consider offering 2FA.
- **Logs and secrets in them.** Check nothing logs a token, a session or a
  password on the error path.
- **The caller's address behind another proxy.** Every per-address limit reads
  the client's IP from a header, usually the first `X-Forwarded-For` entry. That
  is safe only where the host overwrites the header. Behind a proxy that
  appends to it instead, the first entry is whatever the client sent, and a
  client can forge its address and buy a fresh allowance on every request.
  Check which your host does, and check again when anything is put in front of
  it.
- **Session revocation with a cookie cache.** An auth library that keeps a
  signed copy of the session in a cookie (Better Auth's `session.cookieCache`)
  ends another session only when that copy expires, often five minutes, not at
  once after a sign-out elsewhere or a password reset. Whatever is read from the
  database on every request that needs it (roles, bans, deleted accounts) still
  applies immediately, which is item 6's rule doing its job.
- **Hotlinked media.** Where users can embed a picture or video by URL instead
  of uploading it, the remote host can change the file after a moderator has
  approved the post, and every reader's IP address reaches that host. Tying
  approval to the version reviewed (approve against the `updatedAt` the
  moderator saw) covers the text, not the remote file.

Two more that were looked at on our sites and deliberately left, so the next
person does not have to rediscover that they are open rather than checked. (A
third, SVG uploads, was here until it got its own item: see 22.)

- **Email enumeration on sign-up.** Deliberately parked, and written down so it
  is a decision rather than an oversight.

  Forgotten-password is already clean: the auth library answers success for an
  unknown address, and the client swallows send failures so a real failure looks
  identical to a success. That was built on purpose and there is a comment
  saying so.

  Sign-up is the open one. Nearly every auth library answers "an account with
  this email already exists" on a duplicate registration, because the honest
  alternative confuses people who forgot they had signed up. That response is a
  working oracle: type an address, learn whether it has an account here. How
  much that matters depends entirely on what your site is: on a shop it is
  usually a privacy question rather than a security one. Decide deliberately.

  **Measure before changing anything.** Register an address, attempt it again,
  and attempt one that has never been used. Compare status code, body **and
  response time**: a real address that reaches a password hash comparison takes
  measurably longer than one that returns immediately, and timing is the vector
  people forget to look at. If the three responses are already uniform there is
  nothing to do.

  If they are not, the fix is to make sign-up always answer "check your email",
  and send either a verification mail or a "you already have an account, here is
  a reset link" mail. That is a real UX change, not a patch, which is the other
  reason it is parked.

  Two things decide whether that fix is open to you. In Better Auth the
  duplicate-registration answer follows `requireEmailVerification`: with it off,
  sign-up answers "user already exists". And a uniform answer only works if
  signing up starts no session, because a sign-up that signs you in cannot look
  the same for an address that already has an account. One site has since built
  it that way: signing up starts no session, every address gets the same "check
  the inbox", the owner of an existing account is emailed instead, and sign-in
  failures and password reset answer alike for every address too.
- **Two-factor authentication.** Not offered, and the largest single
  improvement still available to any site with accounts. Planned rather than
  dismissed: the shape, the cost (nothing, TOTP is arithmetic not a service) and
  the order to build it in are worth writing up as a plan before the build. Where
  a project has one, its "This site" section says where.

  One site has since built it for staff accounts first, which is the right
  order: those are the accounts one phished password turns into the whole
  database. Three things it had to get right. Once a second factor is on, a
  password alone starts no session, and every other way in has to respect that
  too: a social sign-in skips the second factor unless it is refused for that
  account, by redirect and by ID token both. Code guesses are limited per
  address and lock the account after too many, or six digits are a short
  brute force. And the accounts that can change roles are required to have it
  (item 6a), rather than merely offered it.

## Why the tests look the way they do

Most of these are static assertions over the source rather than behavioural
tests, which is a deliberate trade.

A behavioural test proves one route works today. An assertion over every file
matching a pattern proves the rule holds for routes nobody has written yet, and
that is where the risk is: not in the code that was audited, but in the code
added next month by somebody who did not read the audit.

**Strip comments before matching.** A comment naming a banned pattern should
not fail a test, and a comment mentioning a required one must not pass it. The
`code(src)` in item 2 is that step.

**Mutation-test every one of them.** Break the thing on purpose, confirm the
test fails, put it back. A security test that cannot fail is worse than no test,
because it reads like a guarantee.

This is not a formality. Writing mutations against our own suite found
**seven assertions that were inert**, and every one of them had been green from
the day it was written:

1. **Ownership.** Asserted the route mentioned `userId`, which it always does
   because that is where the session is read. Deleting the `where` clause left
   it passing. Fixed by stripping the session-reading lines first, then
   requiring the id to still be used.
2. **Constant-time comparison.** Asserted the file matched `timingSafeEqual`,
   which the *import line* satisfies. Replacing the call with `===` left the
   import and the test green. Fixed by requiring the call, `timingSafeEqual(`.
   The same trap turned up again on another site, in a test that sliced the
   source from `} catch` to the first mention of `clearRateLimit`. The first
   mention was the import line, so it compared against an empty string and could
   never fail. Anchor a slice to the function body, not to the first mention of
   a name.
3. **Webhook fails closed.** Asserted a negated secret appeared near a refusal.
   In one file that was satisfied by an unrelated `expected.length) return
   false` further down, so flipping the real guard to `return true` passed.
   Fixed by parsing each `if (!secret) return X` and checking X.
4. **Mass assignment.** Listed variable names (`...body`, `...json`) and missed
   `data: { ...(await r.json()) }`, which is the same bug written inline.
5. **The same test again**, after the fix: an edit had turned the `\b` in its
   regex into a literal backspace byte, so it matched nothing at all. Caught
   only because the mutation still passed after a fix that should have worked.
6. **Ownership on a body-supplied id**, twice. First because `userId` survived
   in an unrelated rate-limit key, `rescripts:${userId}`. Then, after stripping
   template literals, because the file exported both GET and POST: breaking the
   scoping in POST left GET's legitimate use in the file and the check was
   file-level. Fixed by splitting on the exported handlers and checking each on
   its own.
7. **A guard that asserted the codebase contained something.**
   `expect(bodyIdRoutes.length).toBeGreaterThan(0)` is wrong for a site that
   legitimately has none, and dropping it entirely would let the block pass
   vacuously if the detector ever stopped matching. Replaced with a test of the
   detector against fixed samples. The other half of the same rule: where the
   site does have matches, assert the list is not empty before checking each
   one, or a broken glob checks every one of none. A test that every webhook
   proves its sender starts by asserting there is at least one webhook.

Two lessons in those. **A regex that silently matches nothing looks identical to
a regex that finds nothing wrong**, and no amount of reading the test tells them
apart. And **file-level checks are usually too coarse**: a route file often
exports several handlers, and a defence removed from one leaves the others'
correct code sitting there satisfying the assertion.

An eighth was found later. It was not inert but wrong, which is worse, because
mutation testing cannot find it. The XSS guard (item 13) allowed any
`__html: JSON.stringify(...)`, because the rule it encoded said that was safe.
Every mutation of it failed exactly as it should; the definition of "safe" was
the bug, and a live script-injection hole sat behind a green test. So a third
lesson: **for every allow-list in a guard, ask what it lets through and whether
a user's text can reach it.** An allow-list keyed on a function's name says
nothing about the data that goes into it. Trace one real user value (a display
name is the classic) from the form to every place it is written out, and check
each of those places against the guard.

Automate it: a script that applies each mutation, runs the suite, asserts the
named test fails, and restores the file. Ours lives outside the repo and is
re-run whenever an assertion changes.

<!-- SITE NOTES BELOW. Everything above this line is the master copy, replaced whenever the master changes: edit it only in Dummys/NextDummy/docs/SECURITY-BASELINE.md, then run `node Dummys/sync-security-baseline.mjs --write`. Everything below this line belongs to this site and is never overwritten. -->

## This site

### How this site implements each row

This is the per-site baseline this site inherited from the NextDummy template, in the format used
before the master above was merged (28 November 2026): how each row is implemented, and which test enforces it. It was written for the template, so check it against this site's code.
The master above is the full generic version; this section says what this site actually does.

The attacks this site defends against, the defence as it is implemented here, and
the test in `test/unit/` that keeps it in place.

Most of the tests are static assertions over the source rather than behavioural
tests. An assertion over every file matching a pattern covers routes and actions
that have not been written yet, which is where a missed check is most likely to
appear. [How the tests work](#how-the-tests-work) covers what that means when
adding or changing one.

---

#### Summary

| # | Attack | Defence | Enforced by |
| --- | --- | --- | --- |
| 1 | SQL injection | Prisma parameterises every query; no raw escape hatches | `security.test.js` |
| 2 | Reading another user's records (IDOR) | Every query on user-owned data is scoped by the session user id | `security.test.js` |
| 3 | Confirming a record exists | 404, never 403, on someone else's record | `security.test.js` |
| 4 | Admin area reachable by users | `getAdminUser` on every admin route, page and action | `security.test.js`, `securitySurface.test.js` |
| 5 | Making yourself an admin | `role` is `input: false` in Better Auth | `security.test.js` |
| 6 | Stale privileges | The role is read from the database, not the session | `security.test.js` |
| 7 | Credential stuffing | Auth POSTs rate limited, counters in Postgres | `authRateLimit.test.js` |
| 8 | Password spraying and targeted brute force | Two keys: per IP and per email | `authRateLimit.test.js` |
| 9 | Forged webhooks | Every webhook proves its sender and fails closed | `securitySurface.test.js` |
| 10 | Leaking a secret through comparison timing | Constant-time comparison | `securitySurface.test.js` |
| 11 | Open redirect after sign-in | `next` kept only when it resolves to this site's origin | `securitySurface.test.js` |
| 12 | Secrets in the JavaScript bundle | Nothing private behind `NEXT_PUBLIC_` | `securitySurface.test.js` |
| 13 | XSS | Framework escaping; no raw HTML; JSON-LD through `serializeJsonLd` | ESLint `no-restricted-syntax`, `jsonLd.test.js` |
| 14 | Mass assignment | Fields named one at a time; no spread of input | `securitySurface.test.js`, `security.test.js` |
| 15 | Changing the id in a request | Identity comes from the session cookie only | `security.test.js` |
| 16 | Locking a user out through the limiter | Only failed sign-ins count; success clears the counter | `authRateLimit.test.js` |
| 17 | Injected script tag, clickjacking, `<base>` rewriting | Security headers and a CSP | `headersAndLimits.test.js` |
| 18 | Rate limits that silently do nothing | Shared counters, and a limiter on every write | `headersAndLimits.test.js`, `writeRouteLimits.test.js`, `security.test.js` |
| 19 | A vulnerable framework under correct code | Version floors and a production audit | `dependencies.test.js` |
| 20 | Unbounded free text | Length ceilings on contact, profile and newsletter input; none on the checkout address | Review |
| 21 | CSRF | SameSite cookies, trusted origins, Server Action origin check | Review |
| 22 | Executable uploads | Content-type allow-lists with no SVG, HTML, XML or script | `uploadTypes.test.js` |

---

#### The detail

##### 1. SQL injection

Prisma sends the statement and the values to the database separately, so a value
can never be parsed as SQL. `'; DROP TABLE users; --` typed into a form is stored
as that literal string.

The exposure is the raw escape hatches, and there are three:

1. **`$queryRawUnsafe` / `$executeRawUnsafe`** take a string. They can be used
   safely with positional parameters, but the safe use is rare and the unsafe use
   is total.
2. **`Prisma.raw()`** works *inside* a tagged template, so this looks like the
   safe form and is a straight injection:

   ```js
   prisma.$queryRaw`SELECT * FROM "User" WHERE name = ${Prisma.raw(input)}`
   ```

3. **A hand-made object that mimics `TemplateStringsArray`.** `$queryRaw` tells
   safe from unsafe by the *shape* of its argument, and JavaScript allows that
   shape to be faked. Rare enough not to test for, but it means "only the tagged
   template is used" is not by itself a guarantee.

`security.test.js` fails on `$queryRawUnsafe`, `$executeRawUnsafe` and
`Prisma.raw(` anywhere under `src/` or `prisma/`. The tagged `$queryRaw`
template is parameterised and allowed.

##### 2 and 3. Reading another user's records

Every route that takes an id from the URL or the body is a place where the
ownership check can be forgotten, and the bug is invisible in review because the
happy path works. Two checks are needed, and they are not the same:

```js
const userId = session?.user?.id;
if (!userId) return unauthorised();          // 1. signed in
const order = await prisma.order.findFirst({
  where: { id, userId },                     // 2. owned by the caller
});
```

Signed-in-only is the common half-fix: every account can then read every record.
`src/app/account/orders/[id]/page.jsx` is the pattern: it redirects an anonymous
caller to sign in, then queries with `{ id, userId }`.

A page a guest must reach without a session cannot scope by user, so it scopes by a
signed token instead. The checkout success page shows an order only to the
signed-in account that placed it, or to whoever holds the access token the checkout
redirect carries: an HMAC of the order id with `BETTER_AUTH_SECRET`
(`src/lib/store/orderAccess.js`), compared in constant time. The order id on its
own shows nothing. `checkoutSuccess.test.jsx` covers each case.

**Return 404, not 403.** A 403 says "this exists but is not yours", which turns
the endpoint into an oracle for testing whether an id is real. 404 says nothing.

`security.test.js` enumerates every API route with an `[id]` segment, and every
route that reads an id from the request body, outside the admin, auth, store,
checkout and webhook trees. Each must read the session, use `userId` in the
query, and never answer a per-record 403. Because `userId` always appears where
the session is read, the test strips those lines first and then requires
`userId` to still be present, and it checks each exported handler on its own.

##### 4. The admin area

`getAdminUser(headers)` in `src/lib/adminAuth.js` is the single gate. Admin
Server Actions reach it through `requireAdmin()`. Two mistakes it guards against:

- **Gating the API and forgetting the pages.** A page renders server-side with its
  data already in it, so an ungated admin page leaks as much as an ungated API.
- **Checking the session instead of the role.** On an admin route, signed-in-only
  means every account is an admin.

`security.test.js` asserts every route under `src/app/api/admin/` calls
`getAdminUser`, and every non-public action calls `getAdminUser`, `requireAdmin`
or `getSession`. `securitySurface.test.js` asserts every page under
`src/app/admin/` does the same. All three enumerate the filesystem, so a new
route, page or action is covered from the moment it exists.

**There is always an admin.** The last admin cannot be demoted or deleted from the
admin users page, and cannot delete their own account from `/account`: Better
Auth's delete hook refuses with `LAST_ADMIN`, reading the role from the database.
Both use `otherAdminCount` in `src/lib/admins.js`. `accountDeletion.test.js`
covers the hook.

##### 5 and 6. Privilege escalation

`role` is an additional field on the Better Auth user model. Without
`input: false`, the sign-up endpoint would accept `{"role":"ADMIN"}`:

```js
user: { additionalFields: {
  role: { type: 'string', defaultValue: ROLES.USER, input: false },
} }
```

Removing `input: false` produces no error and no warning, so `security.test.js`
reads `src/lib/auth.js` and asserts it literally, along with the `USER` default.

`getAdminUser` reads the role from the database, not the session token, so a
demoted admin loses access on their next request. The test that proves it:

```js
getSession.mockResolvedValue({ user: { id: 'u1', role: 'ADMIN' } }); // session says admin
findUnique.mockResolvedValue({ id: 'u1', role: 'USER' });            // database says user
expect(await getAdminUser(headers)).toBeNull();
```

##### 7 and 8. Rate limiting sign-in

**The attack is credential stuffing**: email and password pairs leaked from
another site, tried against this one. Volume is the whole attack, so making
volume expensive defeats it.

**Counters live in Postgres.** On serverless hosting each request can land on a
different instance, so a `Map` of counters is per instance and an attacker gets a
fresh allowance on every one. Better Auth's built-in limiter is enabled in
`src/lib/auth.js`, but it stores counts in memory by default. The limit that
holds across instances is `withAuthRateLimit` in `src/lib/authRateLimit.js`,
which wraps every POST to `/api/auth/*` and counts in the `RateLimit` table with
one atomic upsert:

```js
await prisma.rateLimit.upsert({
  where: { key },
  create: { key, count: 1, resetAt },
  update: { count: { increment: 1 } },   // atomic, not read-then-write
});
```

**Everything is limited by default, and exemptions are named.** Every auth path
pays `BASELINE_AUTH_LIMIT` (30 a minute per IP) unless a tighter rule in
`AUTH_LIMITS` matches, longest prefix winning. A new Better Auth endpoint arrives
protected.

**`/get-session` and `/sign-out` are exempt.** `/get-session` is not an abuse
surface: it presents the caller's own cookie and returns their own session. It
fires on every page load and accepts POST as well as GET, so limiting it would
sign out people who are browsing normally.

**Two keys, because they catch different attacks.** Per IP catches password
spraying: one common password against many accounts from one place. Per email
(`EMAIL_LIMIT`, 5 failures per 15 minutes) catches a targeted brute force: many
passwords against one account. Neither covers the other. Sign-in is loose per IP
(20 a minute), because a school or an office is one address, and the per-email
rule does the real work. The address is lower-cased before keying, so casing
cannot buy a fresh allowance.

**Fail open.** If the database is unreachable, the request is allowed. A
database blip must not become "nobody can sign in".

**Say nothing in the 429.** No attempts remaining, no hint about whether the
account exists, no hint about which rule applied.

`authRateLimit.test.js` asserts the exemptions, the default, both keys, the
atomic increment, fail-open, the lower-casing and the silent response.

##### 9 and 10. Webhooks

Webhook routes are unauthenticated by necessity, and they are the routes that
mark orders paid, shipped and refunded. A forged POST is a free order.

| Route | Sender proof |
| --- | --- |
| `api/checkout/stripe/webhook` | `stripe.webhooks.constructEvent(raw, signature, STRIPE_WEBHOOK_SECRET)` on the raw body |
| `api/checkout/paypal/webhook` | `verifyPaypalWebhook`, which verifies through PayPal's API against `PAYPAL_WEBHOOK_ID` |
| `api/checkout/printful/webhook` | A long random token in the URL (`PRINTFUL_WEBHOOK_TOKEN`), compared with `timingSafeEqual` |
| `api/webhooks/resend` | A shared secret header (`RESEND_WEBHOOK_SECRET`), compared in constant time |

**Fail closed when the secret is unset.** A missing environment variable must
not turn into "anyone can mark any order shipped".

**Compare secrets in constant time.** `===` returns as soon as two characters
differ, so response time leaks the secret one character at a time:

```js
if (got.length !== expected.length) return false;   // length is not the secret
return timingSafeEqual(Buffer.from(got), Buffer.from(expected));
```

**Replays are harmless, so failures are retried.** Confirming payment is a single
`updateMany` claimed only while `paidAt` is null, so only one delivery sends the
receipt. Sending to Printful is claimed the same way, on a `paid` order with no
`fulfilledAt` and no `printfulOrderId`, so a capture route and a webhook racing on
one order send it once, and a refunded order is never sent. Refunds are
deduplicated per refund reference. Because every step is safe to repeat, the
Stripe and PayPal webhooks answer 500 when their handler throws, and the provider
retries; a 200 there would leave a paid order `pending` for the abandoned-order
sweep. `orderFulfilment.test.js` covers the race, the refunded order and the sweep.

`securitySurface.test.js` asserts every webhook route contains a sender check,
that every `if (!secret)` guard returns a refusal rather than continuing, and
that the Printful route calls `timingSafeEqual(` and compares no secret with
`===`.

##### 11. Open redirect

A link to this site's login page carrying `?next=https://evil.example` would
let a phishing page borrow the site's credibility: the victim signs in on the
real domain and is then handed to the attacker.

Both sign-in pages pass `next` through `safeRedirectPath` in
`src/lib/safeRedirectPath.js`, which resolves it the way a browser would and keeps
it only when the origin is unchanged:

```js
const url = new URL(raw, RESOLVE_AGAINST_ORIGIN);
if (url.origin !== RESOLVE_AGAINST_ORIGIN) return fallback;
```

String checks are not enough. `//evil.example` is protocol-relative, and
`/\evil.example` or `/<tab>/evil.example` start with a single slash yet reach
another site, because browsers read a backslash as a slash and drop tabs and
newlines. `securitySurface.test.js` runs each of those through the helper and
asserts both pages use it.

##### 12. Secrets in the bundle

Anything named `NEXT_PUBLIC_*` is inlined into the JavaScript every visitor
downloads, at build time. `securitySurface.test.js` fails on any `NEXT_PUBLIC_`
name that looks like a credential (`SECRET`, `PRIVATE`, `PASSWORD`, `_TOKEN`,
`WEBHOOK`), and on any `'use client'` file that reads a non-public environment
variable.

##### 13. XSS

React escapes everything it renders, and the client never uses
`dangerouslySetInnerHTML`. The one place it writes script text is JSON-LD: the
breadcrumbs, the site nav, `HelmetItem` and `FAQSchema` write it as the text
child of `<script type="application/ld+json">`, always through `serializeJsonLd`
(`client/src/utils/seo/jsonLd.js`), which writes `<`, `>` and `&` as JSON
escapes. That matters here even though React escapes text:
`client/scripts/prerender.mjs` saves each public page with
`document.documentElement.outerHTML`, and a browser writes a script's text out
raw, so a `</script>` in a value would close the tag in the saved page. Today the
values come from the site's own data (routes, the country and month guides, the
FAQ), not from users. ESLint (`client/eslint.config.js`, `no-restricted-syntax`)
fails on a bare `JSON.stringify` in a script element or an `__html`, and
`client/tests/unit/utils/seo/jsonLd.test.js` covers the helper (28 November 2026).

The dangerous case is HTML whose content came from a user. If that is ever
needed, it goes through a maintained sanitiser, never a regex, and the CSP
(item 17) stops being an adequate backstop.

##### 14. Mass assignment

```js
await prisma.user.update({ where: { id }, data: { ...body } });  // never
```

Spreading input into a write lets a caller post `{"role":"ADMIN"}` or
`{"userId":"someone-else"}` and have the ORM persist it. Every write names the
fields it accepts. `securitySurface.test.js` fails on a route that spreads any
request-derived value into `data:`, including the inline
`data: { ...(await request.json()) }`. `security.test.js` fails on an action
that spreads its input into `data:`.

##### 15. Changing the id in a request

Over HTTPS nobody can read or alter a request in flight. The real attack needs no
interception: an ordinary signed-in user opens devtools, changes an id in their
*own* request, and sends it. The defence is a rule about trust, not transport:

> The session cookie is the only thing that says **who the caller is**.
> Every other id in the request says only **what they are asking for**.

A route may take a *record* id from the URL. It never takes a *user* id from the
URL, the query string or the body, and a write never takes the owner from the
payload. `security.test.js` fails on any Server Action that accepts a `userId`
argument, and the ownership checks in item 2 cover the routes.

##### 16. Locking somebody out through the limiter

Per-email limiting hands an attacker a way to keep a named person out of their
own account by failing sign-in for them. Two rules reduce that to a nuisance:

- **Count failures only.** The counter is checked before the handler runs and
  incremented only when the handler rejects, so a correct password never spends
  an attempt.
- **Clear on success.** A user who signs in starts clean.

`authRateLimit.test.js` asserts both.

##### 17. Response headers and the CSP

`next.config.mjs` sets six headers on every response: `X-Content-Type-Options`,
`X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`,
`Strict-Transport-Security` (production only, since on localhost it forces an
HTTPS upgrade) and `Content-Security-Policy`.

`script-src` carries `'unsafe-inline'`. The theme script in the root layout must
run before first paint, and Next's own hydration scripts change every build, so a
hash list cannot keep up. A per-request nonce would remove the need, but reading
a nonce opts every page into dynamic rendering, and this site's pages are
statically generated. What the policy still enforces:

- `object-src 'none'` blocks plugin and object embeds outright.
- `base-uri 'self'` stops an injected `<base>` rewriting every relative URL.
- `form-action 'self'` stops an injected form posting a password elsewhere.
- `frame-ancestors 'self'` stops clickjacking, and is stronger than
  `X-Frame-Options`.
- A named `script-src` still blocks `<script src="https://evil.example">`.

What it does not stop is an injected *inline* script, which holds only while
nothing renders user-supplied HTML (item 13). In development only,
`'unsafe-eval'` is added so React can rebuild server stack traces in the error
overlay; it is never written into the policy list itself.

`headersAndLimits.test.js` asserts each header, each directive above, that the
production header carries no `'unsafe-eval'` while the development one does, and
that `script-src` is never opened with `https:` or `*`.

A CSP that is too strict does not error on the server: it silently blocks a
script or stylesheet. After changing the policy, load the pages in a browser and
check the console for violations. A new third-party script, frame or API origin
is added to the matching directive.

##### 18. Rate limits that silently do nothing

An in-memory limiter on serverless hosting still returns `{ ok: true }` and still
passes its tests, while counting per instance. `src/lib/rateLimit.js` exports
both an in-memory `rateLimit` and the Postgres-backed `rateLimitShared`; only the
shared one is used by routes and actions.

Three ways a limiter goes missing, each with its own assertion:

- **The wrong implementation.** `headersAndLimits.test.js` fails on any route or
  action that calls the in-memory `rateLimit(`, and on any `rateLimitShared` call
  that is not awaited. An un-awaited call returns a Promise, `promise.ok` is
  `undefined`, and the check either refuses everybody or nobody.
- **No limiter at all.** `writeRouteLimits.test.js` requires every non-admin,
  non-webhook API route that writes to call a shared limiter or appear in its
  `EXEMPT` list with a written reason. Exemptions must name a route that exists
  and still needs one. `security.test.js` requires every public Server Action
  (the `PUBLIC` set) to call `rateLimitShared`, except `setShopCurrency`, which
  only writes a cookie on the caller's own browser.
- **A limiter hidden in a helper.** A helper in `src/lib` that meters on a
  route's behalf makes the route look correct. `writeRouteLimits.test.js` scans
  `src/lib` for the in-memory limiter, and requires any exported `*Limit*` helper
  that uses `rateLimitShared` to be async.

Limits are defined in `src/lib/constants/rateLimitConstants.js`.

##### 19. The framework under correct code

Every other item guards code written here. This one guards the far larger amount
of code that was not. Dependency risk is invisible: no test fails and no page
breaks when a pinned version acquires an advisory.

`dependencies.test.js` holds a version floor for `next` (16.3.8) and
`better-auth` (1.6.22), each with the advisory IDs it protects against in its
`why` string. It asserts three things, because each fails differently:

1. **The declared range is at or above the floor**, so a lockfile refresh cannot
   resolve to a vulnerable version.
2. **The installed version is too**, so a stale lockfile is caught.
3. **The range is caret or tilde, not exact**, so patch releases arrive.

`npm audit` is not run inside the unit suite: it needs the network, and its
answer changes without the repo changing. `npm run audit:prod`
(`npm audit --omit=dev --audit-level=high`) reports only what reaches
production; build and test tooling is excluded. `--omit=dev` still walks
devDependencies' transitive trees, so check what pulls a flagged package in
before treating it as live.

Two development-only entries stay in the full `npm audit`:

- `@tailwindcss/typography` pins a vulnerable `postcss-selector-parser` 6.x.
  `overrides` in `package.json` forces 7.1.6, which compiles `globals.css`
  byte for byte the same. Remove the override once the plugin ships its own fix.
- `braces` ≤3.0.3, reached through `eslint-config-next` → `fast-glob` →
  `micromatch`, has no fixed release. It only ever reads the project's own lint
  globs. npm's suggested fix, downgrading `eslint-config-next` to 14.x, is wrong.

##### 20. Unbounded free text

The rate limiter caps how often somebody can post, not how much. A `TEXT` or
`Json` column has no length of its own.

| Input | Ceiling |
| --- | --- |
| Contact form | Zod `.max()` on every field, `src/lib/actions/contact.js` |
| Profile name | `sanitizeText(..., { maxLength: 80 })`, `src/lib/actions/account.js` |
| Newsletter email | `sanitizeEmail`, 320 characters |
| Checkout address | None. `toPrintfulRecipient` in `src/lib/store/checkout.js` trims each field without bounding it, and the order stores the address as JSON |
| Blog posts | Written only by admins |

A new text input gets a ceiling in the same change. Truncating is preferable to
rejecting, so somebody who has typed something long does not lose it. The length
bound is the security control; stripping markup is a separate decision, and is
unnecessary where nothing renders the text as HTML.

##### 21. CSRF

Three layers, all on by default:

- **Better Auth session cookies are `SameSite=Lax`**, so a cross-site form post
  does not carry them.
- **Better Auth checks the Origin** of each request against `trustedOrigins`:
  `BETTER_AUTH_URL`, `NEXT_PUBLIC_SITE_URL` and `FRONTEND_ORIGIN`.
- **Next.js compares a Server Action's Origin header to its Host** and aborts the
  request when they differ.

Two one-line changes would switch this off: `sameSite: 'none'` in the Better
Auth cookie options, or a wildcard in `trustedOrigins`. `src/lib/auth.js` sets
neither.

##### 22. Executable uploads

Uploads go to S3-compatible storage through presigned URLs minted by admin-only
actions. `src/services/s3/mediaService.js` validates every upload's key prefix
and content type against `MEDIA_CONFIG`. An SVG is an XML document that can carry
`<script>`, so the image list is raster only (PNG, JPEG, WebP, GIF), and no list
accepts HTML, XML or a script type. `uploadTypes.test.js` asserts all three.

---

#### Not covered

- **New advisories.** Item 19 holds floors against known advisories. Only a
  scheduled `npm run audit:prod` finds the ones published later.
- **Denial of service.** Rate limiting slows credential stuffing; it is not DDoS
  protection. That belongs at the CDN.
- **The host**: TLS termination, WAF, DDoS. These are the platform's defaults.
- **Penetration testing.** The tests prove a pattern is present in the source,
  not that a running system resists a determined attacker.
- **Two-factor authentication.** Not offered.
- **Email enumeration on sign-up.** With `requireEmailVerification` off, Better
  Auth answers a duplicate registration with "user already exists", which
  confirms the address has an account. Forgotten-password does not leak this:
  Better Auth answers success for an unknown address, and
  `ForgotPasswordClient.jsx` shows the same confirmation whatever the outcome. To
  check the sign-up surface, register an address, try it again, and try one never
  used; compare status code, body and response time.
- **Secrets in logs.** Error paths are reviewed by hand for tokens, sessions and
  passwords.

---

#### How the tests work

**Comments are stripped first**, so a comment naming a banned pattern cannot
fail a test, and a comment mentioning a required one cannot pass it.

**Checks run per handler where it matters.** A route file can export several
handlers. A file-level check lets one handler's correct code satisfy the
assertion for another handler that lacks it, so the ownership checks split the
file on its exported handlers and test each one.

**A detector that finds nothing is tested against fixed samples.** A regex that
silently matches nothing looks identical to one that finds nothing wrong. Where a
site can legitimately have zero matches, as with body-supplied ids, the test
asserts the detector recognises known samples instead of asserting matches
exist. Where the site does have matches, the test asserts the list is not empty
before checking it.

**Every assertion must be able to fail.** When adding or changing one, break the
code it guards on purpose, confirm the test goes red, and put the code back. A
security test that cannot fail reads like a guarantee and provides none.
