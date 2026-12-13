# Map panels: the scroll bar freezes

Investigation started 12 Dec 2026, carried on 13 Dec 2026. Fixed on the dev branch the same night (Tom's choices 1 and 2, below: "The fix").

## The problem

On the map page (live site and the test site), you open a container from the menu (the Country list, a country's ticket, Badges and goals…). Dragging its scroll bar often does nothing for seconds, then the page jumps. It happens in Tom's own Chrome on the laptop. It doesn't seem to happen with the Starry night style.

## The laptop

- Intel UHD Graphics (Gen12), driven by Chrome through ANGLE on D3D11. The screen is 1920 × 1080 at 144 Hz, so an animated page is drawn 144 times a second.
- 16 threads, 64 GB of memory (49.6 GB free on 13 Dec, almost no paging). Plugged in, 95% battery, Windows' Balanced plan.
- Tom's Chrome: 158.0.8127.108, started from the taskbar with no special switches. Its graphics process has not crashed (`--gpu-recent-crash-count=0`), so it isn't stuck drawing in software.
- Extensions: Claude (full access), uBlock Origin Lite (full access), Volume Master (not on the site).

## What was measured

Every number below came from a window that was in front of the screen and drawing. Chrome slows a hidden or minimised window to 1 frame a second, so runs that caught one were thrown away and done again.

| # | Where | What | Result |
| --- | --- | --- | --- |
| 1 | Claude's Chrome extension tab | panels opened, frames counted | **Thrown away**: its window was minimised (1 frame a second), so the first "animated sea" finding was wrong. |
| 2 | Mock mode, Playwright's Chromium 149, 1920 wide | 4 panels and 4 tickets, wheel and scroll bar | Panels open in under 0.1 s, scrolls land in 15–50 ms. The animated sea adds 0.08–0.43 s of stutter (0–0.2 s with it still or on Starry). |
| 3 | Live site, Chromium 149, a clean profile, Tom's map | 12 panels and tickets | 144 frames a second at rest, sea on or paused. Panels open in 18–38 ms, tickets in 3–6 ms, no long tasks, scrolls land in 17–53 ms. Background API refreshes take 0.4–1.2 s (`travel-copies` 1,240 ms, `moments` 1,081 ms, `/api/maps` 1,030 ms) but block nothing. |
| 4 | Tom's Chrome, console snippet, DevTools open | 20 s of normal use, twice | 98 and 87 frames a second, 2.3 s and 4.0 s frozen. Slow frames of 140–290 ms ran none of the site's scripts or any extension's. Presses ignored for 2–4 s at times. |
| 5 | Installed Chrome 158, fresh profile | scroll bar pressed and nudged every 0.4 s on 5 tickets and 3 panels | 144 frames a second at rest. Worst stall 118 ms, scrolls land in 3–55 ms. `chrome://gpu`: all hardware accelerated, Skia Graphite off. |
| 6 | The same with `--force-renderer-accessibility` | as 5 | Just as smooth, so Chrome's accessibility mode isn't the cause. |
| 7 | Tom's Chrome, console snippet, DevTools **closed** | 30 s of normal use | 28 frames a second, 22.8 s of 30 frozen. Long tasks of **11.5 s, 9.2 s, 1.4 s** began 90–170 ms after a press on a scroll bar. None ran a script. |
| 8 | Installed Chrome 158, fresh profile | long, continuous drags by hand's pace: a 4 s drag (250 moves), a hold then a slow drag, holding the track, the wheel; on Russia, China, the Country list, Badges and goals, Life's One Shots | **No stall at all**: no long task, 95–142 frames a second, every move handled in 62 ms or less, up to 1,736 scroll events a drag. |
| 9 | Tom's Chrome, DevTools Performance recording (`Downloads/Trace-20261213T204940.json.gz`, 19.5 s, screenshots on) | dragging the Country list | See below. |
| 10 | Tom's Chrome, left on the map in front, nobody touching it | Windows' graphics counters, 5 samples over 10 s | Chrome's graphics process uses **84–86% of the graphics chip** (all programs together 88–90%). |

### What Tom's recording (9) shows

- The page's own main thread was busy only 15% of the time. Its long tasks are all **Commit** (460, 206, 205, 131, 119 ms): the page handing a frame to the compositor and having to wait, because the compositor is waiting on the graphics process.
- Chrome's graphics process main thread (`CrGpuMain`) was busy **69%** of the recording (13.4 s of 19.5 s), and at **100% for whole seconds**. Its busy share per second: 88 99 100 100 100 52 64 22 55 44 82 100 30 95 98 68 38 60 39 7.
- Of that, drawing the map's own pixels was only 1.7 s (another renderer 0.1 s). The other ~11.6 s was putting the whole window on the screen, frame after frame.
- For comparison, my fresh Chrome's recording (5, the Russia ticket, 8.4 s) had `CrGpuMain` busy 43%: 1.0 s drawing, 2.0 s putting frames on the screen.

## The first reading (before the repeated tests)

The freeze is the graphics chip running out of room, not the site's scripts:

1. With the map in front, Tom's Chrome keeps the graphics chip about 85% busy even when nothing is happening (10).
2. Scrolling a panel needs more drawing on top of that. Frames queue up, and the page waits on them (the "Commit" tasks).
3. My test windows never shared the chip with Tom's Chrome: in front, they covered it, and Chrome stops drawing a covered window. That's why they were always smooth.

The repeated tests below confirm 1 and 3 and refine 2. The freeze isn't simply the chip at 100%: it comes when something else is putting new frames on the screen at the same time (see "Conclusions").

## Repeated tests (13 Dec 2026)

**How.** A test runner drives a fresh copy of each browser: Chrome 158 and Edge 159 (installed), Firefox 162 (installed, through WebDriver BiDi). Its window is maximised and kept on top, so it's always drawn, and it covers Tom's Chrome, which then stops drawing. Every test ran 3 times, interleaved. A sampler logged Windows' graphics counters (`GPU Engine 3D` utilisation per process) every second. "Stalled" is the time lost in frames over 60 ms. The live site is Tom's map, through a copied sign-in. Mock mode is the site with no server: the demo map and React's development build. A run caught with its window hidden (a 1-second frame) isn't counted.

### What the numbers say

1. **The animated sea is what keeps the graphics chip busy when nothing is happening.** Map at rest:
   - Chrome: 37–46% (live and mock);
   - Edge: 37–45%;
   - Firefox: **95–99%**;
   - sea paused or Starry night: **0%** in all three (Firefox 0–2%).
2. **The cost is the browser's own price for a full-screen fade, 144 times a second.** A plain page with only one full-screen layer fading in and out, no site code, costs Chrome 21–22%, Edge 21% and Firefox 77–98%; a still page costs 0%. On the map it's about 40% in Chrome because every frame of the fade redraws the map's layers too.
3. **Scrolling a panel adds to that.** Dragging the Country list's scroll bar in Chrome takes 60–86% (live) or 71–73% (mock) with the sea, and 24–36% with it paused or on Starry. Russia's ticket: 38–57% with the sea, 4–11% without.
4. **A browser alone never froze.** Every Chrome, Edge and Firefox run on its own had 0 ms stalled. Loaded further with see-through animated layers added inside the page (the dose test), Chrome halved its frame rate (72 frames a second, 70–91% of the chip while dragging) but still never stalled.
5. **Sharing the chip with a second window drawing the map is what freezes it.** In the rounds where Tom's Chrome was still drawing the map beside the test window, a 4-second drag of the Country list's scroll bar took **22.4 s** (19 frames a second, frames up to 188 ms). Russia's ticket stalled 0.5–1.7 s, and in the smaller window the Country list stalled 1.2 s. In the rounds where Tom's Chrome had stopped drawing (Tom had switched tab and minimised it): no stall.
6. **Window size barely matters.** At 1280 × 800 the map at rest takes 36–39%, as at full screen: the cost is drawing a new frame 144 times a second, not the number of pixels.
7. **Tom's own Chrome takes about 85% at rest on the same page, double a fresh Chrome's ~40%.** On its own that's already near full. Why it's double is the open question for the follow-up tests below.

The full table is in "All repeated results" at the end.

## Follow-up tests (13 Dec 2026)

### Chrome's experiments switch on Skia Graphite, which doubles the sea's cost

The test tool starts Chrome with Google's experiment settings ("field trials") switched off. Run with them on (a fresh profile that fetched them first), `chrome://gpu` changed from **"Skia Graphite: Disabled"** to **"Skia Graphite: Enabled"**: Chrome's new drawing engine, which Google is rolling out through those experiments. Same mock page, 3 runs each:

| Test | What | Sea | Runs | Frames/s | Stalled ms | Worst frame ms | Graphics chip % (this browser) | Your Chrome % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chrome-mock-ab | map at rest | animated | 3 | 144 | 0 | 7–14 | 45–46 | 0 |
| chrome-mock-ab | Country list open | animated | 3 | 144 | 0 | 7–8 | 58–60 | 0 |
| chrome-mock-ab | drag Country list bar | animated | 3 | 142 | 0 | 14 | 72–74 | 0 |
| chrome-mock-ab-trials | map at rest | animated | 3 | 120–124 | 0 | 14–21 | 97–98 | 0 |
| chrome-mock-ab-trials | Country list open | animated | 3 | 109 | 0 | 28–35 | 99 | 0 |
| chrome-mock-ab-trials | drag Country list bar | animated | 3 | 67–68 | 0 | 49–56 | 99–100 | 0 |
| chrome-mock-ab-devtools | map at rest | animated | 3 | 144 | 0 | 8–14 | 35–36 | 0 |
| chrome-mock-ab-devtools | Country list open | animated | 3 | 144 | 0 | 7–8 | 44–45 | 0 |
| chrome-mock-ab-devtools | drag Country list bar | animated | 3 | 143 | 0 | 14 | 59 | 0 |
| chrome-mock-ab-trials-devtools | map at rest | animated | 3 | 144 | 0 | 7–8 | 76–77 | 0 |
| chrome-mock-ab-trials-devtools | Country list open | animated | 3 | 144 | 0 | 7 | 92 | 0 |
| chrome-mock-ab-trials-devtools | drag Country list bar | animated | 3 | 93–94 | 0 | 28–56 | 98 | 0 |

- With Graphite on, the map at rest takes **97–98%** of the graphics chip, against 45–46% without, and Chrome can no longer keep up with the screen (120–124 frames a second at rest, 67–68 while dragging).
- With DevTools docked, the map's area is narrower, so the cost is a little lower (Graphite on: 76–77% at rest). DevTools isn't a cause.
- Tom's Chrome sat at 84–86% at rest on the live map, which fits Graphite being on there too. To confirm, look for the "Skia Graphite" line in `chrome://gpu` in Tom's Chrome.

### A second window drawing the animated map freezes the scrolling one

Two fresh test Chromes side by side, each half the screen. The left one is tested on the live map; the right one shows the mock map with the sea animated (`pair-map`, 2 rounds, 6 runs each) or a still blue page (`pair-still`, the control, 3 runs each):

| Test | What | Sea | Runs | Frames/s | Stalled ms | Worst frame ms | Graphics chip % (this browser) | Your Chrome % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pair-map | map at rest | animated | 6 | 144 | 0 | 8–21 | 24–26 | 0 |
| pair-map | drag Country list bar | animated | 6 | 22–54 | 0–19172 | 55–111 | 20–27 | 0 |
| pair-map | drag Russia bar | animated | 6 | 71–77 | 931–2466 | 77–118 | 20–21 | 0 |
| pair-map | map at rest | paused | 6 | 139–144 | 0 | 8–14 | 0 | 0 |
| pair-map | drag Country list bar | paused | 6 | 59–142 | 0 | 21–55 | 20–40 | 0 |
| pair-map | drag Russia bar | paused | 6 | 69–137 | 0–1653 | 21–104 | 11–17 | 0 |
| pair-still | map at rest | animated | 3 | 144 | 0 | 7–8 | 27–29 | 0 |
| pair-still | drag Country list bar | animated | 3 | 83–141 | 0 | 21–28 | 52–74 | 0 |
| pair-still | drag Russia bar | animated | 3 | 132–133 | 0 | 28–35 | 31–37 | 0 |
| pair-still | map at rest | paused | 3 | 144 | 0 | 7–8 | 0 | 0 |
| pair-still | drag Country list bar | paused | 3 | 143–144 | 0 | 14 | 36–40 | 0 |
| pair-still | drag Russia bar | paused | 3 | 142–143 | 0 | 21–28 | 12–20 | 0 |

- With the other window's sea animated, dragging the Country list's scroll bar crawled in every round: once for **19.2 s** (a 4-second drag, 22 frames a second), otherwise at 22–54 frames a second. Russia's ticket stalled **0.9–2.5 s every time**. Pausing the sea in the scrolled window alone doesn't save it (Russia still stalled up to 1.7 s).
- With the other window still: **no stall in any of the 18 runs**.
- The whole chip read only 47–60% busy during the frozen drags, against 55–76% in the smooth control drags. So it isn't simply the chip at 100%. Two windows both putting a new frame on the screen 144 times a second fight over the chip, and the scrolled window's frames are what lose.
- The first rounds of the earlier "shared" and "small window" tests, with Tom's own Chrome drawing the map beside the test window, froze the same way (22.4 s, 1.2 s).

### Firefox: the redo

The Russia ticket and track tests, which the first Firefox pass couldn't run (the test script's fault), 3 runs in each look:

| Test | What | Sea | Runs | Frames/s | Stalled ms | Worst frame ms | Graphics chip % (this browser) | Your Chrome % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| firefox-mock-redo2 | drag Russia bar | animated | 3 | 80–90 | 0 | 35–49 | 87–88 | 0 |
| firefox-mock-redo2 | hold Country list track | animated | 3 | 139 | 0 | 35–49 | 86–87 | 0 |
| firefox-mock-redo2 | drag Russia bar | paused | 3 | 144 | 0 | 9–17 | 2 | 0 |
| firefox-mock-redo2 | hold Country list track | paused | 3 | 144 | 0 | 10–21 | 0–2 | 0 |
| firefox-mock-redo2 | drag Russia bar | starry | 3 | 144 | 0 | 7–10 | 3–4 | 0 |
| firefox-mock-redo2 | hold Country list track | starry | 3 | 144 | 0 | 9–10 | 0–3 | 0 |

Firefox never stalled on its own. With the sea animated it used 86–88% of the chip even for these, and 2–4% with the sea paused or on Starry.

## Conclusions

What every run agrees on (each test at least 3 times, in 3 browsers):

1. **The animated sea is the only thing on the map that keeps the graphics chip busy when nothing is happening.** Paused, or on Starry night, the map at rest costs 0% in every browser. Animated, it costs 37–46% in Chrome and Edge, 95–99% in Firefox, and **97–98% in Chrome with Graphite**, which Chrome's experiments switch on.
2. **That's the browsers' own price for a full-screen fade, 144 times a second, on this Intel graphics chip**, not something wrong in the site's code: a plain test page with one fading layer costs Chrome 21%, Firefox 77–98%.
3. **A browser alone, even near 100%, doesn't freeze**: it drops its frame rate instead (Graphite: 67 frames a second while dragging).
4. **The multi-second freezes come when something else is putting new frames on the screen at the same time**, such as another window with the animated map. They happen every time then, and never when that other window is still.
5. In Tom's Chrome, the recording showed the graphics process main thread at 100% for whole seconds, and the page stuck waiting on it ("Commit"). That's the same mechanism. With Graphite, Tom's Chrome is near full on the sea alone, so it needs much less from anything else to tip over.

Still open:

- Whether Tom's Chrome has Graphite on (`chrome://gpu`, the "Skia Graphite" line).
- What else was drawing in Tom's own runs that froze for 9–11 s. It could be another Chrome tab or window on screen, a video, or another program.
- Whether the freezes are gone on the live site once the fix is deployed (Tom's own Chrome, the same panels).

## The fix (13 Dec 2026)

Tom's choice of the three options: "do 1 and 2. for 2 only do it if any of the menus are open that come from the menu bar. not little things like popups or badge achieved modals or progress menus that are open in the top left". The third, the still sea as the default, wasn't taken.

1. **The sea changes in steps.** Its fade keeps the same curve and colours, but each part of the 30-second cycle is a staircase (CSS `linear()`) that moves the colour two levels (of 255) at a time, too little to see: 147 changes a cycle, about 5 a second, instead of a new frame 144 times a second. The keyframes are written by `client/scripts/generate-sea-steps.mjs` (`src/utils/map/seaSteps.js`), checked by `prebuild`. A browser without `linear()` fades smoothly, as before.
2. **The sea stands still while a menu from the menu bar is open**: the toolbar's panels (and the phone Menu's, the same ones), the panels opened from inside them (unplaced photos, capitals, strings, trips, the upload panel) and the share dialog. Not for a country's ticket, a pin, the photo viewer, a slideshow, the tips, the celebration, the badge news or the notes in the top left (`src/utils/map/seaPause.js`). It carries on from where it stopped when the menu closes.

Tests: unit tests (`seaSteps`, `seaPause`, the stylesheet, `MapBackground`, `MapExperience`) and an end-to-end test without reduced motion (`tests/e2e-app/animatedSea.spec.js`: the browser's own animations are staircases, at most 37 colours in the first 12 seconds, paused under the country list, Settings and the share dialog, running under Brazil's ticket).

### Which kind of steps: a plain page (3 runs each, 1 in Firefox)

The sea's two layers alone, full screen, 30 seconds each (a whole cycle), the graphics chip's use by the test browser:

| The sea | Chrome | Chrome with its experiments | Firefox |
| --- | --- | --- | --- |
| Smooth, as it was | 21–24% | 22–23% | 98% |
| CSS staircase (the one built) | 0.8% | 0.7–0.8% | 9.6% |
| CSS `steps()` (even steps, no ease) | 0.8% | 0.8–0.9% | 9.7% |
| Steps by a timer in script | 1.0–1.2% | 1.0–1.1% | 9.0% |
| Paused | 0% | 0% | 5% |

The browsers draw nothing between steps, so a CSS staircase does as well as a timer, with no script. Chrome's experiments only doubled the sea's cost on the map page, not here. The staircase run in Chrome with its experiments had one 0.5–0.6 s gap between frames in 2 of its 3 runs (none in plain Chrome, none in the other kinds); a lint run here may have caused it, and the map page showed nothing like it. Firefox was closed after its first run.

### The map page after the fix (mock mode, 1 run each, Tom's wish)

The test browser's share of the graphics chip, before (this morning, 3 runs each) and after:

| | Chrome | Chrome with its experiments | Edge | Firefox |
| --- | --- | --- | --- | --- |
| Map at rest | 37–46% → **2.5%** | 97–98% → **3.1%** | 37–45% → **1.8%** | 95–99% → **13.6%** |
| Country list open | 54–60% → **0.4%** | 98.6% → **0%** | 53–57% → **0%** | 99% → **0.7%** |
| Dragging the country list's scroll bar | 71–74% → **22.9%** | 99–100% → **27.3%** | 69–70% → **21.5%** | 99% → **12.5%** |
| Dragging Russia's ticket's scroll bar | 57% → **7.6%** | — → **9.6%** | 55–58% → **7.7%** | 86–88% → **10.2%** |

Frames a second while dragging the country list: Chrome with its experiments 67 → 142, Firefox 84–97 → 144; Russia's ticket in Firefox 80–90 → 144. No gaps between frames over 63 ms in any run.

**Two windows side by side** (the test that froze before; both on the mock site, 1 run each), the scrolled window's frames and the whole chip:

| Both windows' sea | At rest | Country list drag | Russia's ticket drag |
| --- | --- | --- | --- |
| New | chip 4.5% | 73 fps, no stall, chip 65% | 133 fps, no stall, chip 17% |
| Old (put back in the page for this test) | chip 54% | 68 fps, one 69 ms stall, chip 78% | 115 fps, no stall, chip 56% |

On the mock site the old sea didn't freeze for seconds as it did with the live site in the scrolled window (this morning: 0.9–2.5 s on Russia's ticket in every run), so this pair shows the load taken off the chip, not a freeze fixed. The live site will show that once this is deployed.

