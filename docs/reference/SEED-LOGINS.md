# My Planet View test logins

17 Nov 2026

## Database seed logins

Every seeded account's password is `12345678`. Local database only (`server/prisma/seed/users.js`): a check on 26 Dec 2026 found none of them on the live site.

| Email | Password | Name | Role | Plan |
| --- | --- | --- | --- | --- |
| `user@gmail.com` | `12345678` | Sam Carter | User (owns the demo couple's map) | Economy |
| `tom@gmail.com` | `12345678` | Alex Byrne | Admin (Sam's partner, editor on that map) | Economy |
| `dev@gmail.com` | `12345678` | Priya Nair | Developer | Economy |
| `business@gmail.com` | `12345678` | Bea Hughes | User | Business, monthly |
| `firstclass@gmail.com` | `12345678` | Fran Okafor | User | First Class, yearly |
| `economy@gmail.com` | `12345678` | Ella Brooks | User (a full Economy map: 15 countries of 30 photos each, trips, One Shots, bucket list, challenges) | Economy |

The admin pages are at `/admin`; the developer account also sees `/admin/events`.

## The showcase account and the demo map

`npm run seed:showcase` adds Hannah Taylor, the made-up traveller used for the pictures of every page and for the demo map (`server/prisma/seed/data/showcase.js`). Locally: `npm run seed:showcase` (`-- --again` makes her afresh). On the live site she's made with `-- --live` (with the tunnel to the live database open: the seed scripts use its direct address, `127.0.0.1:5435`), from `server/`:

```bash
DOTENV_CONFIG_PATH=.env.production npm run seed:showcase -- --live
```

Like the live site's other accounts, she gets a new random password, printed once at the end (her friends get the same one): keep it in your password manager, never in the repo (it's public). On the live site she and her friends get their plans as grants for life, with no made-up payments, gifts, shop orders or referral credits (the admin's numbers would count them), and her invite code and the challenges' join codes are random. The script prints the demo map's link at the end too.

| Email | Password | Name | Plan |
| --- | --- | --- | --- |
| `hannah@myplanetview.me` (`hannahtaylor@gmail.com` until 26 Dec 2026) | `12345678` locally; on the live site the one printed when she was made | Hannah Taylor | First Class (yearly locally, for life on the live site) |

**The demo map** is her main map, "Hannah’s world", with link sharing on. It's the link to give anyone who wants to look round the site without signing up (Hacker News, the press, creators, bios):

- Local (26 Dec 2026): code `PZ5X-2VJZ-F2Q4`, so `http://localhost:5173/shared/PZ5X-2VJZ-F2Q4`, and her passport at `…/passport`. A fresh `seed:showcase -- --again` keeps the code.
- **Live (made 26 Dec 2026): `https://myplanetview.me/shared/78PQ-MZVG-E9EN`**, the one to give out. Made with 1 of the 32 place pictures (Santorini's): 174 photos on the demo map. Making her afresh with `-- --live --again` (once more place pictures are in) keeps this link.
- Making a new code in her map's settings ends the old link: write the new one here.

## Mock mode login

When the site runs without a server (`npm run dev:mock`, or `npm run dev` with `?api=mock`), only this account signs in (`client/src/dev/mock/seed.js`):

| Email | Password | Name |
| --- | --- | --- |
| `test@myplanetview.local` | `12345678` | Charlie Reid |

Add `?mockRole=ADMIN` to the address to be signed in as an admin.