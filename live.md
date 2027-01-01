# Going live

## 1. Before the build

1. **Stripe live account**
   - Set up the products and prices.
   - Run `stripe:currencies -- --create --check`, then `--create`. Put the `STRIPE_PRICE_*` ids it prints in Vercel and in the live env file.
   - Customer portal: cancelling on, pausing off. Also turn on renewal reminders and "failed payments end in a cancel".
   - Branding: the logo icon, navy `#04295b`, burgundy `#742015`.
   - Customer emails: turn on "Refunds".
2. **Mux:** put the production access token and signing key in Vercel and the live env file, and add a card to the account.
3. **Printful:** put `PRINTFUL_API_KEY`, `PRINTFUL_STORE_ID` and `PRINTFUL_WEBHOOK_TOKEN` in Vercel and the live env file.
4. **Addresses for the build**
   - Client env: `VITE_API_URL=https://api.myplanetview.me` and `VITE_MEDIA_CDN=https://media.myplanetview.me`.
   - Vercel: `BETTER_AUTH_URL`, `STORAGE_PUBLIC_HOST`, and `FRONTEND_ORIGIN` including `https://myplanetview.me`.
5. **Map colours:** switch back to the classic colours, unless you want to take the promo photos first.
6. **Home page:** the build takes whatever is in the folder, including the new audience section (`HomeAudience.jsx`). Make sure that's the version you want live.
7. **The API:** merge `dev` into `master`, with full local unit and e2e runs first, so Vercel deploys the latest server code.

## 2. Filling production

8. Run `prisma migrate deploy`, load the countries and landmarks, then add your account and the special accounts (`seed:live`).
9. Upload the posters and photos to the public bucket (`media:upload`).
10. Check your admin account is verified and active. Turn on two-step sign-in and keep the backup codes off your phone.

## 3. Build and host

11. Build and upload all of `client/dist/`, `.htaccess` included.
12. Check every subdomain opens over https.
13. Run `npm run check:seo -- --live https://myplanetview.me` until it passes.
14. Turn off the public bucket's `r2.dev` address.
15. Set up uptime monitors on the site and on `api.myplanetview.me/health`.
16. Set billing alerts on Vercel, Cloudflare (R2), Mux and Resend.

## 4. Webhooks, once the API is live

17. **Stripe:** webhook to `/api/billing/webhook`, with `STRIPE_WEBHOOK_SECRET` in Vercel, then redeploy.
18. **Resend:** webhook to `/api/emails/resend-webhook` with the bounced and complained events, and `RESEND_WEBHOOK_SECRET`.
19. **Mux:** webhook to `/api/videos/stream-webhook`, and `MUX_WEBHOOK_SECRET`.
20. **Printful:** run `shop:webhook -- https://api.myplanetview.me`, then `shop:webhook -- --status`.

## 5. Final checks on the live site

21. Test on real phones and computers: signed out, as a new account, and in portrait.
22. Check one of each email arrives: verification, password reset, share invite and contact form.
23. Upload a video by hand and tell Claude which upload address it used. Then upload one from an iPhone and one from an Android phone.
24. Import a real Polarsteps download on `/import`.
25. **R2 checks:** a wrong-size upload is refused, deleting many files at once works, and copying travels to another map works.
26. Run Lighthouse on mobile for each public page.
27. **Payments, live:** pay, add an extra map, switch to yearly, cancel, and "Cancel and refund".

## 6. Once it's up

28. **GA4:** do the Realtime check, then set Internal Traffic to Active. Link Search Console.
29. Submit the sitemap to Google Search Console and Bing.
30. Run `npm run indexnow -- --all`.
31. Record a baseline: indexed pages, Lighthouse scores and brand searches.

## 7. Tomorrow

32. Add the uptime monitor on `/health/daily-jobs`.
33. In GA4, mark `sign_up`, `start_trial` and `purchase` as key events once each has happened.
