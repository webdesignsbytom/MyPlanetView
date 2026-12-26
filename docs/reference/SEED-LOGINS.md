# My Planet View test logins

17 Nov 2026

## Database seed logins

Every seeded account's password is `12345678`. The same five accounts exist on the local and the live database after `npx prisma db seed` (`server/prisma/seed/users.js`).

| Email | Password | Name | Role | Plan |
| --- | --- | --- | --- | --- |
| `user@gmail.com` | `12345678` | Sam Carter | User (owns the demo couple's map) | Economy |
| `tom@gmail.com` | `12345678` | Alex Byrne | Admin (Sam's partner, editor on that map) | Economy |
| `dev@gmail.com` | `12345678` | Priya Nair | Developer | Economy |
| `business@gmail.com` | `12345678` | Bea Hughes | User | Business, monthly |
| `firstclass@gmail.com` | `12345678` | Fran Okafor | User | First Class, yearly |

The admin pages are at `/admin`; the developer account also sees `/admin/events`.

## The showcase account and the demo map

`npm run seed:showcase` adds Hannah Taylor, the made-up traveller used for the pictures of every page and for the demo map (`server/prisma/seed/data/showcase.js`). She's on the local database only: the script refuses the live one, and a check on 26 Dec 2026 found no account for her there.

| Email | Password | Name | Plan |
| --- | --- | --- | --- |
| `hannah@myplanetview.me` (`hannahtaylor@gmail.com` until 26 Dec 2026) | `12345678` locally; change it on the live site | Hannah Taylor | First Class, yearly |

**The demo map** is her main map, "Hannah’s world", with link sharing on. It's the link to give anyone who wants to look round the site without signing up (Hacker News, the press, creators, bios):

- Local (26 Dec 2026): code `PZ5X-2VJZ-F2Q4`, so `http://localhost:5173/shared/PZ5X-2VJZ-F2Q4`, and her passport at `…/passport`. A fresh `seed:showcase -- --again` makes a new code.
- Live: **not there yet.** Once she's on the live database, her link will be `https://myplanetview.me/shared/<her live code>`, a different code from the local one (each is made at random): write it here.
- Making a new code in her map's settings ends the old link: write the new one here.

## Mock mode login

When the site runs without a server (`npm run dev:mock`, or `npm run dev` with `?api=mock`), only this account signs in (`client/src/dev/mock/seed.js`):

| Email | Password | Name |
| --- | --- | --- |
| `test@myplanetview.local` | `12345678` | Charlie Reid |

Add `?mockRole=ADMIN` to the address to be signed in as an admin.

## Before launch

The live database now holds these five accounts with the password in this repo, including an admin. Delete them, or change their passwords, before real people sign up.
