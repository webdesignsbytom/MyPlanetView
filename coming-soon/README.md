# The coming-soon page

What `myplanetview.me` shows until the site launches (20 December 2026). It's one plain HTML page, with no build step, no scripts and no server code. It's drawn in the site's own look (the travel collage from the home page, Gelasio, the gold swash, the postmarks and the deckle-edged prints) and follows the device's light or dark setting.

## Putting it live (InMotion, cPanel)

1. In cPanel's File Manager, open the domain's folder (`public_html` for the main domain), and turn on "Show Hidden Files" in its settings so `.htaccess` shows.
2. Upload everything in this folder **except this README**: `index.html`, `404.html`, `.htaccess`, `robots.txt`, `sitemap.xml`, the four favicon files and the `assets/` folder.
3. Make sure the domain has its free SSL certificate (cPanel, "SSL/TLS Status", Run AutoSSL), then open `https://myplanetview.me`. `http://` and `www.` should both go there.
4. Verify the domain in Google Search Console (a domain property) and Bing Webmaster Tools, and submit `https://myplanetview.me/sitemap.xml` in each.

## At launch

Delete everything this folder put in `public_html` and upload the site's `client/dist/` in its place. Its own `.htaccess` and `robots.txt` replace these ones.

## What's in it

| File | What it is |
| --- | --- |
| `index.html` | The page, with its styles inside it |
| `404.html` | "Wrong gate", for any address that isn't here (not indexed) |
| `.htaccess` | `www.` to the bare domain, `http://` to `https://`, `/index.html` to `/`, the 404, security headers, compression and caching |
| `robots.txt`, `sitemap.xml` | Search engines may read the page; the sitemap lists it |
| `favicon.*`, `apple-touch-icon.png` | The site's own icons |
| `assets/` | Gelasio (`gelasio-OFL.txt` is its licence), the collage, the crest, two photos, the dark leather and the link-preview picture, all copied from `client/` |

No email address is on the page: `hello@myplanetview.me` only works once email is set up for the domain.

## Changing it

Edit `index.html` by hand. Its colours are the site's atlas colours (`client/src/styles/index.css`), named at the top of its styles. The title must stay within 60 characters and the description between 120 and 156.

## Credits

- The travel collage is the user's own artwork (the home page's hero).
- The two prints, Neuschwanstein Castle by Wilfredor and Humayun's Tomb by Anshrastogi1, are CC0 from Wikimedia Commons, as on the About page (`client/src/assets/about/CREDITS.txt`), so they need no credit line.
- Gelasio is under the SIL Open Font License (`assets/gelasio-OFL.txt`).
- The icons are Font Awesome Free's, as on the site.