## The data and tools

In `scroll-freeze/` beside this report:

- `campaign-results.jsonl`: every run, one line each;
- `gpu-samples.jsonl`: the graphics chip's use per process, every second, 21:03–22:58 local time (13:03–14:58 UTC);
- `drag-results.json`: the long-drag runs of (8);
- `seasteps-results.jsonl` and `after-results.jsonl`: the plain-page comparison and the map page after the fix (13 Dec 2026, the night);
- `tools/`: the scripts that made them (`campaign4.mjs` has every plan, `seaSteps.mjs`, `loadWindow2.mjs` with the old sea, `runSteps.sh`, `runAfter.sh`). Their folder paths are the session's scratch folder, so change `OUT` before running them again.

Tom's DevTools recording stays in Tom's Downloads folder (`Trace-20261213T204940.json.gz`, 18 MB). The scripts used Tom's live sign-in through a copied Chrome profile, deleted at the end.

## Side findings

- The console's CSP error on the live site comes from Netlify's own script `/.netlify/scripts/hud?variant=public`, which makes an `about:srcdoc` frame with an inline script that the site's CSP blocks. It isn't the site's code; Netlify's settings can turn it off.
- `*.r2.dev` is blocked by the ISP over IPv4, so pictures from it fail without the VPN (see the r2.dev note in memory). That doesn't affect scrolling.

