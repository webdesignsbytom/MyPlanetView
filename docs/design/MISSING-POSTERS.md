# Countries with no poster

The site's country posters come only from the adventure posters, in
`C:\Users\User\Documents\WorkTop\Design Files\MyPlanetView\posters\adventure-posters` (the user's
rule, 29 Dec 2026). These 15 places have none there. Until they do, they show the placeholder
card wherever a poster would go, and their guides share the site's default picture.

| Place | File name to start with | Continent |
| --- | --- | --- |
| American Samoa | `american-samoa-` | Oceania |
| Anguilla | `anguilla-` | North America |
| Aruba | `aruba-` | North America |
| Bermuda | `bermuda-` | North America |
| British Virgin Islands | `british-virgin-islands-` | North America |
| Canary Islands | `canary-islands-` | Africa |
| Caribbean Netherlands (Bonaire, Saba, St Eustatius) | `caribbean-netherlands-` | North America |
| Curaçao | `curacao-` | North America |
| Faroe Islands | `faroe-islands-` | Europe |
| Guadeloupe | `guadeloupe-` | North America |
| Guam | `guam-` | Oceania |
| Kosovo | `kosovo-` | Europe |
| Martinique | `martinique-` | North America |
| Mayotte | `mayotte-` | Africa |
| Montserrat | `montserrat-` | North America |

## Adding a poster

1. Save it in the adventure-posters folder as `<file name><title>.png`, for example
   `aruba-palm-beach-sunset.png`: portrait, like the others (most are 1024 × 1536).
2. From the repo root, run
   `node images/src/tools/country-posters.mjs "C:/Users/User/Documents/WorkTop/Design Files/MyPlanetView/posters/adventure-posters"`.
   It makes the site's copies, adds the poster to `client/src/utils/map/posterData.js`, and
   gives any place the folder has no poster for the placeholder, never an old poster.
3. Run `node images/src/tools/guide-share-pictures.mjs` from the repo root, so the guide gets
   its own share picture.
4. Upload the new files: `npm run media:upload` in `server/`.

Take a place off this list once its poster is in.
