# Local browser test run

1 Jan 2027. Claude uses the local site in Chrome (Claude in Chrome) as a new, already verified account, tries every feature, and writes down every problem it finds. This is the list of jobs. None has been run yet.

This is separate from `LAUNCH-CHECKLIST.md` section 5, which the user runs on the live site on real phones. This run is local, on a computer, and goes into much more detail.

## Before the run (the user)

- Start the client (`npm run dev`, localhost:5173), the server (`npm run dev`, localhost:4000) and the local S3 (`start-s3.ps1`).
- Once job 1 is in, reseed from `server/`: `npx prisma db seed`, then `npm run seed:showcase` for the demo map. The seed wipes every table, so only do it when no other session is using the local database.
- Emails aren't sent locally. The server prints them in its terminal. Jobs marked **(email link)** need you to paste the link from there.
- Stripe (test mode) and Mux are set up locally (the user, 1 Jan 2027). Jobs marked **(Stripe)** need Stripe's webhook listener running too. If a payment or a video fails because a key is missing, I stop that job and tell you which variable to set.

## How each job is run

- **On every page:** read the console and the network requests. Any of these counts as a finding: an error, a failed request (other than the refusals a job expects), a hydration warning, or a request that carries an id, email or share code to analytics.
- **Two screen sizes:** a computer (1440 wide) and a phone (390 wide). For text that runs over the edge, also check 320 wide.
- **Light and dark:** the site follows the device's setting only. For the dark pass you switch Windows to dark mode. The map page is left out, as it has no dark mode.
- **The house rules, by eye:** no red or burgundy lines; photo frames white or none; buttons in a row all one size; a spinner only inside a button, the stamp loader everywhere else; every arrow is the plane; dropdowns are the navy select; no loading page between pages (the last page stays up until the next is ready).
- **Findings** go under "Findings" at the end of this file. Each one gives the page, the steps, what should have happened, what did happen, and a screenshot path when it's about the look. Nothing gets fixed during the run: you pick what gets fixed.
- **Other rules:**
  - I warn you before clicking anything that opens a browser pop-up, because it stops the browser tool.
  - The `/dev` labs are left out.
  - The seeded accounts are only used as the other side of a test, never changed beyond that.

## The jobs

### A. The test account

1. **Add the test account to the local seed.** Done 1 Jan 2027, waiting for your reseed.
   - `tester@gmail.com`, password `12345678`, "Riley Morgan", role USER, on Economy, verified like the others.
   - It's last in `seedAccounts` (`server/prisma/seed/users.js`), so the lookups by role and plan still find Sam, Alex and the others.
   - No other seed file names it, so all it has is the empty solo "My map" every new account gets. Signing in opens that map with the tips. `server/tests/seedTester.test.js` checks all this.
   - It's in `docs/reference/seed-logins.md`.