## All repeated results

Each cell is the range over the repeats. "This browser" is the test browser's own share of the graphics chip; "Your Chrome" is Tom's running Chrome at the same moment. `+N not counted`: runs that failed or caught their window hidden.

| Test | What | Sea | Runs | Frames/s | Stalled ms | Worst frame ms | Graphics chip % (this browser) | Your Chrome % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chrome-live-main | map at rest | animated | 3 | 143–144 | 0 | 7–28 | 37–45 | 0 |
| chrome-live-main | Country list open | animated | 3 | 144 | 0 | 7–8 | 35–37 | 0 |
| chrome-live-main | drag Country list bar | animated | 3 | 87–136 | 0 | 21–28 | 60–86 | 0 |
| chrome-live-main | drag Russia bar | animated | 3 | 133–136 | 0 | 21–28 | 38–40 | 0 |
| chrome-live-main | hold Country list track | animated | 3 | 140 | 0 | 14–21 | 35–36 | 0 |
| chrome-live-main | wheel Country list | animated | 3 | 138–140 | 0 | 14–28 | 44–48 | 0 |
| chrome-live-main | map at rest | paused | 3 | 143–144 | 0 | 8–42 | 0 | 0 |
| chrome-live-main | Country list open | paused | 3 | 144 | 0 | 7–15 | 0 | 0 |
| chrome-live-main | drag Country list bar | paused | 3 | 142 | 0 | 14–21 | 33–36 | 0 |
| chrome-live-main | drag Russia bar | paused | 3 | 141–142 | 0 | 21–28 | 6–10 | 0 |
| chrome-live-main | hold Country list track | paused | 3 | 140–141 | 0 | 14–21 | 0–5 | 0 |
| chrome-live-main | wheel Country list | paused | 3 | 141–143 | 0 | 14–21 | 10–14 | 0 |
| chrome-live-shared | map at rest | animated | 3 | 68–144 | 0 | 9–32 | 12–27 | 0–81 |
| chrome-live-shared | drag Country list bar | animated | 3 | 19–59 | 0–22377 | 50–188 | 18–28 | 0–40 |
| chrome-live-shared | drag Russia bar | animated | 3 | 75–77 | 469–1747 | 91–104 | 20–22 | 2–15 |
| chrome-live-shared | map at rest | paused | 3 | 141–142 | 0 | 14 | 0 | 0–15 |
| chrome-live-shared | drag Country list bar | paused | 3 | 67–81 | 0 | 48–56 | 22 | 0–8 |
| chrome-live-shared | drag Russia bar | paused | 3 | 70–94 | 63–313 | 63 | 12–19 | 0–12 |
| chrome-live-dose +0 layers | map at rest | animated | 2 (+1 not counted) | 143–144 | 0 | 7–42 | 43–45 | 0 |
| chrome-live-dose +0 layers | drag Country list bar | animated | 3 | 77–88 | 0 | 28–49 | 78–86 | 0 |
| chrome-live-dose +3 layers | map at rest | animated | 3 | 144 | 0 | 8–14 | 71–72 | 0 |
| chrome-live-dose +3 layers | drag Country list bar | animated | 3 | 112–114 | 0 | 14–21 | 83–84 | 0 |
| chrome-live-dose +6 layers | map at rest | animated | 2 (+1 not counted) | 73–74 | 0 | 21 | 49–50 | 0 |
| chrome-live-dose +6 layers | drag Country list bar | animated | 3 | 72 | 0 | 21–42 | 71–74 | 0 |
| chrome-live-dose +12 layers | map at rest | animated | 3 | 69–72 | 0–146 | 16–76 | 72–74 | 0–2 |
| chrome-live-dose +12 layers | drag Country list bar | animated | 3 | 62–68 | 0 | 21–42 | 90–91 | 0 |
| chrome-live-small | map at rest | animated | 2 (+1 not counted) | 138 | 0 | 42–56 | 36–39 | 1–2 |
| chrome-live-small | drag Country list bar | animated | 3 | 60–135 | 0–1230 | 21–264 | 60–64 | 0–20 |
| chrome-live-small | drag Russia bar | animated | 3 | 112–136 | 0–181 | 28–111 | 28–40 | 0–29 |
| chrome-live-small | map at rest | paused | 3 | 144 | 0 | 8–16 | 0 | 0 |
| chrome-live-small | drag Country list bar | paused | 3 | 142 | 0 | 14–21 | 30–38 | 0 |
| chrome-live-small | drag Russia bar | paused | 3 | 137–141 | 0 | 21–28 | 5–6 | 0 |
| chrome-mock-main | map at rest | animated | 3 | 144 | 0 | 7–13 | 37–46 | 0 |
| chrome-mock-main | Country list open | animated | 3 | 144 | 0 | 7 | 54–59 | 0 |
| chrome-mock-main | drag Country list bar | animated | 3 | 136–142 | 0 | 21–56 | 71–73 | 0 |
| chrome-mock-main | drag Russia bar | animated | 3 | 143–144 | 0 | 14–21 | 57 | 0 |
| chrome-mock-main | hold Country list track | animated | 3 | 141 | 0 | 14 | 54 | 0 |
| chrome-mock-main | wheel Country list | animated | 3 | 143 | 0 | 14 | 60–61 | 0 |
| chrome-mock-main | map at rest | paused | 3 | 144 | 0 | 7–28 | 0 | 0 |
| chrome-mock-main | Country list open | paused | 3 | 143–144 | 0 | 7–42 | 0 | 0 |
| chrome-mock-main | drag Country list bar | paused | 3 | 144 | 0 | 7–14 | 24–29 | 0 |
| chrome-mock-main | drag Russia bar | paused | 3 | 144 | 0 | 7–14 | 4–6 | 0 |
| chrome-mock-main | hold Country list track | paused | 3 | 143 | 0 | 14 | 0–8 | 0 |
| chrome-mock-main | wheel Country list | paused | 3 | 144 | 0 | 7 | 9–11 | 0 |
| chrome-mock-main | map at rest | starry | 3 | 144 | 0 | 7 | 0 | 0 |
| chrome-mock-main | Country list open | starry | 3 | 144 | 0 | 7–14 | 0 | 0 |
| chrome-mock-main | drag Country list bar | starry | 3 | 80–142 | 0 | 14–35 | 34–57 | 0 |
| chrome-mock-main | drag Russia bar | starry | 3 | 141–143 | 0 | 14–21 | 7–11 | 0 |
| chrome-mock-main | hold Country list track | starry | 3 | 140–141 | 0 | 14–21 | 0–6 | 0 |
| chrome-mock-main | wheel Country list | starry | 3 | 142–144 | 0 | 7–14 | 9–12 | 0 |
| msedge-mock-main | map at rest | animated | 3 | 143–144 | 0 | 7–28 | 37–45 | 0 |
| msedge-mock-main | Country list open | animated | 3 | 144 | 0 | 7–8 | 53–57 | 0 |
| msedge-mock-main | drag Country list bar | animated | 3 | 134–141 | 0 | 14–28 | 69–70 | 0 |
| msedge-mock-main | drag Russia bar | animated | 3 | 143–144 | 0 | 14–28 | 55–58 | 0 |
| msedge-mock-main | hold Country list track | animated | 3 | 141 | 0 | 21 | 52–54 | 0 |
| msedge-mock-main | wheel Country list | animated | 3 | 143 | 0 | 14 | 61–62 | 0 |
| msedge-mock-main | map at rest | paused | 3 | 144 | 0 | 7–8 | 0 | 0 |
| msedge-mock-main | Country list open | paused | 3 | 144 | 0 | 7–14 | 0 | 0 |
| msedge-mock-main | drag Country list bar | paused | 3 | 144 | 0 | 8–15 | 27–30 | 0 |
| msedge-mock-main | drag Russia bar | paused | 3 | 144 | 0 | 7–15 | 4–5 | 0 |
| msedge-mock-main | hold Country list track | paused | 3 | 142–143 | 0 | 14 | 0–5 | 0 |
| msedge-mock-main | wheel Country list | paused | 3 | 144 | 0 | 7–14 | 9–11 | 0 |
| msedge-mock-main | map at rest | starry | 3 | 144 | 0 | 8 | 0 | 0 |
| msedge-mock-main | Country list open | starry | 3 | 144 | 0 | 8–15 | 0 | 0 |
| msedge-mock-main | drag Country list bar | starry | 3 | 112–142 | 0 | 14–35 | 33–63 | 0 |
| msedge-mock-main | drag Russia bar | starry | 3 | 144 | 0 | 14 | 9–10 | 0 |
| msedge-mock-main | hold Country list track | starry | 3 | 141 | 0 | 14 | 1 | 0 |
| msedge-mock-main | wheel Country list | starry | 3 | 144 | 0 | 8–14 | 13–14 | 0 |
| firefox-mock-main | map at rest | animated | 3 | 144 | 0 | 7–14 | 95–99 | 0 |
| firefox-mock-main | Country list open | animated | 3 | 144 | 0 | 7 | 99 | 0 |
| firefox-mock-main | drag Country list bar | animated | 3 | 84–97 | 0 | 35 | 99 | 0 |
| firefox-mock-main | drag Russia bar | animated | 0 (+3 not counted) | – | – | – | – | – |
| firefox-mock-main | hold Country list track | animated | 0 (+3 not counted) | – | – | – | – | – |
| firefox-mock-main | wheel Country list | animated | 3 | 131–135 | 0 | 28–35 | 98–99 | 0 |
| firefox-mock-main | map at rest | paused | 3 | 144 | 0 | 7 | 0–2 | 0 |
| firefox-mock-main | Country list open | paused | 3 | 144 | 0 | 7 | 1 | 0 |
| firefox-mock-main | drag Country list bar | paused | 3 | 144 | 0 | 7 | 11–12 | 0 |
| firefox-mock-main | drag Russia bar | paused | 0 (+3 not counted) | – | – | – | – | – |
| firefox-mock-main | hold Country list track | paused | 0 (+3 not counted) | – | – | – | – | – |
| firefox-mock-main | wheel Country list | paused | 3 | 144 | 0 | 7–10 | 3–4 | 0 |
| firefox-mock-main | map at rest | starry | 3 | 144 | 0 | 7 | 0 | 0 |
| firefox-mock-main | Country list open | starry | 3 | 144 | 0 | 7 | 1 | 0 |
| firefox-mock-main | drag Country list bar | starry | 3 | 144 | 0 | 7 | 12–13 | 0 |
| firefox-mock-main | drag Russia bar | starry | 0 (+3 not counted) | – | – | – | – | – |
| firefox-mock-main | hold Country list track | starry | 0 (+3 not counted) | – | – | – | – | – |
| firefox-mock-main | wheel Country list | starry | 3 | 144 | 0 | 7 | 3–4 | 0 |
| chrome-mock-controls | control:still | - | 3 | 144 | 0 | 8–14 | 0 | 0 |
| chrome-mock-controls | control:seaLayers | - | 3 | 144 | 0 | 7–8 | 21–23 | 0 |
| chrome-mock-controls | control:oneLayer | - | 3 | 144 | 0 | 7 | 21–22 | 0 |
| msedge-mock-controls | control:still | - | 3 | 144 | 0 | 7–8 | 0 | 0 |
| msedge-mock-controls | control:seaLayers | - | 3 | 144 | 0 | 7 | 21 | 0 |
| msedge-mock-controls | control:oneLayer | - | 3 | 144 | 0 | 7 | 21 | 0 |
| firefox-mock-controls | control:still | - | 3 | 144 | 0 | 7–14 | 0–6 | 0 |
| firefox-mock-controls | control:seaLayers | - | 3 | 144 | 0 | 7 | 76–99 | 0 |
| firefox-mock-controls | control:oneLayer | - | 3 | 144 | 0 | 7 | 77–98 | 0 |
| chrome-mock-ab | map at rest | animated | 3 | 144 | 0 | 7–14 | 45–46 | 0 |
| chrome-mock-ab | Country list open | animated | 3 | 144 | 0 | 7–8 | 58–60 | 0 |
| chrome-mock-ab | drag Country list bar | animated | 3 | 142 | 0 | 14 | 72–74 | 0 |
| chrome-mock-ab-trials | map at rest | animated | 3 | 120–124 | 0 | 14–21 | 97–98 | 0 |
| chrome-mock-ab-trials | Country list open | animated | 3 | 109 | 0 | 28–35 | 99 | 0 |
| chrome-mock-ab-trials | drag Country list bar | animated | 3 | 67–68 | 0 | 49–56 | 99–100 | 0 |
| chrome-mock-ab-devtools | map at rest | animated | 3 | 144 | 0 | 8–14 | 35–36 | 0 |
| chrome-mock-ab-devtools | Country list open | animated | 3 | 144 | 0 | 7–8 | 44–45 | 0 |
| chrome-mock-ab-devtools | drag Country list bar | animated | 3 | 143 | 0 | 14 | 59 | 0 |
| chrome-mock-ab-trials-devtools | map at rest | animated | 3 | 144 | 0 | 7–8 | 76–77 | 0 |
| chrome-mock-ab-trials-devtools | Country list open | animated | 3 | 144 | 0 | 7 | 92 | 0 |
| chrome-mock-ab-trials-devtools | drag Country list bar | animated | 3 | 93–94 | 0 | 28–56 | 98 | 0 |
| pair-map | map at rest | animated | 6 | 144 | 0 | 8–21 | 24–26 | 0 |
| pair-map | drag Country list bar | animated | 6 | 22–54 | 0–19172 | 55–111 | 20–27 | 0 |
| pair-map | drag Russia bar | animated | 6 | 71–77 | 931–2466 | 77–118 | 20–21 | 0 |
| pair-map | map at rest | paused | 6 | 139–144 | 0 | 8–14 | 0 | 0 |
| pair-map | drag Country list bar | paused | 6 | 59–142 | 0 | 21–55 | 20–40 | 0 |
| pair-map | drag Russia bar | paused | 6 | 69–137 | 0–1653 | 21–104 | 11–17 | 0 |
| firefox-mock-redo2 | drag Russia bar | animated | 3 | 80–90 | 0 | 35–49 | 87–88 | 0 |
| firefox-mock-redo2 | hold Country list track | animated | 3 | 139 | 0 | 35–49 | 86–87 | 0 |
| firefox-mock-redo2 | drag Russia bar | paused | 3 | 144 | 0 | 9–17 | 2 | 0 |
| firefox-mock-redo2 | hold Country list track | paused | 3 | 144 | 0 | 10–21 | 0–2 | 0 |
| firefox-mock-redo2 | drag Russia bar | starry | 3 | 144 | 0 | 7–10 | 3–4 | 0 |
| firefox-mock-redo2 | hold Country list track | starry | 3 | 144 | 0 | 9–10 | 0–3 | 0 |
| pair-still | map at rest | animated | 3 | 144 | 0 | 7–8 | 27–29 | 0 |
| pair-still | drag Country list bar | animated | 3 | 83–141 | 0 | 21–28 | 52–74 | 0 |
| pair-still | drag Russia bar | animated | 3 | 132–133 | 0 | 28–35 | 31–37 | 0 |
| pair-still | map at rest | paused | 3 | 144 | 0 | 7–8 | 0 | 0 |
| pair-still | drag Country list bar | paused | 3 | 143–144 | 0 | 14 | 36–40 | 0 |
| pair-still | drag Russia bar | paused | 3 | 142–143 | 0 | 21–28 | 12–20 | 0 |
