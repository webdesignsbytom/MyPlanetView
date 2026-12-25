# Site info

My Planet View

## The site

|           | My Planet View                                                                                                                                                                   |
| --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Subject   | A private travel map of the world: countries visited, trip photos matched to landmarks, trip planning, Google Docs-style sharing. For a solo traveller, a couple or a family     |
| Live at   | Not yet. The chosen domain `myplanetview.me` (19 Dec 2026; not registered yet) is in `client/src/utils/constants/constants.js` and `server/src/utils/constants/siteConstants.js` |
| Operator  | Byte Toast Studio (`OperatorName` in `constants.js`)                                                                                                                             |
| Dev ports | Client 5173 (`npm run dev`), 4173 for a test build (`npm run preview`, e2e), 4174 Lighthouse, 4175 pre-render. Server 4000                                                       |
| Hosts     | Client on InMotion (cPanel) through `.htaccess`. API on Vercel. Files on Cloudflare R2 (a public and a private bucket)                                                           |
| Stack     | Vite 7 + React 19, pre-rendered at build, React Router 7, Tailwind 4. Express 5 API, Prisma 7 + Postgres, better-auth 1.7.20                                                     |
| Decisions | `docs/SITE-DESIGN.md` and `docs/API.md` at the repository root                                                                                                                   |

**Two halves.** `client/` is the site visitors see. `server/` is the API it calls over HTTP (`VITE_API_URL`). They deploy separately, to different hosts.

**Four zones**, each with its own guard:

| Zone        | Pages                                                                           | Guard                                                           |
| ----------- | ------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| Public      | Home, about, FAQ, contact, legal                                                | None. Indexed and pre-rendered                                  |
| Share links | `/shared/:code`, `/invite/:token`                                               | None. A secret code in the address; never indexed, no analytics |
| The app     | `/map`, `/maps/:mapId`, `/trips/:tripId`, `/welcome`, `/account`                | `AuthenticateUser`                                              |
| Admin       | `/admin`, `/admin/contact-forms`, `/admin/users`; the audit log `/admin/events` | `AuthenticateAdmin`; the audit log `AuthenticateDeveloper`      |

**Site roles** are `USER` (anybody who signs up), `ADMIN` and `DEVELOPER`. Sign-up only makes a `USER`; the seed or a database edit makes the others.

**Map roles** are separate: `OWNER`, `EDITOR` and `VIEWER` on a map or a trip. See `docs/API.md`, "Access".

## Statuses

| What                            | Column                                     | Values                                        | What moves it on                                                                                 |
| ------------------------------- | ------------------------------------------ | --------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| A country on a map              | `CountryVisit.status`                      | `VISITED`, `LIVED`, `WANT_TO_GO`              | The country list or panel; a photo with GPS (`source: PHOTO`); a completed trip (`source: TRIP`) |
| A trip                          | `Trip.status`                              | `PLANNED`, `ACTIVE`, `COMPLETED`              | The trip page. Completing it marks its stops' countries visited                                  |
| General access to a map or trip | `linkAccess`                               | `RESTRICTED`, `ANYONE_WITH_LINK`              | The share dialog (owner only). "Reset link" replaces `shareCode`                                 |
| A landmark on a photo           | `PhotoLandmark.confirmed`                  | `false` (a GPS suggestion), `true`            | The photo viewer: confirm, add or remove                                                         |
| A photo                         | `Photo.hidden`                             | `false`, `true`                               | The photo viewer. Hidden photos are never sent to viewers                                        |
| An invite                       | `ShareInvite.acceptedAt`, `.expiresAt`     | Pending, accepted or expired (14 days)        | Signing up and verifying the invited address, or the invite link                                 |
| An account                      | `User.role`, `.isActive`, `.emailVerified` |                                               | Admin users page; email verification                                                             |
| An upload                       | `MediaItem.bytes`                          | Null until the file's real size is confirmed  | Confirm-upload; unconfirmed uploads are cleaned up after 24 h                                    |
| An audit log entry              | `AppEvent.status`                          | `OPEN`, `ACKNOWLEDGED`, `RESOLVED`, `IGNORED` | The audit log page                                                                               |

## Email

Mail a person reads is in real inboxes on InMotion; mail the site sends goes out through Resend. Every address is on `myplanetview.me`, written in the code, never a setting.

### Resend, which sends the email

One account per project, as with Memento: a Resend webhook listens to the whole account, so two projects sharing one hear each other's bounces.