2. **Dropped** (the user, 1 Jan 2027): no sign-ups through the form. The run uses the seeded, verified tester only.
3. **Sign-in and passwords (email link).**
   - A wrong password and an unknown email: the messages are clear and give nothing away.
   - "Forgot password": the email link resets it, and the old password stops working. The new password goes in "The run so far" (the rules don't allow `12345678` back), until the next reseed.
   - Signing out and back in.
   - Several wrong tries: the rate-limit message reads well.
4. **Welcome steps as the tester.** The welcome steps only follow the sign-up form, so open `/welcome/plan` and `/welcome` by their addresses.
   - On `/welcome/plan`, choose Economy.
   - On `/welcome`, try solo, couple and family, and the travellers. Set it up as a couple, so job 18 has two travellers.
   - Arrive at the map.
   - Reload halfway through: it picks up where it was.

### B. The map

5. **Moving round the map.**
   - Drag, the mouse wheel, the zoom buttons and the keyboard.
   - The shortcuts dialog and the "go to country" dialog.
   - Hover previews.
   - All four map styles.
   - The settings are saved and come back after signing out and in.
6. **Marking countries.**
   - Mark visited, lived and want to go, both from the map and from the country list.
   - Quick fill, and undoing it.
   - The stats panel adds up after each change.
   - The awkward places: the UK's four nations on a split map, Antarctica and the poles, regions, Kosovo and the Canary Islands.
   - The celebration dialog on a milestone.
7. **The country panel.** Everything in it for a visited country, an unvisited one and a lived one: photos, moments, landmarks, the capital, bucket-list items and the links out.
8. **Photo uploads.** (The test photos come from `assets/seed-photos/`, plus files made in the scratch folder.)
   - A JPEG with GPS lands in the right country with landmark suggestions.
   - A photo with no GPS asks for a country.
   - PNG and WebP upload.
   - HEIC and SVG are refused with the "save it as a JPEG" message.
   - Several photos at once.
   - A bigger file than allowed.
9. **Looking after photos.**
   - The unplaced photos panel: place a photo.
   - The map photos panel and the photo folders.
   - The photo viewer: next and previous with the arrow keys, the caption, hiding a photo, setting the cover, deleting a photo, downloading the original.
10. **Landmarks and the passport.**
    - Confirm a photo's landmark: its stamp appears in the passport.
    - Turn the passport's pages with the mouse and the arrow keys.
    - The capitals panel.
    - The landmark pins stay round.
11. **Trips.**
    - Plan a trip, then add, reorder and remove its stops.
    - The travellers.
    - Mark it completed: its countries become visited.
    - Put photos into it.
    - The trip page (`/trips/<id>`) and its moments.
    - The timeline panel.
12. **The other map panels:** pins, strings, the flight log, One Shots, moments, where next, badges and goals (a new badge's note shows once), and the feedback panel (the admin sees the feedback in job 37).
13. **The bucket list,** in the panel and on `/bucket-list`: add an item, tick it off (the done dialog), edit it, delete it.
14. **Challenges and Travel Showdown.**
    - `/challenges`: make a challenge, and join one with its code.
    - `/vs` (and `/travel-showdown`): make a group and join it with its code.
15. **Things to make and share:**
    - the share card
    - the award share
    - the map poster
    - the year recap
    - the slideshow (full screen, the keys, closing it)
    - the guess game (`/guess/<code>`)
    - postcards (`/postcard/<code>`)
    - the scrapbook
    - the video maker (Mux)
16. **The other pages made from a map:** `/compare`, `/show/<code>` (make photo shows until Economy's limit of 2 refuses a third, naming its limit), `/embed/<code>`, `/sent-trip/<key>`, `/import` and `/scan`.
17. **Several maps.**
    - The map switcher.
    - The extra map dialog: Economy is refused, and the refusal names its limit.
    - The main map.
    - Deleting a map: it sits in the bin, can be brought back, and can be deleted for good.

### C. Sharing (the tester's map; Sam `user@gmail.com` and Ella `economy@gmail.com`, both on Economy, are the other side)

18. **The share dialog.**
    - Add Ella as a viewer and Sam as an editor. See what each one sees after signing in.
    - Economy's cap on editors: the refusal names its limit.
    - Change a role, and remove someone.
19. **What a viewer sees:** no hidden photos, no GPS, no originals, and no buttons that change anything. Also a viewer typing an editor's address into the URL.
20. **What an editor can do:** add photos, countries and trips, but not delete the map or change who it's shared with.
21. **"Anyone with the link".**
    - Turn it on, then open `/shared/<code>` and its passport signed out.
    - Turn it off: the link gives "not found".
    - Make a new code: the old link stops working.
22. **Sharing a trip on its own.** Its link shows the trip only, with no way onto the map.
23. **Inviting an address with no account (email link):** sign up from the invite's link, and the access is there.
24. **Handing a map over:** transfer it to a co-owner and back.
25. **No way in:** as Sam, open the tester's map, trip and photo by their ids in the URL. Each gives "not found", never "not allowed".

### D. The account page

26. **Profile:** the name (very long, and with emoji) and the travellers.
27. **Changing the email (email link):** the new address needs verifying, and the old one no longer signs in.
28. **Emails:** the settings, and `/unsubscribe` from an email's link.
29. **Two-step sign-in:**
    - The QR code shows.
    - Setting it up needs a code from a phone, so the rest is yours or is skipped.
30. **Sessions:** sign out the other sessions, and that tab is signed out.
31. **Invite a friend:** the invite code and its link. The link opens sign-up with the code filled in (not submitted).
32. **The rest of the page:**
    - the gifts, postcards and import sections
    - "Download my data": the file holds the maps and photo links
    - the plan section shows Economy with the upgrade choices

### E. Plans and payments (Stripe)

33. **Paying.**
    - The pricing page, including the currency choice.
    - "Try First Class": Checkout with the card `4242 4242 4242 4242`. The account page then shows the days left. Cancel the trial in "Manage billing".
    - An extra map.
    - The features locked on Economy show the upgrade prompt first, then unlock.
34. **Gifts and the shop.**
    - Buy a gift on `/gifts`, and check that `/gift/<code>` shows it. It's redeemed in job 45, on the tester once it's on First Class.
    - `/shop`, a product page, and `/shop/orders`.
    - The order itself only if you say so, because it reaches Printful as a draft.

### F. Signed out, the public pages

35. **Every public page:**
    - home, about, FAQ, pricing, contact (send the form: the admin sees it in job 37)
    - the daily landmark game
    - the user agreements and the credits
    - `/travel`, its continents' pages and a country guide
    - a month page
    - the "page not found" page
    - Check each page's title, one heading, no console errors, and no analytics before the cookie choice.
36. **The demo map:** Hannah's shared map (`/shared/PZ5X-2VJZ-F2Q4`) and her passport, signed out. Its invite banner opens sign-up with her code filled in (not submitted).

### G. Admin

37. **As Alex (`tom@gmail.com`):**
    - every `/admin` page: users, contact forms, feedback, gifts, offers, offer results, promo codes, creators and shop
    - as Priya (`dev@gmail.com`): `/admin/events`
    - as the tester: `/admin` is refused

### H. Last checks

38. **Deleting an account:** done last of all, after job 45, on the tester from the account page.
    - The running First Class subscription is cancelled in Stripe.
    - Its maps and photos are gone, and it can no longer sign in.
    - A reseed brings the tester back.
39. **Trying to break things:**
    - Double-click the save buttons: nothing is saved twice.
    - Long text and emoji in every box.
    - Back and forward in the browser.
    - Reloading a deep link (`/maps/<id>/trips`).
    - Two tabs, signing out in one and then acting in the other: a clear "signed out" message.
40. **Keyboard only:**
    - the skip link to the main content
    - Tab through every dialog: the focus stays in it and Escape closes it
    - no focus ring after a click
41. **The phone pass:** jobs 4 to 17 again at 390 wide, quickly, looking only for the layout.
42. **The dark pass:** the pages from jobs 26 to 36 again in dark mode.
### I. Upgraded to First Class (after every job above is done on Economy)

43. **Upgrade the tester (Stripe).**
    - Pay for First Class from the account page with the card `4242 4242 4242 4242`. This is a real upgrade, not the trial from job 33.
    - Back on the site, the account page shows First Class and the next payment's date.
    - The plan's name is right everywhere it shows.
    - "Manage billing" shows the subscription. It's left running, so the account stays on First Class.
44. **What First Class unlocks, on the tester's map:**
    - videos: upload one to a country and it plays (Mux); the video maker takes it
    - originals: a photo uploaded now keeps its original, and "download original" gives the full-size file; check what the site says about the photos uploaded on Economy
    - no advert cards in the photo grid, the photo viewers or the slideshow
    - photo shows: a third one can be made (Economy stopped at 2)
    - the photo count per country says 1,000, not 30
    - the upgrade prompts job 33 found are gone
45. **The other side sees it too.** A map's plan comes from its owner, so on the tester's map:
    - Sam (editor) can upload a video
    - Ella (viewer) sees no advert cards
    - Redeem job 34's gift on the tester, which already pays for First Class: what the site says and does. Then job 38.

46. **Write up.** Sort the findings into broken, wrong and looks off, and list the jobs that were skipped and why.

## The run so far

- **Started 1 Jan 2027**, in Chrome at 1568 × 744 (the window wouldn't go smaller).
- **Made by mistake:** `newcomer@gmail.com` (password `Voyage#2027x`), through the sign-up form before the user said the run uses the seeded tester only. It's unverified and isn't used again; the next reseed removes it.
- **Checked on it and fine:**
  - The sign-up form's messages.
  - The unverified notices on the map and in the country panel.
  - "Send the link again".
  - Escape closes the map tips.

## Findings

1. **Broken: the home page froze the browser tab.**
   - Steps: signed in as the unverified `newcomer` account, on `/map` right after setting up its map, go to `http://localhost:5173/` in the same tab.
   - Expected: the home page.
   - What happened: the tab's title changed to the home page's and React started (at 19:10:35 in its console), then the page stopped responding. Chrome couldn't close the tab. A second tab opened on `/about` froze too, as tabs on the same site share one process.
   - There were no console errors. Not yet known whether it happens signed out, or with a verified account.
2. **Looks off (small): one message for two password mistakes.** With matching but weak passwords, or a confirmation that doesn't match, the sign-up form says "Passwords do not match or fail requirements". It could say which of the two it is.
3. **To check in a build: requests made twice.** The map asked for `GET /api/maps` and `GET /api/maps/<id>` twice each on load. This may just be React's development mode, which runs effects twice.
