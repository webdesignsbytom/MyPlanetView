# Local browser test run

1 Jan 2027. Claude uses the local site in Chrome (Claude in Chrome) as a new, already verified account, tries every feature, and writes down every problem it finds. This is the list of jobs. None has been run yet.

This is separate from `LAUNCH-CHECKLIST.md` section 5, which the user runs on the live site on real phones. This run is local, on a computer, and goes into much more detail.

## Before the run (the user)

- Start the client (`npm run dev`, localhost:5173), the server (`npm run dev`, localhost:4000) and the local S3 (`start-s3.ps1`).
- Once job 1 is in, reseed from `server/`: `npx prisma db seed`, then `npm run seed:showcase` for the demo map. The seed wipes every table, so only do it when no other session is using the local database.
- Emails aren't sent locally. The server prints them in its terminal. The parts marked **(email link)** are left out of this run (the user, 1 Jan 2027): forgot password (job 3), inviting an address with no account (23), changing the email (27) and `/unsubscribe` (28).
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
   - "Forgot password": the email link resets it, and the old password stops working. Left out of this run.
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
    - the video maker (made in the browser; uploaded videos go through Mux, in section I)
16. **The other pages made from a map:** `/compare`, `/show/<code>` (make photo shows until Economy's limit of 2 refuses a third, naming its limit), `/embed/<code>`, `/sent-trip/<key>`, `/import` and `/scan`.
17. **Several maps.**
    - The map switcher.
    - The extra map dialog: every account has 3 maps free, Economy too; the 4th asks to pay.
    - The main map.
    - Deleting a map: it sits in the bin and can be brought back. (Only the daily clean-up deletes it for good, after 30 days.)

### C. Sharing (the tester's map; Sam `user@gmail.com` and Ella `economy@gmail.com`, both on Economy, are the other side)

18. **The share dialog.**
    - Add Ella as a viewer and Sam as an editor. See what each one sees after signing in.
    - Economy's cap on editors: the refusal names its limit.
    - Change a role, and remove someone.
19. **What a viewer sees:** no hidden photos, no GPS, no originals, and no buttons that change anything. Also a viewer typing an editor's address into the URL.
20. **What an editor can do:** add photos, countries and trips, change the map's look, and share it with viewers and editors (invite, change, remove, link on or off, a new link), but not add, change or remove a co-owner or the owner, hand the map over or delete it. On a trip, only the map's editors share it, not someone on the trip alone. An editor sees the role chooser offer only Viewer and Editor, and a co-owner's row with no chooser or bin.
21. **"Anyone with the link".**
    - Turn it on, then open `/shared/<code>` and its passport signed out.
    - Turn it off: the link gives "not found".
    - Make a new code: the old link stops working.
22. **Sharing a trip on its own.** Its link shows the trip only, with no way onto the map.
23. **Inviting an address with no account (email link):** sign up from the invite's link, and the access is there. Left out of this run.
24. **Handing a map over:** transfer it to a co-owner and back.
25. **No way in:** as Sam, open the tester's map, trip and photo by their ids in the URL. Each gives "not found", never "not allowed".

### D. The account page

26. **Profile:** the name (very long, and with emoji) and the travellers.
27. **Changing the email (email link):** the new address needs verifying, and the old one no longer signs in. Left out of this run.
28. **Emails:** the settings (`/unsubscribe` from an email's link is left out of this run).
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
- **The tester, job 3:** a wrong password and an unknown email both give "Invalid email or password". Signing in opens the map with the tips. The tips work with Next, the dots, the arrow keys and "Got it" (a first try failed only because Chrome's save-password box was open).
- **Job 4:** on `/welcome/plan`, Monthly shows £4.49 and £5.99 (founding), and Yearly shows £35.99 and £47.99 a year. Set up as a couple (see finding 4).
- **Job 5, all fine:** dragging, the mouse wheel, the zoom buttons, the arrow keys, + and −, the whole-world button, the `?` shortcuts list, and `/` to go to a country by code or name.
- **Job 6:** the marks made so far:
  - France visited; Japan lived there; Peru want to go.
  - Quick fill: England, Slovenia (ticked by mistake), Italy, Spain, Kosovo and the Canary Islands.
  - Antarctica visited.
  - Stats add up: 8 countries, 4 continents, 6 UN members (Canaries count as Spain, Kosovo as none), 3.5%.
- **Job 8, all fine:**
  - A JPEG with GPS in Paris went into France; one in Rome, uploaded from France's panel, went into Italy "from its location".
  - PNG, WebP and a JPEG with no GPS went into France ("No location in the file").
  - HEIC was refused with the "save it as a JPEG" message, and SVG with "Only JPEG, PNG and WebP".
  - The count went up correctly.
  - The 50 MB limit wasn't tried: the browser tool uploads at most 10 MB.
- **Job 9, so far:**
  - The photo's date filled in France's "First went".
  - The viewer's arrow keys work.
  - The edit box suggested the Eiffel Tower 11 m away; confirming it stamped the passport.
  - Caption (with emoji) and tags save.
  - "Hide from viewers" shows a crossed-out eye on the tile.
  - Moving a photo to Spain and adding the Alhambra works.
  - Download gives the print copy (Economy).
  - Delete asks first in the site's own box.
  - The Unplaced panel moved a photo to Ireland, then said "Every photo has a country now" (see finding 16).
  - Not yet tried: photo folders and setting a cover.
- **Job 10, fine:** the passport's cover, holder page and France's page (entry stamp, Eiffel Tower stamp, "Still to stamp (47)"); Next and the arrow keys turn the pages.
- **Job 11:** the trip "Alps & Adriatic" (Ljubljana, then Italy, reordered with the move button, 1–8 Sept 2024) saved and opened its page. A moment, "Rowing out to Bled island", was added. The timeline shows both. See findings 14 and 15.
- **Job 12, so far:** badges, Where next (suggests Peru), One Shots (Lion ticked, "1 of 129", with the "First sighting" badge), the strings list, and feedback (sent as "An idea", reference FB-34A04F93, for job 37). No console errors.
  - The flight log: LHR to CDG typed in (BA 304, 14 Jun 2024) and CDG to LHR from a pasted barcode text (BA 305; the barcode has no year, so it took 19 Jun 2026). Both were read correctly: 348 km each, the plane arrow, the boarding-pass cards, the airport stamps and the totals. Each made a new trip. See findings 19–21.
  - Pins: set to "Only the landmarks in your passport", only the Eiffel Tower shows; "When zoomed in" shows every landmark's dot. A click on a pin opens the country. See finding 23.
  - Goals: "15 countries by 31 Dec 2027" added; the map's tag reads "10 of 15". See finding 24.
- **Job 13, all fine:**
  - Two items were added (the northern lights in Norway, the Inca Trail in Peru).
  - Ticking off the northern lights opened the done box (story, date, trip, people, photos, a pin, "Mark Norway as visited"), then stamped it DONE. That earned "Ten countries", "First thing done" and "Done in 2027".
  - Editing the Inca Trail's note saved.
  - The filters work. Moving an item up works. Delete asks first in the site's own box.
  - "Manage list" scrolls to the list; "Photos" opens the map with the album. See findings 17 and 18.
- **Job 14, fine so far** (the joining is left for Sam in section C):
  - The challenge "Most countries in 2027" (countries, 1 Jan to 31 Dec 2027) started. Riley leads with 9: Italy is rightly left out (first went 2024), and Slovenia is in (see finding 22). Join link: `/challenges/join/FGHF-NS3N-9TJJ`. See finding 26.
  - `/vs` goes on to `/travel-showdown`. The comparison "Riley vs friends" started, and every number matches the map (10 countries, 8 UN, 4 continents, 11 badges, 1 flight, 10 days away with the empty trip of finding 20). Join link: `/travel-showdown/join/C32P-2NSA-ZZHE`.
- **Job 15** (nothing was downloaded or shared through Windows' share box):
  - The share card (Travel statistics): Post and Story, the design arrows, 13 map colourings, an editable caption. Fine.
  - The poster: sizes, the three tickets (Navy, Cream, Admit one), the title, and the printer's offer marked AD. See finding 27.
  - The year recap (the map's "See your year"): 2027, 2026 and 2024, each with the right places, photos, stamps, trips and numbers; the sharing slide has 12 designs and "Your year as stories". See finding 28.
  - The slideshow: arrows, Pause, full screen, and Escape. See finding 29.
  - The guess game (Travel statistics, "Travel Game"): made with 4 photos; the hidden one is rightly left out. Link `/guess/QSY9-N9D2-9PKE`, to be played signed out in section F.
  - Postcards (a country's panel): a City photo, a message "To Sam"; Landmarks and "Your photo" are locked on Economy. Link `/postcard/32RW-B6TZ-M4KN`, for section F.
  - The scrapbook: the Kraft journal look, a page for every country and the two landmarks, "2 of 1,588 seen". Fine.
  - The video maker (Travel statistics, "Make a video") works on the device, not through Mux, and is open on Economy: the map reveal made a 15.5-second upright video (1080 × 1920) within 10 seconds. Not saved.
- **Job 16:**
  - `/compare`: comparing with the demo map's code is refused with "That link doesn't work", rightly: the demo map isn't in the database after the reseed (its code gives 404; it comes from `seed:showcase`). To retry in section C with a map shared with the tester.
  - Photo shows: "Europe highlights" (4 photos; the hidden one can't go in) is `/show/E4MQ-F36X-SSAT`, and "Two favourites" (2, in the order chosen) is `/show/HH5J-XQJS-DTGK`. At 2 of 2 the box says "Delete one, or upgrade to save more" and its Save button is off. A third sent straight to the API got 409 with `limit: photoShows`, used 2, max 2. Both shows are for section F.
  - `/embed/<code>` needs link sharing on: in section C.
  - `/import`: a small Polarsteps-style zip (scratch folder `polarsteps-fake.zip`: "Portugal by train", May 2023, Lisbon and Porto, one photo, one story) brought 1 trip, 1 photo and 1 story. Run again, it found the trip and photo already there, and the story wasn't added twice. See finding 32.
  - `/scan` (from the country list's "Scan your photos"): three photos with GPS were read; the Netherlands (new, 20 Apr 2022) was added with a celebration; France and Italy were "on your map already". The Rome photo was suggested for "Alps & Adriatic", whose dates fit. All three uploaded, at about 9 seconds each. See findings 31, 33 and 34.
  - `/sent-trip/<key>`: not found yet from the map; left for later.
- **Job 17, fine:**
  - "Work trips" and "Dream trips" made; the switcher shows each map's counts.
  - A 4th map brings up "Pay for another map" (£2.99 a month or £29.00 a year, "Go to checkout"); "Not now" taken. See finding 35.
  - Deleting "Dream trips" asks for DELETE MAP (lower case works too), goes back to the main map, and lists it under "Recently deleted, 30 days left"; Restore brings it back.
  - "Make this my main map" (Settings, Plan) works both ways; Riley's map is the main one again.
  - A blank map's badges read "0 of 57", so finding 13's total grows as features get used.
- **Job 25, fine** (as Sam, before the map was shared): the API gave 404 for Riley's map, its photos, the trip, a photo, and a PATCH on that photo, each with "doesn't exist, or it hasn't been shared with you". The pages show "Lost luggage" and "Trip not found".
- **Job 18, from Riley's side:**
  - Ella (`economy@gmail.com`, viewer) and Sam (`user@gmail.com`, editor) were added at once, as they have accounts: "Shared with … They've been emailed."
  - `editor2`–`editor5@example.test` became invites "until 15 Jan 2027". A sixth editor was refused: "A map can have up to 5 editors." Each cancel asks first in the site's own box; after all four, "2 people".
  - Sam to Viewer and back to Editor saved (still Editor after closing and reopening the box). See finding 37.
  - Removing Ella asks first ("Remove Ella Brooks?"), then "1 person". She was added back as a viewer for job 19.
  - The invite form offers Viewer, Editor and Co-owner. A person's row offers only Viewer and Editor: becoming a co-owner needs a traveller, so it goes through the invite form (by design, in the code).
  - "Make owner" shows under the viewer's name too: to check in job 24.
- **Job 19, fine** (as Ella, viewer of Riley's map):
  - "Your maps" lists it under "Shared with you": "Viewer, Riley Morgan's map · 12 countries · 8 photos" (Riley has 9; the hidden one isn't counted).
  - The API gives her 8 photos with no hidden one, no GPS and only thumbnail and display links (no original). A single photo is the same.
  - Refused with 403: editing or deleting a photo, renaming the map, its sharing settings, a photo upload, a video upload and a design picture upload. Downloading the map's data: 404.
  - The screens: a country's panel has no mark, upload or delete buttons; "About this photo" shows only the country and landmark; the bucket list (panel and page), goals and badges are read-only; the share box says "You're a viewer on this map" with "Remove me from this map"; Settings shows only the map's look. See findings 38 to 40.
  - The trip "Alps & Adriatic" says "You can view", with Travel Desk, Share and "Add to my map", and no editing. See finding 39.
- **Job 20, fine** (as Sam, editor of Riley's map):
  - "Your maps": "Editor, Riley Morgan's map · 12 countries · 9 photos" (the hidden one included). The API gives him the hidden flags, the originals' links and each photo's place (latitude and longitude).
  - A country's panel has "Been there?", "First went", "Plan a trip", notes, "Add photos" and the moments' buttons. Greece set to "Want to go" saved on Riley's map, and back to "Not yet".
  - Uploading `test.png` to Portugal took about 3 seconds: "No location in the file, so it went in Portugal", now "2 of 30". The box counts Riley's plan, and "Keep your originals" says "A map's plan is its owner's. Ask Riley Morgan, the map's owner, if they'd like to upgrade it."
  - The photo viewer has Edit, "Download print copy" (not pressed) and Delete. The caption "Added by Sam as an editor" saved.
  - The share box: "You're an editor on this map. Only its owner and co-owners can change who has access", plus "Remove me from this map" and the slideshows.
  - Refused with 403: renaming or deleting the map, its sharing settings, link access, a new link, adding someone, and making himself co-owner. Downloading the map's data: 404.
  - Back as Riley: 10 photos, with Sam's in Portugal and its caption.
- **Job 21, so far** (Riley's map, "Anyone with the link" on):
  - The box says "Anyone with the link can view it in their browser: no app or account needed." The link stays `/shared/RRV6-2427-M3FN`.
  - With no cookies, the API gives the viewer role and 9 photos (the hidden one left out), with no places and no originals. The code also works as `rrv62427m3fn`.
  - "Put it on your website" gives an iframe of `/embed/RRV6-2427-M3FN`, and says that making a new link stops it working.
  - Signed out: the map opened in about 45 seconds, with "Make your own travel map, free" and no Share, Your maps, bucket list or Feedback; it's noindex. The album has 9 photos and no edit buttons. The passport opens at `/shared/RRV6-2427-M3FN/passport`. The embed page shows the map with "12 countries · 4 continents · Open the map · Passport" and "Made with My Planet View", its links opening a new tab.
  - "Make a new link" asks first ("Anyone using the old one loses access, unless they were added by email"), then "A new link is ready. The old one no longer works." The old code gives 404 (its photos too); the new one, `YKR9-CWW4-72M5`, works.
  - Back to "Restricted": the new code gives 404, "That share link doesn't exist or has been turned off.", and the embed row says "Needs 'Anyone with the link' above". The trip "Portugal by train" is still on "Anyone with the link".
- **Job 24** (handing the map over and back):
  - Riley, "Make Sam Carter the owner": "Their plan decides its limits from now on, and only they can share it, hand it on or delete it", with "Stay on the map as an editor" ticked. Riley became an editor; Sam the owner, with Ella still a viewer.
  - Signing out while a page was open shows "Pass expired. You were signed out while this page was open", with "Sign in again".
  - As Sam, "Make Riley Morgan the owner" (Sam staying as an editor): the map went back, and Sam is its editor again.
  - Riley's maps after the round trip: a new blank "My map" as the main map, plus the three before. See finding 41. "Riley Morgan's travels" was made the main map again and "My map" (no countries, no photos) went to the bin, so Riley has 3 maps, the main one as before. See finding 42.
  - "Make owner" is offered for a viewer and an editor alike, so the note in job 18 is by design.
- **Section D, the account page** (as Riley): one heading, with the sections Profile, Email, Password, Two-step sign-in, Devices, Your plan, Gifts, Invite a friend, Postcards you sent, Bring your travels, Emails we send, Your data and Delete account.
  - Job 26: the name field takes up to 80 characters. A 168-character name with emoji (set from the page, past that limit) was saved cut to 80: "Your name has been updated." A blank name is refused, "Enter a display name." See finding 43. Put back to "Riley Morgan". The travellers are in the map's settings, not here.
  - Job 28: "Emails we send" has On this day, Welcome home and Special offers (off). Turning Welcome home off saved (the API said so) and it's back on, with no message of its own.
  - Job 29: "Set it up" asks for the password, then shows the QR code, the key, "Save as a file", "Copy" and "Turn it on". See finding 44. Cancelled: two-step sign-in is still off.
  - Job 30: with a second session signed in from the shell, "Sign out other devices" said "You've been signed out everywhere else." The other session was signed out and this browser stayed in.
  - Job 31: the invite link is `/sign-up?code=` with a 9-character code, plus "Copy link" and "Share the link" (not pressed), and the counters (0 joined, 12 to earn this year). It's to be opened signed out.
  - Job 32: Gifts ("Open it", "Give a gift"); Postcards you sent (the France postcard with Share, Open it, New link and Delete); Bring your travels (the scan and the Polarsteps import); Your plan (Economy, "242 of 250 places left" at the founding price, Try and Upgrade for Business and First Class, Compare the plans, Add an extra map).
  - "Download my data", read through the API, not downloaded: the account, the plan, the maps you own and those shared with you, challenges, feedback, postcards and orders. Each map has its countries, trips, moments, goals, badges, who it's shared with, and its photos with a `file` link, place and "uploaded by you". See finding 45.
- **Section E, so far:**
  - The pricing page's "Prices in" choice: US dollars shows $3.75 to $79.99 and "Prices are in US dollars"; back to pounds.
  - "Try First Class free" (account page) went straight to Stripe Checkout, "My Planet View sandbox" with its Sandbox badge: "Try First Class, 30 days free, then IDR 1,164,357.45 per year starting 31 January 2027" (local currency). **The card form is hidden from the browser tool** (payment pages keep card fields out of its reach), so Claude can't pay, even with Stripe's test card. Tried again with the computer quiet: the tool greys out Stripe's whole page on purpose and shows none of its fields, only the links round them. Stripe's back link returned to the account page: "Checkout was cancelled, so nothing was charged."
  - Not paid, for that reason: the trial and cancelling it, an extra map, buying a gift (`/gifts`: "Pay £63.99 for the gift"), and later the First Class upgrade (job 43).
  - Job 37, as the tester: `/admin` goes back to the home page; the admin API refuses with 403, "This action requires an admin or developer role"; making itself admin through the role route (403) or better-auth's update-user ("role is not allowed to be set") fails, and the role stays USER.
  - Job 37, as Alex (`tom@gmail.com`): `/admin` shows "Two-step sign-in needed. The admin pages need two-step sign-in. Set it up on your account page", and the admin API refuses with the same words (403). Setting it up needs a phone app's code and would leave the seeded account asking for one, so the admin pages are yours to do, or skipped. See finding 46. The contact message (job 35) and feedback FB-34A04F93 are waiting there.
  - The shop: `/shop` ("Your travels, printed", with the poster, framed poster, canvas, mug and postcard), `/shop/poster` (£13.99 to £22.99, "Choose from your albums", its questions) and `/shop/orders` ("Nothing ordered yet."). No order made.
- **Job 35, so far (signed out):** the guess game `/guess/QSY9-N9D2-9PKE` played through: Ireland right (+1,000), France for the Alhambra ("about 1,144 km from your guess", +452) and for Italy (+522), the Eiffel Tower right. "2,974 of 4,000 points", then the leaderboard name box and "Challenge your friends" (not pressed: it may open Windows' share box). "Test visitor" went on the board: "You're number 1 on the board."
  - The postcard `/postcard/32RW-B6TZ-M4KN`: "A postcard from France, to Sam · from Riley"; the front (Greetings from France, Albi) and, turned over, the back (the message, "To: Sam", a stamp and postmark, the photo's credit). The download buttons weren't pressed.
  - The shows `/show/E4MQ-F36X-SSAT` (4 photos) and `/show/HH5J-XQJS-DTGK` (2): both play to the end card ("Play again", "Shuffle and play", Share, "Make your own travel map, free"); noindex; the API gives no places and no originals.
  - Home, about, FAQ, pricing, contact, the daily landmark game, the user agreements, credits, `/travel`, Europe, the Austria and Belgium guides, "Where to go in May" and the "page not found" page ("Wrong gate", noindex): each has its own title, one heading and one main box, with no console errors. The guides' titles leave out " | My Planet View" on purpose (kept short so they're never cut). Home to About took a quarter of a second.
  - The contact form sent "Test Visitor" (`visitor@example.test`): "Thanks, your message is on its way." For job 37.
  - The cookie banner (the browser's saved choice set aside, then put back): it comes up about 10 seconds after the page opens (a set timer), with "No thanks" and "Accept analytics". No analytics request before or after "No thanks". The local site loads no analytics even with a yes, so that side can only be checked in a build. The demo map's old code (`PZ5X-2VJZ-F2Q4`) is gone: after a full reseed, `seed:showcase` makes it with a new random code, printed in its output.
- **Job 22, fine** ("Portugal by train", link on): its link is `/shared/EDKT-Y6KV-BPDT`. With no cookies the API gives the trip, its 1 photo and 1 moment, no map visits, and 404 for the passport. Signed out, the page shows the trip ("You can view", Travel Desk, its map, photo and slideshow) with no link onto Riley's map.
- **Job 39, so far:** a real double click on the bucket list's "Add it" (80 ms apart) saves once, as the button is disabled by the second click; only two clicks from a script in the same instant saved twice. The three test items were deleted again, each asking first. Back and Forward through Travel and FAQ work (Back from the bucket list went on to the old Stripe page, as it was in the tab's history). Reloading `/maps/<id>/trips` opens it straight away ("All trips", 4 trips).
- **Job 40, so far:** the skip link is the first Tab and Enter puts focus on the main box. The bucket list's delete box starts on Cancel, Tab and Shift+Tab stay inside, Escape closes it and focus goes back to its button. A mouse click leaves no ring; Tab shows a solid 3px one. The share box starts on Close and Escape closes it, but Tab leaves it (finding 47).
- **Job 31's invite link, fine:** opened signed out, `/sign-up?code=…` shows "Join My Planet View" with the code already in "Promo code (optional)" and "Riley invited you: your first month of Business or First Class is free. Choose one on the next page." Not submitted.
- **Job 41, fine (layout only):** Chrome wouldn't shrink its maximised window, so each page was opened in a 390 by 844 frame on top of the tab (the same phone layout, with no touch). Nothing sticks out past the right edge on the map, its menu and all twelve panels (country list, where next, timeline, badges and goals, bucket list, one shots, album, stats, your maps, share, feedback, settings), the bucket list, passport, scrapbook, trips and trip pages, challenges, account, import, scan, gifts, shop, poster and compare pages. The menu, country list, album, settings and the passport book were looked at too: each fits and reads well.
- **Job 33's trial, fine** (you typed the test card, as the tool can't): back on `/account?billing=trial`, "Your free trial has started: nothing is charged until it ends, and we email you a week before." and "First Class · Free trial: 30 days left, until 31 Jan 2027 · Free until 31 Jan 2027. Your first payment, £47.99 a year, is then, unless you cancel before." (the founding price).
- **Job 44 on the trial's First Class, fine:**
  - The map's plan is First Class (1,000 photos and 20 videos a country, 100 shows); the passport's cover says First Class.
  - Video: Portugal's upload box says "2 of 1,000 photos" and "0 of 20 videos". A 4-second MP4 (made in the browser, as the seed videos are over the tool's 10 MB limit) went in: "Added. Videos keep no location, so it went in Portugal." It opens as "Video, 4 seconds" and plays (640 by 360).
  - Originals: a 2400 by 1600 JPEG uploaded now keeps its original byte for byte (`bestCopy: ORIGINAL`, "Download original"); the 10 photos from the Economy days keep their 1920-wide print copies (`PRINT`, "Download print copy").
  - No advert slots (`data-offer-slot`) in the album, and none in 20 seconds of "Play my world".
  - A third slideshow: "2 of 100 saved", then "First Class test show" saved with 10 photos.
  - The tab stopped answering for about 45 seconds after the slideshow was closed and "Slideshows" pressed, with the computer at 4% CPU straight after (finding 48).
- **Job 45, so far:** Ella (viewer) sees no advert slots on Riley's First Class map (11 photos, the hidden one still hidden), where her own Economy map's album has 4, each with "No ads with…". Sam's video: refused at first (finding 49); after you cleared old videos from Mux, "sam-video.mp4 · Added", and it plays. Its tile says "Video, 5 seconds" while the player shows 0:04 (4.07 s); Riley's 3.65 s one says 4 seconds, so the tile may round up (small).
- **Job 34's gift, fine** (the third try; you typed the card): with `stripe listen` running in WSL (its CLI is logged into "My Planet View sandbox"; the Windows one is on Byte Toast Studio), every event came back `[200]`. "Your gifts": "A year of First Class for Riley · Ready to give · bought 1 Jan 2027", with "Copy link", "Share" (not pressed) and "Open the gift". `/gift/<code>`: "A year of First Class · For Riley · From Riley Morgan", the message with its emoji, the gift ticket and "Redeem the gift". The first two gifts were paid with no listener (finding 52), so they're in Stripe's sandbox only.
- **Job 45's redeem:** on Riley, already on the First Class trial, "Redeem the gift" says "You already have that plan or a better one, so keep this gift for someone else." The gift stays ready (finding 54).
- **Job 38, fine: the tester deleted, and Stripe cancelled.** The account page's delete offered "Riley Morgan's travels" to Ella or Sam (Sam chosen by default) or "Delete it" (chosen); "Work trips" and "Dream trips" went with it, as nobody else was on them. With the password, "Delete my account" asked first in the site's box ("Delete your account? … 'Riley Morgan's travels', 'Work trips', 'Dream trips' are deleted, with every trip and photo on them … It cannot be undone."). After Confirm: the home page, signed out; signing in as the tester gives "Invalid email or password"; the map's code `YKR9-CWW4-72M5` and the trip's `EDKT-Y6KV-BPDT` give 404. At Stripe (read with WSL's CLI), the First Class trial went from "trialing" to "canceled" at that moment. The gift Riley bought is still ready and redeemable; its page now reads "For Riley" with no "From". Reseed to get the tester back.
- **Job 33's extra map: not possible during the trial.** "Add an extra map" is greyed out with "Extra maps can be added once your free trial ends." (the account page: "An extra map is £3.99 a month or £39.00 a year").
- **Test photos** are made by `make-test-photos.mjs` in the session's scratch folder (GPS written into two seed photos).

## Summary (job 46)

**First Class (on the trial you paid for):** videos (Riley's, and Sam's once Mux had room), originals kept, no adverts for the owner or a viewer, a third slideshow and the 1,000-a-country limit all work. A First Class gift was bought and shows on its page; it can't be redeemed during a trial (54). Fixed on your say: the navy-on-navy notices (51, with a thumbs up on the gift's thanks) and the hard-to-read error box (53). New: 48 (a freeze after a slideshow, to check), 49 (Mux was full; cleared by you, but nothing says so when it happens), 50 (Mux's raw error shown; looks off).

**Broken:** none left.

**Wrong:** none left.

**Looks off:** none left.

**To check (may be by design):** none left.

**Fixed since (your call):** 2, 3, 4, 5, 7, 9, 10, 11, 16, 18, 19, 21, 22, 24, 25, 28, 29, 31, 32, 33, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 49, 50, 51, 53, 54, 55, 56. **Left as they are (your call):** 1, 6, 13, 15, 20, 23, 26, 27, 30, 34. **Not seen again:** 48. **Deleted:** 8, 12, 14, 17.

**Slow or frozen: the computer, not the code (your call, 2 Jan 2027):** 1, 6, 30 and 34. Each came while other work had the computer at 70 to 100% CPU, and none came back with it quiet.

**Not done, and why:**
- The email links (jobs 3's forgot password, 23, 27, 28's unsubscribe link): left out by you.
- Paying through Stripe: the browser tool hides Stripe's pages, so you typed the test card for the trial and the gift (the gift needs `stripe listen`, run from WSL). Not done: an extra map (not offered during a trial), cancelling the trial in "Manage billing" (Stripe's page), and job 43's paid upgrade (not the trial).
- The demo map (job 36): its code changed with the reseed; needs the one `seed:showcase` printed.
- The admin pages (job 37): they need two-step sign-in on `tom@gmail.com`.
- The dark pass (job 42): needs the computer set to dark mode.
- Deleting the tester (job 38): done last (see the run above).

**Left as it is after the run:** Riley's map is Restricted with the new code `YKR9-CWW4-72M5`; the trip "Portugal by train" still has its link on (`EDKT-Y6KV-BPDT`); Sam (editor) and Ella (viewer) are still on the map; "My map" is in Riley's bin; the test upload `test.png` is in Portugal; the guess game's "Test visitor" is on its board; the contact message and feedback FB-34A04F93 wait for the admin pages.

## Findings

1. **Left as it is (your call: the computer, not the code): the home page froze the browser tab.**
   - Steps: signed in as the unverified `newcomer` account, on `/map` right after setting up its map, go to `http://localhost:5173/` in the same tab.
   - Expected: the home page.
   - What happened: the tab's title changed to the home page's and React started (at 19:10:35 in its console), then the page stopped responding. Chrome couldn't close the tab. A second tab opened on `/about` froze too, as tabs on the same site share one process.
   - There were no console errors.
   - Retried later as the verified tester (the map, then `/` typed in): the home page loaded within 10 seconds and scrolled fine, and it did signed out too. Not seen again.
2. **Fixed (your call): one message for two password mistakes.** With matching but weak passwords, or a confirmation that doesn't match, the sign-up form says "Passwords do not match or fail requirements". It could say which of the two it is. Now every new-password form (sign-up, reset, change password) names what's wrong: which rule the password breaks, in the rule's own words, or that the copy is missing or doesn't match; the server says the same.
3. **Fixed (your call): requests made twice.** The map asked for `GET /api/maps` and `GET /api/maps/<id>` twice each on load. This may just be React's development mode, which runs effects twice. It wasn't the development mode (the site doesn't use React's double-check mode), so the doubles were real: your maps, the unplaced photos and your challenges were each asked for again a moment after the first answer. Each is now asked for once. The map itself was already asked for once on the map page; the second was most likely the welcome page's, just before.
4. **Fixed (your call): a couple's map saved with one traveller.** On `/welcome`, with "A couple" chosen and traveller 2's first name (marked required) left empty, "Start my map" saved a COUPLE map with only traveller 1. No message was shown. Fixed: every traveller shown needs a first name. An empty one gets "Add traveller 2’s first name." at the field, with the focus there, and nothing is saved (on `/welcome` and in Settings). The server still accepts a couple's map with one traveller for a while, as the new map form adds the partner after (your call: fine).
5. **Fixed (your call): the welcome page puts the whole name in "First name".** For the tester it filled "Riley Morgan" into first name and left last name empty. Its default map name, "Riley Morgan's travels", has a straight apostrophe where the site's own words use ’. Fixed: the first word goes in first name and the rest in last name (on `/welcome`, the new map form and the map made at sign-up), and suggested map names use ’ ("Riley’s travels").
6. **Left as it is (your call: the computer, not the code), slow: leaving the map with a full page load** (typing a new address, or reloading) kept the tab busy for about 10 seconds before the next page drew. Moving between pages inside the site is quick. Finding 1 may have been this plus Chrome's save-password box. After signing in, the map took 20 to 30 seconds to open. Signing in as Ella was worse: the tab stopped answering for about 80 seconds on the sign-in page, then the loading screen ran twice (its bar went back to half), about 110 seconds in all. Chrome itself wasn't busy, but the dev server took 5 to 10 seconds a file. Another session was editing the home page's files at the time (the console showed the dev server's reload errors for `homeData.js`), which may be the cause here: to retry in a build. Later freezes in the run (the guess game, the shows, the home page) came with the computer at 70 to 100% CPU from other work (a full test run and other projects' dev servers), with Chrome itself nearly idle; with the computer quiet, the same pages opened at once.
7. **Fixed (your call): the Canary Islands' celebration outline** ("You visited the Canary Islands!") shows only Lanzarote and Fuerteventura. Tenerife, Gran Canaria, La Palma, La Gomera and El Hierro are missing, though the map draws all seven. Now all seven show: a country's outline keeps islands near its main island as well as near the rest, so Cape Verde, the Comoros, the Azores, both halves of Malaysia and a few other island groups are whole now too.
9. **Fixed (your call): opening the "Been there?" dropdown scrolls the country panel.** In France's and Peru's panels, the title is then cut off at the top. Antarctica's list opens upwards and doesn't jump. Fixed: the ticket holds still while the list is open, and the list opens on the side with more room.
10. **Fixed (your call): strings.** The strings list now reads in travel order ("Kosovo to Antarctica"), in the order the places were first visited. "Tick several countries" tying no strings is left as it is.
    - "Tick several countries" ties no strings, though marking places one at a time ties each to the one before (your rule of 24 Nov).
    - The strings list shows each pair in code order, not travel order. Marking Antarctica after Kosovo lists "Antarctica to Kosovo".
11. **Fixed (your call): "Carry on" after a celebration sometimes closed the country list.** After marking Japan "Lived there" from the list, the list had closed. After the quick fill it stayed open. Couldn't be made to happen again in tests; the likeliest cause is fixed: after choosing a status in a row, its dropdown stayed open under the celebration, where a click or Escape closed the list. Now the row turns back into its stamp straight away, and "Carry on" returns focus to it.
13. **Left as it is (your call): the badges total keeps changing.** It went from "of 57" to "of 63" while marking countries and adding landmarks, then to "of 72" after using the bucket list. If badges are meant to appear as features get used, fine; if not, the total is wrong. It's by design: a country's landmark set (bronze, silver, gold) appears once a landmark there is stamped, and each year with a bucket list tick gets its own badge.
15. **Left as it is (your call): the trip's title doesn't follow its stops.** It was named "Trip to Italy" from its first stop. After adding Ljubljana and moving it first, the header photo changed to Slovenia's but the title stayed "Trip to Italy". A trip's name is made from its first stop once, then it's the trip's own.
16. **Fixed (your call): unplaced photos are hard to find.** The upload message points to "Unplaced photos", but the only way there is the "Unplaced (N)" button in Travel statistics. The album calls the same photos "No country yet". Fixed: the album has an "Unplaced photos (N)" section for the map's editors, where a photo opens to be given a country. The upload note's "Unplaced photos" opens it, and "No country yet" is now "Unplaced" everywhere. The statistics' "Unplaced (N)" opens it too.
18. **Fixed (your call): focus is lost after moving a bucket list item.** After "Move up", keyboard focus goes back to the top of the page, so a keyboard user has to find the list again. After a delete, it moves to the list's heading, which is better. The arrow was switched off while the move saved, which drops focus. Now focus stays on the same arrow of the item moved (or its other arrow at the top or bottom).
19. **Fixed (your call): deleting a flight didn't ask first.** The bin on a flight's card deletes it at once, where photos and bucket list items ask in the site's own box. The message above still says "1 flight added." after the delete. Now the bin asks in the site's own box ("Delete this flight?"), and afterwards the line above says the flight was deleted.
20. **Left as it is (your call): deleting a trip's only flight leaves the trip.** The flight CDG to LHR made "Trip to London". After deleting the flight, the trip is still on the timeline with nothing in it. The trip stays, as someone may still be working on it.
21. **Fixed (your call): a flight's trip took the airport's whole place name.** The flight to CDG suggested "Trip to Paris (Roissy-en-France, Val-d'Oise)", and the cards say "Paris (Roissy-en-France, Val-…". "Trip to Paris" would read better. The flight to LHR gave a plain "Trip to London". Now airports' cities are the city alone, so the flight to CDG suggests "Trip to Paris" and its cards say "Paris".
22. **Fixed (your call): trips don't set "First went".** France's "First went" stayed 15/06/2024 (from a photo) after the flight to Paris on 14/06/2024 was saved, with France on its trip. Slovenia, visited on the Sept 2024 trip, has no "First went" from it, so it counts in a challenge for 2027 from the day it was ticked. Fixed: finishing a trip, its stops and flights now date a country's "First went" when earlier (a stop's arrival, else the trip's start; a flight's landing), and removing them puts back the earliest date left. Challenges count a country from that date, not from when it was ticked. Trips finished before the fix keep their dates.
23. **Left as it is (your call): the stamped landmark's gold pin is nearly invisible on a yellow country.** On France (yellow on this map) the Eiffel Tower's gold dot can hardly be seen; the red pins of the other landmarks show clearly.
24. **Fixed (your call): the map page shifted up 12 px after adding a goal.** With Badges & Goals still open, the page's outer box (`h-dvh overflow-hidden`) had scrolled 12 px, leaving a strip of sea colour along the bottom. It goes back when the panel closes. `overflow: clip` would stop a box from being scrolled this way. Now the map page's outer box can't be scrolled at all.
25. **Fixed (your call): flights' screen-reader text has a typed arrow.** Each flight's hidden label reads "CDG → LHR", so a screen reader says "right arrow". "CDG to LHR" (as the delete button says) would read better. Fixed: it reads "CDG to LHR". No other read-out text had a typed arrow.
26. **Left as it is (your call): a challenge's page reuses `/challenges`' photos.** The page of one challenge has the same four photos (the Mongol Rally cars, Cappadocia's balloons, the rally car, the zipline) as the challenges page. Your rule is one photo, one page.
27. **Left as it is (your call): the poster's ticket lists Antarctica under "10 countries".** The ticket says 10 countries and names 11 places; Antarctica is a special place, not one of the 10.
28. **Fixed (your call): the year recap's contents skipped a number.** 2026's list goes 2, 3, 4, 6, and 2024's goes 2 to 6, then 8, because the advert is a slide of its own. The advert slide itself fills only the top left of the box, with "No ads with Business" floating below. Now the contents number only the year's own slides (2, 3, 4, 5 …), and a travel offer on the advert slide sits in its middle with "No ads with Business" just under it, as in the slideshow. On a computer the advert slide now has the same gold-edged box as the other slides (your choice, 2 Jan 2027).
29. **Fixed (your call, as said before): one Escape left full screen and closed the slideshow too.** You might expect the first Escape only to leave full screen. Now one press never does both, and closing the slideshow never takes the site out of its full screen: in Chrome, Edge and Opera on a computer the slideshow keeps Escape (hold it for two seconds to leave full screen); elsewhere the first Escape only leaves full screen.
30. **Left as it is (your call: the computer, not the code): the first click on "Share this map" did nothing** just after coming back to the map from another page; the second opened it. After Escape closed it, focus went to the page, not back to the button. (The next time, from `/map`, the first click worked.) It happened again after signing in, and a click on the button's place on screen always worked, so it's probably the test tool's click, not the site.
31. **Fixed (your call): after a scan, the map didn't show the new photos.** After `/scan` uploaded 3 photos, "Open the map" (inside the site, no reload) showed the album's old 6 photos, and the Netherlands' panel said "No photos from Netherlands yet". The server had all 9. Probably the panels' data kept for the visit (`panelCache.js`) isn't cleared when `/scan` uploads. Now every page that changes a map away from the map page (the scan, the import, the trip page, a sent trip saved, travel copies) makes the map fetch fresh when you go back to it.
32. **Fixed (your call): the import's second run says "Stories: 1 of 1".** The trip and photo say "there already", but the story line reads as if it was brought again. It wasn't: there's still one "Lisbon" moment. Fixed: it reads "Stories: 0 of 1, 1 there already".
33. **Fixed (your call): the scan uploads photos that are already on the map.** The Paris and Rome photos, uploaded in job 8, were uploaded again by the scan. France now has the Eiffel Tower twice and Italy the Rome photo twice. "Nothing is uploaded twice" holds only between scans. Fixed (your idea): photos already on the map are set aside before uploading and you're asked once, "2 of these 3 photos are already on this map. Add them again?", with "Skip them" or "Add them anyway". On the map's uploader, a trip's and `/scan`. Photos uploaded before the fix aren't recognised, and videos aren't checked.
34. **Left as it is (your call: the computer, not the code): the scan page froze for about a minute after its upload.** Once "3 photos uploaded" showed, the tab stopped answering for well over 45 seconds, twice. Then it was quiet again (no long tasks, 93 MB used, no console errors). Maybe the same as findings 1 and 6.
35. **Fixed (your call): at 3 of 3 maps, the new map form doesn't say a 4th costs money.** It opens as usual, with "A couple" chosen by default (the main map's type), and only after a name is typed and "Create map" pressed does "Pay for another map" appear. Each new map's traveller also gets the whole name "Riley Morgan" as first name (as in finding 5). Fixed: at the limit the button reads "Create new map for £29.00 a year" (or the month's price on a monthly plan), so it's clear before pressing. Checked at phone width on 2 Jan 2027: the longer words don't fit. At 390 and 320 wide the button pushes the form wider than the screen, Cancel slides off the left edge, and a sideways scrollbar appears. Fixed the same day: with a price, the buttons stack, the price button first across the form and Cancel below it, and on a phone the price goes on its own line inside the button.
36. **Fixed (your call): the distance travelled didn't change after the imported Portugal trip.** Trips did count, but an imported stop has a town name and no landmark, so Lisbon and Porto both sat on Portugal's pin and the leg between them came to 0 km. Now a stop naming a known town (a capital or an airport's city) sits at that town, as the year recap already did, so the trip adds about 275 km. The other totals that differ between pages (the year in travel's countries, photos, trips and days against the stats) count different things, and that's fine (your call, 2 Jan 2027). Fixed on 2 Jan 2027: the passport counted one country too many on a map split into the UK's nations (the UK marked before the nations were chosen), and landmarks ticked "been here" now have a date, so the year in travel counts them.
37. **Fixed (your call): changing someone's role says nothing.** Sam to Viewer and back saved, but no message showed and nothing was read out (the box's message area only cleared "Shared with …"). Removing someone is the same: the count drops and the list closes, with no message. Adding someone does have one. Fixed: "Sam is now a viewer.", "Sam no longer has access to this map." (a trip's too) and "The invite to … is cancelled.", read out, with focus kept in the list.
38. **Fixed (your call): a map shared with you still says "your".** On Riley's map, Ella sees "Your 2026 in travel is ready" and Riley's next goal, and the badges read "Your first country visited or lived in" and "a sticker on the suitcase once it's yours". Signed out on the shared link, the album's button says "Play my world". Now a viewer or anyone on a shared link reads the owner's first name: "Riley’s 2026 in travel", "Riley’s next goal", "Riley’s first country visited", "Play Riley’s world". Editors and co-owners keep "your".
39. **Fixed (your call): "Remove me from this trip" on a trip you see through a map.** Ella, a viewer of Riley's map, isn't on the trip herself. The trip's share box still offers "Remove me from this trip", and pressing it says "That person doesn't have access." It could be left out, or point to leaving the map. Now the button shows only for people on the trip itself; someone who sees it through its map gets "You see this trip through its map, “…”. To leave, press “Share this map” on the map and choose “Remove me from this map”."
40. **Fixed (your call): a viewer's style pick.** In Settings on someone else's map, the note "This map is shown in the style its owner chose, so the one you pick here is for your own maps" appears only after a style is picked, and pushes the styles down. It could show from the start. Visitors (viewers and anyone on a shared link) no longer get Settings at all. Editors keep Settings and can now change the map's style, visited look and design for everyone, like the owner.
41. **Fixed (your call): handing your main map over and back left it needing to be paid for.**
    - Steps: Riley (Economy, 3 maps: the main one, "Work trips" and "Dream trips") makes Sam the owner of the main map, then Sam hands it back.
    - What happened: when the main map went, a new blank "My map" was made as Riley's main map (the code's `ensureDefaultMap`), though Riley still had two other maps. It took one of the 3 free map slots, so when Riley's own map came back it was a 4th map with 60 days' grace: "It's yours to use in full until 2 Mar 2027. After that it needs paying for as an extra map, or making your main map, to keep taking photos."
    - Expected: one of the maps Riley already has becomes the main map (or none is made while there are others), and getting your own map back doesn't start a grace period. Making it the main map again and deleting "My map" puts it right.
    - Fixed: when your main map goes, one of your other maps becomes the main map (the one your plan already counts first, so nothing locks), and a blank "My map" is made only if you have no other map. A map that comes back to you with room has no grace note. Its grace date is kept behind the scenes, so passing a map through someone with room never gives it a fresh 60 days.
42. **Fixed (your call): "This map was handed to you… needs paying for" stayed after it was made the main map again.** In Settings, Plan, "Make this my main map" worked ("Your main map, so it travels on your Economy plan"), but the notice that it "needs paying for" after 2 Mar 2027 stayed beside it until Settings was reopened. Later, on a fresh load, the map page's own note still says "This map was handed to you. It's yours to use in full until 2 Mar 2027. After that it needs paying for as an extra map, or making your main map". The server keeps `graceUntil` on the map after it becomes the main map (`isDefault: true`). Nothing gets locked, since the main map always counts as on the plan (`utils/mapSlots.js`), but the message is wrong. Now the note shows only while the grace is what keeps the map on your plan: never on your main map, nor on a map that fits in your plan, and it goes at once after "Make this my main map".
43. **Fixed (your call): an old "done" stayed beside a new error.** On the account page, after a name was saved, a blank name showed "Enter a display name." while "Your name has been updated." was still there. Now an edit or a new error clears the section's old message, on the profile, two-step sign-in and email sections.
44. **Fixed (your call): the two-step sign-in QR code was cream on white.** The code is drawn `text-poster-ink` on `bg-photo-white`, but inside the navy card the ink comes out cream (`rgb(255, 237, 201)`), so the squares are barely visible. A phone may not scan it; the typed key still works. Now the squares are the photos' black ink, which no card recolours, so the code is black on white in both modes.
45. **Fixed (your call): "Download my data" lists a map in the bin like any other.** "My map", deleted a few minutes before, is in "mapsYouOwn" with no sign that it's in the bin and goes for good in 30 days. Fixed: a map in the bin now says so in the download, e.g. "Deleted on 1 Jan 2027 and in the bin. It goes for good on 31 Jan 2027, unless you restore it from Your maps before then." Trips, photos and shared maps on a binned map say so too.
46. **Fixed (your call): the admin pages' "Two-step sign-in needed" page had no title.** `document.title` is empty, so the tab shows only its address. Now the tab reads "Two-step sign-in needed | My Planet View" (or "Sign in again with your code | My Planet View").
47. **Fixed (your call): Tab left the share box.** After its last control ("Slideshows"), Tab goes out through the map page's 25 controls behind it before coming back in. 19 of the box's 38 controls are in its folded-up sections ("Put it on your website", "Slideshows"), and `useModalA11y.js` counts them, so its last one is a hidden "Delete Europe highlights" that never takes focus and Tab is never sent back to the top. Other boxes with folded-up parts may do the same. Now every box skips the controls in its folded-up parts when working out its first and last, so Tab goes from the last control you can see back to the top, and Shift+Tab the other way.
48. **Not seen again: the tab froze for about 45 seconds after a slideshow.** After "Play my world" was closed (with the new video in the album) and "Slideshows" pressed, the page stopped answering for the tool's whole 45 seconds, then came back by itself. The computer was at 4% CPU straight after, so it wasn't other work this time. Maybe the same as findings 1 and 34. Tried again on 2 Jan 2027 with the computer quiet (4% CPU): the recap to its advert slide, the album's "Play my world", closed, then "Slideshows": the longest pause was under half a second. Most likely the computer's load.
49. **Fixed (your call): Sam's video uploads were refused by Mux because the Mux account was full.** After you deleted old videos from Mux, Sam's upload went in and plays. What's still worth a look: the server throws away Mux's reason, and nothing tells an admin when Mux refuses every upload, which on the live site would stop all videos quietly. What happened first: As Sam (editor) on Riley's First Class map, Portugal's box showed "3 of 1,000 photos" and "1 of 20 videos", so the plan was right, but two 4-second MP4s both came back "Not added · Mux POST /video/v1/uploads failed (400)". Riley's video half an hour earlier worked. The request to Mux is the same whoever uploads (`streamApi.js` `createDirectUpload`; only the new photo's id changes), so Mux's side is probably refusing, for example a cap on the Mux account's videos. The server throws away Mux's reason, so it's in neither the page nor the error. Check the Mux dashboard, or log Mux's answer. Nothing was left half-made (Portugal still has 3 photos and 1 video). Fixed (the warning): when Mux refuses a video, its reason is kept in the audit log (`mux-refused`), and the admins get an email, "Mux is refusing videos", at most once every 6 hours.
50. **Fixed (your call): the upload box showed Mux's raw error.** The failed videos say "Mux POST /video/v1/uploads failed (400)" to the person uploading. It names the video service and an API path; a plain "That video couldn't be uploaded. Please try again later." would read better. Now a failed upload shows in the site's red error box with "That video couldn't be uploaded. Please try again later."; Mux's words go to the server's log only.
51. **Fixed (your call): the gift page's "Thank you…" was navy on navy.** The notices under a page's title were a bare `ticket-edge bg-paper-cream`, which the atlas look turns navy while the words keep the page's navy ink. They're now `components/common/PageNote.jsx`, the atlas card in the atlas look (its own cream ink), with an optional gold icon on the left: the gift's thanks has a thumbs up. The same fix went on the shop's "isn't taking orders yet", a product's and the gift page's "No payment was taken.", an order's thanks, the admin shop's "closed" and the import page's note. Unit test `tests/unit/components/common/PageNote.test.jsx`; no e2e, as the e2e tests have no signed-in pages.
52. **Local set-up: the first two gifts never arrived.** After paying, `/gifts?bought=1` says the gift shows "once the payment's through", but "Your gifts" stayed "None yet" and `GET /api/gifts` is empty. Gifts are made only by Stripe's webhook (`handleGiftCheckout`), and the Stripe CLI's `stripe listen` wasn't running, so the webhook never reached the local server. Not a site bug.
53. **Fixed (your call): the error box could hardly be seen.** "No response from the server. Please try again." on the gifts page was the navy set's pale red on a see-through wash, so pale red on the cream page. `InlineAlert` now draws `alert-danger`, `alert-good` or `alert-info` (`index.css`): the ink on its wash over the card colour, a small navy card on the cream ground (a cream one in dark mode) with a red edge for problems. Every `InlineAlert` on the site takes it. Tests: `smallPieces.test.jsx` and `AccountPlanSection.test.jsx` check the new classes.
54. **Fixed (your call): a free trial counts as having the plan, so a gift can't be used during one.** Riley, on the First Class trial (nothing paid, ends 31 Jan 2027), gets "You already have that plan or a better one, so keep this gift for someone else." Someone given First Class while trying it would have to cancel the trial or wait for it to end, and may pay first if they forget. The words don't mention the trial either. Fixed: a free trial no longer counts as having the plan. Using a gift during one asks first ("End your free trial?"), ends the trial with Stripe so it's never charged, then gives the gift from now. If Stripe can't be told, the gift isn't used. The agreements now say a free trial doesn’t count (version 1.32.0).
55. **Fixed (your call): nothing said the account was deleted.** After "Delete my account" and Confirm, the site goes to the home page, signed out, with no message; the client has no "your account has been deleted" words anywhere. A line on the home page (or a small page) saying it's done, and what happens to the emails, would reassure. Now the home page says "Your account has been deleted and you’re signed out." at the top of the home page, in a card with a gold tick, once (a reload or a later visit shows none).
56. **Fixed (your call): the Stripe customer stayed after the account went.** The subscription is cancelled, but the Stripe customer (`tester@gmail.com`) is still there. Keeping payment records may be required for the accounts; if so, the privacy policy could say so, and if not, the delete could remove the customer too. Now deleting an account (yourself, an admin, or the deactivated accounts’ clean-up) also deletes its Stripe customer, once its subscriptions have ended. Stripe keeps the invoices, receipts and payments for the accounts; only the customer record (the email and any saved card) goes. The privacy policy now says so.