| Project        | Resend account                                        | Domain verified there |
| -------------- | ----------------------------------------------------- | --------------------- |
| My Planet View | Not made yet: sign up with `accounts@myplanetview.me` | myplanetview.me       |

**One `EMAIL_FROM` switches it on: `support@myplanetview.me`.** `server/src/utils/emailAddresses.js` then sends each email from the mailbox for its template (below), so there is no setting per address. Contact-form notifications go to `support@` unless `CONTACT_ADMIN_RECIEVER_EMAIL` names another inbox. The public address on the client is `CompanyEmailAddress` (`client/src/utils/constants/constants.js`); a server test checks it is `hello@`.

### What each address handles

| Address     | Direction     | What it handles                                                                                                                   |
| ----------- | ------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| `account@`  | sends         | Verify your email, password reset, change of address, a map gone to the bin                                                       |
| `sharing@`  | sends         | Share invites, a trip sent to someone who was on it, travel copies                                                                |
| `memories@` | sends         | "On this day" and "Welcome home"                                                                                                  |
| `billing@`  | sends         | A free trial ending, a gift's code, special offers. Also the support address in Stripe (its receipts and renewal reminders)       |
| `orders@`   | sends         | Print shop: order placed, on its way, refunded. Also the customer service address in Printful                                     |
| `support@`  | both          | Contact-form notifications to you (Reply goes to the person who wrote), and the fallback for a template not on the list           |
| `admin@`    | both          | The admins' alerts leave from it (a daily job's problem, a shop problem, the yearly reminders), sent to every admin's login       |
| `hello@`    | receives only | The public address: contact page, footer, terms, privacy policy, structured data. Nothing is sent from it, and a test enforces it |
| `accounts@` | receives only | Signing up to outside services (Resend, Stripe, Printful, Mux, Cloudflare, Vercel, Google), so their emails land in one inbox     |
| `dmarc@`    | receives only | DMARC reports, from the domain's `_dmarc` record: `v=DMARC1; p=none; rua=mailto:dmarc@myplanetview.me`                            |

### The 10 mailboxes

```
account@myplanetview.me
accounts@myplanetview.me
admin@myplanetview.me
billing@myplanetview.me
dmarc@myplanetview.me
hello@myplanetview.me
memories@myplanetview.me
orders@myplanetview.me
sharing@myplanetview.me
support@myplanetview.me
```

### Every message, and where it leaves from

From `TEMPLATE_MAILBOX` in `server/src/utils/emailAddresses.js`. A test fails if a template in `server/src/services/email/` has no line there.

| Template                      | What it is                                          | From        |
| ----------------------------- | --------------------------------------------------- | ----------- |
| `userVerificationEmail`       | Verify your email address                           | `account@`  |
| `userPasswordResetEmail`      | Reset your password                                 | `account@`  |
| `userChangeEmailConfirmation` | Confirm a change of address (to the current one)    | `account@`  |
| `mapBinnedEmail`              | A map went to the bin                               | `account@`  |
| `shareEmail`                  | Someone shared a map or a trip with you             | `sharing@`  |
| `tripOfferEmail`              | A trip sent to someone who was on it                | `sharing@`  |
| `travelCopyEmail`             | A travel copy                                       | `sharing@`  |
| `onThisDayEmail`              | "On this day"                                       | `memories@` |
| `tripShareEmail`              | "Welcome home"                                      | `memories@` |
| `trialEndingEmail`            | Your free trial is ending                           | `billing@`  |
| `trialRefusedEmail`           | Your free trial wasn’t started (card had one)       | `billing@`  |
| `giftEmail`                   | Your gift is ready (its code)                       | `billing@`  |
| `dealEmail`                   | A special offer                                     | `billing@`  |
| `shopOrderEmail`              | Print shop order placed, on its way, refunded       | `orders@`   |
| `contactFormNotification`     | A new contact form, to `support@`                   | `support@`  |
| `cronAlertEmail`              | A daily job had a problem, to the admins            | `admin@`    |
| `shopAlertEmail`              | A shop order needs a look, to the admins            | `admin@`    |
| `reminderEmail`               | A yearly reminder, to the admins                    | `admin@`    |

While the domain isn't verified in Resend, `EMAIL_FROM` can be any other address (Resend's test sender delivers only to the Resend account's own address): every email then leaves from it unchanged.

### Logins on the domain

The 19 special accounts in `server/prisma/seed/data/specialAccounts.js` log in with `@myplanetview.me` addresses. Each needs a mailbox or a forwarder to the person's own inbox, or their password resets and share invites go nowhere.
