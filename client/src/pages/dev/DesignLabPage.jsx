import React, { useState } from 'react';
import { Link } from 'react-router-dom';
// Constants
import { DEV_DESIGN_LAB_PAGE_URL, MAP_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { ACTION_DESIGNS, ALBUM_DESIGNS } from '@/utils/designLab/buttonOptions';
import { LOADER_TYPES } from '@/utils/designLab/loaderOptions';
import { MORE_TAB_DESIGNS, SIDE_TAB_DESIGNS, TAB_SAMPLE_SETS, TAB_TYPES } from '@/utils/designLab/tabOptions';
import { CARD_OPTIONS } from '@/components/bucketList/cardOptions/cardOptionList';
import { CTA_LOOKS, CTA_TYPES } from '@/utils/designLab/ctaOptions';
import { SIGN_UP_LOOKS } from '@/utils/designLab/signUpOptions';
import { BAR_NAME_LOOKS } from '@/utils/designLab/barNameOptions';
import { SHARE_DIALOG_DESIGNS } from '@/utils/designLab/shareDialogOptions';
import { SHARE_LINK_DESIGNS } from '@/utils/designLab/shareLinkOptions';
import { CHAPTER_DESIGNS } from '@/utils/designLab/chapterOptions';
import { PHOTO_LIST_DESIGNS } from '@/utils/designLab/photoListOptions';
import { FAQ_PANEL_DESIGNS } from '@/utils/designLab/faqPanelOptions';
import { CELEBRATION_TICKET_DESIGNS } from '@/utils/designLab/celebrationOptions';
import { ONE_SHOT_DETAIL_DESIGNS, ONE_SHOT_SAMPLE_KINDS } from '@/utils/designLab/oneShotDetailOptions';
import { WHERE_NEXT_DESIGNS } from '@/utils/designLab/whereNextOptions';
import { FLIGHT_LOG_DESIGNS } from '@/utils/designLab/flightLogOptions';
import { PLAN_TRIP_DESIGNS } from '@/utils/designLab/planTripOptions';
import { YEAR_RECAP_DESIGNS } from '@/utils/designLab/yearRecapOptions';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import SitePage from '@/components/site/SitePage';
import AlbumChoiceSample from '@/components/designLab/AlbumChoiceSample';
import TicketActionSample from '@/components/designLab/TicketActionSample';
import LoaderSample from '@/components/designLab/LoaderSample';
import TabSample from '@/components/designLab/TabSample';
import SideTabsSample from '@/components/designLab/SideTabsSample';
import MoreTabsSample from '@/components/designLab/MoreTabsSample';
import CtaSample from '@/components/designLab/CtaSample';
import SignUpSample from '@/components/designLab/SignUpSample';
import BarNameSample from '@/components/designLab/BarNameSample';
import ShareDialogSample from '@/components/designLab/shareDialog/ShareDialogSample';
import ChapterListSample from '@/components/designLab/ChapterListSample';
import PhotoListSample from '@/components/designLab/PhotoListSample';
import FaqPanelSample from '@/components/designLab/FaqPanelSample';
import CelebrationTicketSample from '@/components/designLab/CelebrationTicketSample';
import OneShotDetailSample from '@/components/designLab/OneShotDetailSample';
import WhereNextSample from '@/components/designLab/WhereNextSample';
import FlightLogSample from '@/components/designLab/FlightLogSample';
import PlanTripSample from '@/components/designLab/PlanTripSample';
import YearRecapSample from '@/components/designLab/YearRecapSample';
import PostcardMakerSample from '@/components/designLab/PostcardMakerSample';
import { POSTCARD_MAKER_DESIGNS } from '@/utils/designLab/postcardMakerOptions';
import AudienceSample from '@/components/designLab/AudienceSample';
import BackToTop from '@/components/designLab/BackToTop';
import {
  ShareLinkChatSample,
  ShareLinkListSample,
  ShareLinkNowSample,
} from '@/components/designLab/shareLink/ShareLinkSamples';
import AppLink from '@/components/common/AppLink';
import CheckboxInput from '@/components/ui/CheckboxInput';

// The "Share the link" dialog's samples, by design id (utils/designLab/shareLinkOptions.js)
const SHARE_LINK_SAMPLES = { now: ShareLinkNowSample, chat: ShareLinkChatSample, list: ShareLinkListSample };

// The bucket list the numbers cards show: 8 things, 2 ticked off
const SAMPLE_PROGRESS = { items: 8, done: 2 };
const NOTHING = () => {};
// The page's sections in order, each its heading's id and a short name, for the buttons at the top
// (22 Dec 2026, the user's wish: "add some selector buttons at the top of the dev page so i dont
// have to keep scrolling to sections"). A new section goes here too
const SECTIONS = Object.freeze([
  { id: 'lab-audience', name: 'Who it’s for' },
  { id: 'lab-postcard-maker', name: 'Postcard maker' },
  { id: 'lab-year-recap', name: 'Year in travel' },
  { id: 'lab-flight-log', name: 'Flight log' },
  { id: 'lab-plan-trip', name: 'Plan a trip' },
  { id: 'lab-where-next', name: 'Where to go next' },
  { id: 'lab-one-shot', name: 'One Shot’s dialog' },
  { id: 'lab-celebration', name: 'Celebration ticket' },
  { id: 'lab-faq-panels', name: 'FAQ panels' },
  { id: 'lab-photo-list', name: 'Album’s list view' },
  { id: 'lab-chapters', name: 'Chapter lists' },
  { id: 'lab-share-dialog', name: 'Share dialog' },
  { id: 'lab-share-link', name: 'Share the link' },
  { id: 'lab-bar-name', name: 'Bar’s name' },
  { id: 'lab-sign-up', name: 'Bar’s Sign Up' },
  { id: 'lab-albums', name: 'Photos by trip' },
  { id: 'lab-actions', name: 'Ticket’s buttons' },
  { id: 'lab-tabs', name: 'Tabs' },
  { id: 'lab-side-tabs', name: 'Menu tab’s shape' },
  { id: 'lab-more-tabs', name: 'More new tabs' },
  { id: 'lab-loaders', name: 'Loading' },
  { id: 'lab-cards', name: 'Bucket list’s card' },
  { id: 'lab-ctas', name: 'Closing banners' },
]);

// The first three sections keep the lab's first width; the numbers cards are as wide as on the
// bucket list's page, which is wider
const FIRST_WIDTH = 'w-full max-w-6xl';

/**
 * Dev server only (/dev/design-lab; 15 Dec 2026, the user's wish: "dont like these button
 * designs. make a new test page with a bunch of different options"; the button lab until 16 Dec
 * 2026, the user's wish: "change the name from button lab to design lab", its old address
 * /dev/button-lab still opening it): the country ticket's photos-by-trip buttons and its row of
 * buttons (Print or download, Make a slideshow, Send a postcard, Travel Desk), each drawn several
 * ways on the ticket's navy, numbered to be picked by number. "As wide as a phone" draws every
 * one at a phone's width. Nothing here is saved. Then "Loading" (16 Dec 2026, the user's wish):
 * every loading look the site has, each running on a loop, with where it's used
 * (utils/designLab/loaderOptions.js). Then the bucket list page's numbers card (16 Dec 2026, the
 * user's wish: "add all those design options to a new section"), each design
 * (components/bucketList/cardOptions/cardOptionList.js) on the page's ground with a sample list,
 * its buttons working as on the page; they follow the window's width, as their layout changes by
 * the screen's, so "As wide as a phone" leaves them be. "Tabs" (17 Dec 2026, the user's wish:
 * between the buttons and the loading, "we will be working on the selector tabs ... check of any
 * others and label them") is every row of tabs, and of buttons that work like tabs, as the site
 * draws it now, with where it's used (utils/designLab/tabOptions.js). The sections are parted by a
 * gold rule with room either side (the same day, the user's wish: "give these sections more of a
 * clear gap"). Last, "Closing banners" (19 Dec 2026, the user's wish: "add each one to the
 * design-lab page with a link to where each of them are"): every page's call to action at its
 * foot, by that page's own component at its width there, with links to it
 * (utils/designLab/ctaOptions.js). At the top, a button for each section, each a link to its
 * heading (22 Dec 2026, the user's wish), with "Back to top" at the window's foot once scrolled
 * down (components/designLab/BackToTop.jsx), and first "Chapter lists" (the same day, the user's wish:
 * "make a section where we try out new designs for these button groups", Life's One Shots' chapter
 * index; utils/designLab/chapterOptions.js). Above it since then, "The photo album's list view" (the
 * same day, the user's wish: "any ideas for imporving the list view display of photos? lot of
 * wasted space and ugly design. maybe do some examples on the dev page for me";
 * utils/designLab/photoListOptions.js), each at the gallery's width, or a phone's. Above that, "FAQ
 * panels" (the same day, the user's wish: "can we do some redesigns on the dev page for the faq
 * panels"; utils/designLab/faqPanelOptions.js), each with the FAQ's first group at its width there.
 * Above that, "The celebration's ticket" (the same day, the user's wish: "how about some redesigns
 * of the container on the right on the celebration animations"; utils/designLab/celebrationOptions.js),
 * each drawn for a country and a landmark on the dimmed page. First of all since then, "Where to go
 * next" (the same day, the user's wish: "can you copy this panel into the dev page and do some
 * redesigns for me"; utils/designLab/whereNextOptions.js), each at the map panel's width or a phone's.
 * Above it since then, "The flight log" and "Plan a trip" (the same day, the user's wish: "and do the
 * flight log and the plan a trip panels"; utils/designLab/flightLogOptions.js, planTripOptions.js).
 * First of all since then, "Your year in travel" (the same day, the user's wish: "the year in travel
 * container needs redesigning ... try some with a few images in small on the page to show whats to
 * come"; utils/designLab/yearRecapOptions.js), each its tag on the map and its dialog's cover.
 */
function DesignLabPage() {
  const pageHelmet = helmetData[DEV_DESIGN_LAB_PAGE_URL];
  const [phone, setPhone] = useState(false);
  // Each album design keeps its own choice, so pressing one doesn't change the others
  const [chosen, setChosen] = useState({});
  const width = phone ? 'max-w-[21rem]' : 'max-w-[36rem]';

  const sample = (number, design, children) => (
    <li key={design.id} className='grid content-start gap-3' data-lab-design={design.id}>
      <h3 className='text-base font-semibold text-ground-title'>
        {number}. {design.name}
      </h3>
      <p className='text-sm text-ground-muted'>{design.about}</p>
      {/* The ticket's own ground: its navy panel, at its content's width */}
      <div className={`atlas-card grid w-full p-5 ${width}`}>{children}</div>
    </li>
  );

  // Where a sample is used on the site, as a list
  const usedOn = (places) => (
    <>
      <h4 className='text-sm font-semibold'>Where it’s used</h4>
      <ul className='grid list-disc gap-1 pl-5 text-sm' data-lab-used-on=''>
        {places.map((place) => (
          <li key={place}>{place}</li>
        ))}
      </ul>
    </>
  );

  // A new tab design, numbered, drawn with each sample set (Settings' tabs, Life's One Shots')
  // on a panel's navy, the whole section's width; `attr` marks it for the tests
  const newTabs = (number, design, attr, draw) => (
    <li key={design.id} className='grid content-start gap-3' {...{ [attr]: design.id }}>
      <h3 className='text-base font-semibold text-ground-title'>
        {number}. {design.name}
      </h3>
      <p className='text-sm text-ground-muted'>{design.about}</p>
      {/* Settings' tabs at its panel's width, Life's One Shots' across its wide panel */}
      <div className={`atlas-card grid w-full gap-6 p-5 ${phone ? width : 'max-w-none'}`}>
        {Object.keys(TAB_SAMPLE_SETS).map((set) => (
          <div key={set} className={`grid w-full ${set === 'settings' && !phone ? 'max-w-[34rem]' : ''}`} data-lab-set={set}>
            {draw(set)}
          </div>
        ))}
      </div>
    </li>
  );

  // Between two sections: a gold rule with room either side
  const divider = () => (
    <div aria-hidden='true' className='grid py-10' data-lab-divider=''>
      <span className='atlas-rule h-0.5' />
    </div>
  );

  return (
    <SitePage layout='column' width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'design-lab-heading' }}>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={DEV_DESIGN_LAB_PAGE_URL} />
      <header className={`grid gap-3 ${FIRST_WIDTH}`}>
        <h1 id='design-lab-heading' className='font-atlas text-3xl text-ground-title'>
          Design lab
        </h1>
        <p className='max-w-2xl text-sm'>
          Parts of the site, each drawn a few ways. Pick one of each by its number. The album choices can be pressed; the ticket’s other buttons do nothing here.
        </p>
        <div className='justify-self-start'>
          <CheckboxInput id='design-lab-phone' checked={phone} onChange={(e) => setPhone(e.target.checked)} label='As wide as a phone' />
        </div>
        {/* Each a link to its section's heading (#lab-…), which the router scrolls to */}
        <nav aria-label='Sections' className='pt-2'>
          <ul className='grid grid-cols-[repeat(auto-fill,minmax(10.5rem,1fr))] gap-2' data-lab-sections=''>
            {SECTIONS.map((section) => (
              <li key={section.id} className='grid'>
                <Link to={`${DEV_DESIGN_LAB_PAGE_URL}#${section.id}`} className='btn-paper [--btn-size:1rem]' data-lab-section={section.id}>
                  {section.name}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      </header>

      {/* 1 Jan 2027, the user's wish: "a little section on the home page saying we do accounts for
          solo, couples and families", then "we just need the cards and a short title". Drawn in
          light mode, then dark mode, whatever the device is set to */}
      <section className='grid gap-4' aria-labelledby='lab-audience'>
        <h2 id='lab-audience' className='font-atlas text-2xl text-ground-title'>
          Who it’s for
        </h2>
        <p className='max-w-2xl text-sm'>
          A short section for the home page: a title and three cards, one for each kind of map (just you, the two of you, or a family of up to 20). Drawn in light mode and then dark mode, whatever your device is set to. The words are the home page’s own. Make the window narrow to see it on a phone.
        </p>
        <div className='grid gap-8' data-lab-audience=''>
          <AudienceSample mode='light' />
          <AudienceSample mode='dark' />
        </div>
      </section>

      {divider()}

      {/* 22 Dec 2026, the user's wish: "need some redesign for the postcard creation page .. do them
          in the dev page as usual". Each drawn as its dialog, one to a row */}
      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-postcard-maker'>
        <h2 id='lab-postcard-maker' className='font-atlas text-2xl text-ground-title'>
          Send a postcard
        </h2>
        <p className='max-w-2xl text-sm'>
          The postcard maker’s design, folding tickets, the one now on the site, drawn as its dialog with a postcard from Russia. Every choice works and the card follows it (it takes a moment to draw the first time); Cancel, Send and the close stamp do nothing here. Tick “As wide as a phone” to see it on one.
        </p>
        <ol className='grid gap-y-12'>
          {POSTCARD_MAKER_DESIGNS.map((design, i) => (
            <li key={design.id} className='grid content-start gap-3' data-lab-postcard-maker-design={design.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {design.name}
              </h3>
              <p className='max-w-3xl text-sm text-ground-muted'>{design.about}</p>
              <div className='grid' data-keep-navy=''>
                <PostcardMakerSample design={design.id} narrow={phone} />
              </div>
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      {/* 22 Dec 2026, the user's wish: "the year in travel container needs redesigning ... try some
          with a few images in small on the page to show whats to come". Each its tag, then the
          dialog on its cover, on the dimmed map's dark (data-keep-navy), one to a row */}
      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-year-recap'>
        <h2 id='lab-year-recap' className='font-atlas text-2xl text-ground-title'>
          Your year in travel
        </h2>
        <p className='max-w-2xl text-sm'>
          The tag the map shows in December and January, then the dialog it opens, on its first slide, as the site has it, with small pictures of what’s coming (the year’s photos, a poster, its passport stamps). A made-up year: 8 countries, 214 photos, 23 stamps, 4 trips, from the test photos. Nothing works here. Tick “As wide as a phone” to see them on one.
        </p>
        <ol className='grid gap-y-12'>
          {YEAR_RECAP_DESIGNS.map((design, i) => (
            <li key={design.id} className='grid content-start gap-3' data-lab-year-recap-design={design.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {design.name}
              </h3>
              <p className='max-w-3xl text-sm text-ground-muted'>{design.about}</p>
              <div className='grid justify-items-center rounded-xl bg-photo-stage p-6' data-keep-navy=''>
                <YearRecapSample design={design.id} narrow={phone} />
              </div>
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      {/* 22 Dec 2026, the user's wish: "and do the flight log and the plan a trip panels". Each on
          the dimmed map's dark, navy as the map page's (data-keep-navy); the log at its dialog's
          width, one to a row */}
      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-flight-log'>
        <h2 id='lab-flight-log' className='font-atlas text-2xl text-ground-title'>
          The flight log
        </h2>
        <p className='max-w-2xl text-sm'>
          The map’s Flight log, first as it is now, then new designs, each with your own numbers (90 flights, 63 airports) but eleven made-up flights and their ten airports, in miles. The folds work; the plus and the bins do nothing here. Tick “As wide as a phone” to see them on one.
        </p>
        <ol className='grid gap-y-12'>
          {FLIGHT_LOG_DESIGNS.map((design, i) => (
            <li key={design.id} className='grid content-start gap-3' data-lab-flight-log-design={design.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {design.name}
              </h3>
              <p className='max-w-3xl text-sm text-ground-muted'>{design.about}</p>
              <div className='grid justify-items-center rounded-xl bg-photo-stage p-6' data-keep-navy=''>
                <FlightLogSample design={design.id} narrow={phone} />
              </div>
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-plan-trip'>
        <h2 id='lab-plan-trip' className='font-atlas text-2xl text-ground-title'>
          Plan a trip
        </h2>
        <p className='max-w-2xl text-sm'>
          The map’s trip planner, opened from Peru’s ticket, in new designs. They start filled in (Peru and Bolivia, 4 to 18 May 2027, two stops); their “Add a stop” adds the next made-up stop in turn, where the real one opens the stop form. The fields, stops and steps work; Cancel, Create trip and the close stamp do nothing, and nothing is saved. Tick “As wide as a phone” to see them on one.
        </p>
        <ol className='grid grid-cols-[repeat(auto-fill,minmax(min(100%,30rem),1fr))] gap-x-8 gap-y-12'>
          {PLAN_TRIP_DESIGNS.map((design, i) => (
            <li key={design.id} className='grid content-start gap-3' data-lab-plan-trip-design={design.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {design.name}
              </h3>
              <p className='text-sm text-ground-muted'>{design.about}</p>
              <div className='grid justify-items-center rounded-xl bg-photo-stage p-6' data-keep-navy=''>
                <PlanTripSample design={design.id} narrow={phone} />
              </div>
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      {/* 22 Dec 2026, the user's wish: "can you copy this panel into the dev page and do some
          redesigns for me" (the map's Where to go next). On the dimmed map's dark, navy as the
          map page's (data-keep-navy) */}
      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-where-next'>
        <h2 id='lab-where-next' className='font-atlas text-2xl text-ground-title'>
          Where to go next
        </h2>
        <p className='max-w-2xl text-sm'>
          The map’s Where to go next panel, first as it is now, then new designs, each with the same ten “want to go” countries in December, read from the real country guides: Bolivia, Madagascar and South Korea (good now), Mexico, New Zealand and Thailand (best now), Zambia (best in May), the Faroe Islands and Mongolia (best in June), and Antarctica (no guide). The guide and month links open their pages; the names and buttons do nothing here. Tick “As wide as a phone” to see them on one.
        </p>
        <ol className='grid grid-cols-[repeat(auto-fill,minmax(min(100%,30rem),1fr))] gap-x-8 gap-y-12'>
          {WHERE_NEXT_DESIGNS.map((design, i) => (
            <li key={design.id} className='grid content-start gap-3' data-lab-where-next-design={design.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {design.name}
              </h3>
              <p className='text-sm text-ground-muted'>{design.about}</p>
              <div className='grid justify-items-center rounded-xl bg-photo-stage p-6' data-keep-navy=''>
                <WhereNextSample design={design.id} narrow={phone} />
              </div>
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      {/* 22 Dec 2026, the user's wish: "can you try some redesigns for this more in the sites style"
          (a ticked One Shot's dialog). On the dimmed map's dark, navy as the map page's
          (data-keep-navy) */}
      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-one-shot'>
        <h2 id='lab-one-shot' className='font-atlas text-2xl text-ground-title'>
          A One Shot’s dialog
        </h2>
        <p className='max-w-2xl text-sm'>
          A ticked item of Life’s One Shots, opened from its panel, first as it is now, then new designs. Each is drawn twice on the dimmed map’s dark: the rhino with three photos of yours, who saw it and a note, and the lion just ticked, with no photos of yours and no note (so its own picture shows, with its credit). Other animals’ pictures stand in for your photos. The photos can be pressed; the buttons and close stamp do nothing here. Tick “As wide as a phone” to see them on one.
        </p>
        <ol className='grid gap-y-12'>
          {ONE_SHOT_DETAIL_DESIGNS.map((design, i) => (
            <li key={design.id} className='grid content-start gap-3' data-lab-one-shot-design={design.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {design.name}
              </h3>
              <p className='max-w-3xl text-sm text-ground-muted'>{design.about}</p>
              <div
                className={`grid items-start gap-6 rounded-xl bg-photo-stage p-6 ${
                  phone ? 'grid-cols-[repeat(auto-fill,minmax(min(100%,21rem),21rem))]' : design.id === 'split' ? 'grid-cols-1' : 'grid-cols-[repeat(auto-fill,minmax(min(100%,32rem),32rem))]'
                }`}
                data-keep-navy=''
              >
                {ONE_SHOT_SAMPLE_KINDS.map((kind) => (
                  <OneShotDetailSample key={kind} design={design.id} kind={kind} narrow={phone} />
                ))}
              </div>
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      {/* 22 Dec 2026, the user's wish: "how about some redesigns of the container on the right on
          the celebration animations . do some in the dev page". Each on the dimmed page, navy as
          the map page's (data-keep-navy) */}
      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-celebration'>
        <h2 id='lab-celebration' className='font-atlas text-2xl text-ground-title'>
          The celebration’s ticket
        </h2>
        <p className='max-w-2xl text-sm'>
          The card beside the picture and its stars when a country is marked visited or a landmark is stamped, first as it was, then new designs; Boarding pass, marked (now), is the site’s. Each is drawn twice on the dimmed map’s dark: Greenland marked visited (as your picture) and the Eiffel Tower ticked “been here”, at the ticket’s width on the map (a fifth bigger on a wide screen). Its buttons and close stamp do nothing here.
        </p>
        <ol className='grid gap-y-12'>
          {CELEBRATION_TICKET_DESIGNS.map((design, i) => (
            <li key={design.id} className='grid content-start gap-3' data-lab-celebration-design={design.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {design.name}
              </h3>
              <p className='max-w-3xl text-sm text-ground-muted'>{design.about}</p>
              <div className='grid grid-cols-[repeat(auto-fill,minmax(min(100%,24rem),24rem))] items-start gap-6 rounded-xl bg-photo-stage p-6' data-keep-navy=''>
                <CelebrationTicketSample design={design.id} kind='country' />
                <CelebrationTicketSample design={design.id} kind='landmark' />
              </div>
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      {/* 22 Dec 2026, the user's wish: "can we do some redesigns on the dev page for the faq panels" */}
      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-faq-panels'>
        <h2 id='lab-faq-panels' className='font-atlas text-2xl text-ground-title'>
          FAQ panels
        </h2>
        <p className='max-w-2xl text-sm'>
          The FAQ page’s group of questions, first its rows as they are now, then new designs, each with the page’s own first group, “Your map”, at about its width there, in the site’s card as the account page’s are: the title on the lighter strip with its icon, the gold rule under it. The first question is open to show its answer; press the others, one open at a time as on the page. Tick “As wide as a phone” to see them on one.
        </p>
        <ol className='grid gap-y-12'>
          {FAQ_PANEL_DESIGNS.map((design, i) => (
            <li key={design.id} className='grid content-start gap-3' data-lab-faq-panel-design={design.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {design.name}
              </h3>
              <p className='max-w-3xl text-sm text-ground-muted'>{design.about}</p>
              <FaqPanelSample design={design.id} narrow={phone} />
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      {/* 22 Dec 2026, the user's wish: "any ideas for imporving the list view display of photos?
          lot of wasted space and ugly design. maybe do some examples on the dev page for me" */}
      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-photo-list'>
        <h2 id='lab-photo-list' className='font-atlas text-2xl text-ground-title'>
          The photo album’s list view
        </h2>
        <p className='max-w-2xl text-sm'>
          The photo album’s list (its list button, beside the tiles), first as it is now, then new designs, each with the same six photos under their months on the album panel’s navy, about as wide as its gallery on a laptop. Tick “As wide as a phone” to see them on one. The trips, tags, the video and the hidden photo are made up; pressing a photo does nothing here.
        </p>
        <ol className='grid gap-y-12'>
          {PHOTO_LIST_DESIGNS.map((design, i) => (
            <li key={design.id} className='grid content-start gap-3' data-lab-photo-list-design={design.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {design.name}
              </h3>
              <p className='max-w-3xl text-sm text-ground-muted'>{design.about}</p>
              <PhotoListSample design={design.id} narrow={phone} />
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      {/* 22 Dec 2026, the user's wish, of Life's One Shots' chapter index: "make a section where we
          try out new designs for these button groups". Each at the index's width */}
      <section className='grid gap-4' aria-labelledby='lab-chapters'>
        <h2 id='lab-chapters' className='font-atlas text-2xl text-ground-title'>
          Chapter lists
        </h2>
        <p className='max-w-2xl text-sm'>
          Life’s One Shots’ chapter index, the list down the side of its panel, first as it was, then new designs. The one marked (now) is the site’s. Each is drawn with the Journeys list on the panel’s navy and can be pressed; the one showing is burgundy in every design. The counts of what’s been done are made up.
        </p>
        <ol className='grid grid-cols-[repeat(auto-fill,minmax(20rem,1fr))] gap-x-8 gap-y-10'>
          {CHAPTER_DESIGNS.map((design, i) => (
            <li key={design.id} className='grid content-start gap-3' data-lab-chapter-design={design.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {design.name}
              </h3>
              <p className='text-sm text-ground-muted'>{design.about}</p>
              <ChapterListSample design={design.id} name={design.name} />
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      {/* 21 Dec 2026, the user's wish: "i think we need a bit of a redesign for the share modal ...
          copy it onto the design lab page and then do a couple of new designs below it"; then, of
          the three new ones, "easy use option 2": the copy of the old dialog went. Each at the
          dialog's own width, two side by side on a wide window */}
      <section className='grid gap-4' aria-labelledby='lab-share-dialog'>
        <h2 id='lab-share-dialog' className='font-atlas text-2xl text-ground-title'>
          The share dialog
        </h2>
        <p className='max-w-2xl text-sm'>
          The map’s share dialog as its owner sees it, drawn three ways with the same made-up map. The one marked (now) is the site’s. Everything can be pressed, typed in and opened; nothing is saved or sent. They follow the window’s width: make the window narrow to see them on a phone.
        </p>
        <ol className='grid items-start gap-10 min-[1440px]:grid-cols-2'>
          {SHARE_DIALOG_DESIGNS.map((design, i) => (
            <li key={design.id} className='grid content-start gap-3' data-lab-share={design.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {design.name}
              </h3>
              <p className='max-w-2xl text-sm text-ground-muted'>{design.about}</p>
              <ShareDialogSample design={design.id} />
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      {/* 21 Dec 2026, the user's wish: "not a fan of this share section as well .. can we also copy
          it to the dev page and do a few redesigns": the dialog "Share" opens over the share
          dialog, at its own width, two side by side on a wide window */}
      <section className='grid gap-4' aria-labelledby='lab-share-link'>
        <h2 id='lab-share-link' className='font-atlas text-2xl text-ground-title'>
          “Share the link”
        </h2>
        <p className='max-w-2xl text-sm'>
          The dialog the share dialog’s “Share” opens (and every other link’s Share on the site), first as it is now, then redesigns, all sending a map’s link. Pressing an app opens it with the message, as on the site; nothing is saved. They follow the window’s width: make the window narrow to see them on a phone.
        </p>
        <ol className='grid items-start gap-10 lg:grid-cols-2'>
          {SHARE_LINK_DESIGNS.map((design, i) => {
            const Sample = SHARE_LINK_SAMPLES[design.id];
            return (
              <li key={design.id} className='grid content-start gap-3' data-lab-share-link-design={design.id}>
                <h3 className='text-base font-semibold text-ground-title'>
                  {i + 1}. {design.name}
                </h3>
                <p className='max-w-xl text-sm text-ground-muted'>{design.about}</p>
                <Sample />
              </li>
            );
          })}
        </ol>
      </section>

      {divider()}

      {/* 21 Dec 2026, the user's wish, the bar drawn as a ticket: "need to do something about the
          logo it doesnt fit. and it doesnt look great". As wide as the page, as the bar is */}
      <section className='grid gap-4' aria-labelledby='lab-bar-name'>
        <h2 id='lab-bar-name' className='font-atlas text-2xl text-ground-title'>
          The bar’s name
        </h2>
        <p className='max-w-2xl text-sm'>
          The site bar as a member sees it, the name on its stub drawn a few ways. The bar shows its links only on a window at least 1200 pixels wide, and the flight path from 1440.
        </p>
        <ol className='grid gap-8'>
          {BAR_NAME_LOOKS.map((look, i) => (
            <li key={look.id} className='grid content-start gap-3' data-lab-bar-name={look.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {look.name}
              </h3>
              <p className='text-sm text-ground-muted'>{look.about}</p>
              <BarNameSample look={look} />
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      {/* 20 Dec 2026, the user's wish: "show me all 3 at once" */}
      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-sign-up'>
        <h2 id='lab-sign-up' className='font-atlas text-2xl text-ground-title'>
          The bar’s Sign Up
        </h2>
        <p className='max-w-2xl text-sm'>
          The site bar as a visitor sees it, its Sign Up drawn three ways. Point at each to see it change. The bar shows its links only on a window at least 1200 pixels wide.
        </p>
        <ol className='grid gap-8'>
          {SIGN_UP_LOOKS.map((look, i) => (
            <li key={look.id} className='grid content-start gap-3' data-lab-sign-up={look.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {look.name}
              </h3>
              <p className='text-sm text-ground-muted'>{look.about}</p>
              <SignUpSample look={look} />
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-albums'>
        <h2 id='lab-albums' className='font-atlas text-2xl text-ground-title'>
          Photos by trip
        </h2>
        <ol className='grid gap-8 lg:grid-cols-2'>
          {ALBUM_DESIGNS.map((design, i) =>
            sample(
              i + 1,
              design,
              <AlbumChoiceSample design={design.id} value={chosen[design.id] ?? 'all'} onChange={(key) => setChosen((prev) => ({ ...prev, [design.id]: key }))} />,
            ),
          )}
        </ol>
      </section>

      {divider()}

      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-actions'>
        <h2 id='lab-actions' className='font-atlas text-2xl text-ground-title'>
          The ticket’s buttons
        </h2>
        <ol className='grid gap-8 lg:grid-cols-2'>
          {ACTION_DESIGNS.map((design, i) => sample(i + 1, design, <TicketActionSample design={design.id} />))}
        </ol>
      </section>

      {divider()}

      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-tabs'>
        <h2 id='lab-tabs' className='font-atlas text-2xl text-ground-title'>
          Tabs
        </h2>
        <p className='max-w-2xl text-sm'>
          Every row of tabs on the site, then the rows of buttons that work like tabs: one chosen at a time, each showing a different part. Each is drawn as the site has it now, on what it sits on there, and can be pressed.
        </p>
        <ol className='grid gap-8 lg:grid-cols-2'>
          {TAB_TYPES.map((type, i) => (
            <li key={type.id} className={`grid content-start gap-3 ${type.wide ? 'lg:col-span-2' : ''}`} data-lab-tab={type.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {type.name}
              </h3>
              <p className='text-sm text-ground-muted'>
                {type.tabs ? 'Tabs (screen readers hear tabs; the arrow keys move along them). ' : 'Buttons, one pressed at a time. '}
                {type.about}
              </p>
              <TabSample type={type.id} width={type.wide && !phone ? 'max-w-none' : width} />
              {usedOn(type.usedOn)}
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-side-tabs'>
        <h2 id='lab-side-tabs' className='font-atlas text-2xl text-ground-title'>
          New tabs: the menu tab’s shape
        </h2>
        <p className='max-w-2xl text-sm'>
          Tabs along the top, all one height, a little apart, nothing round what they show. Each is the map’s “Hide the menus” tab on the menu bar’s edge, stood up on the rule: its outline, edge and navy. They differ in how the chosen one shows. Each is drawn with Settings’ two tabs and Life’s One Shots’ three, and can be pressed. The last, marked (now), is the one on the site.
        </p>
        <ol className='grid gap-10'>
          {SIDE_TAB_DESIGNS.map((design, i) =>
            newTabs(i + 1, design, 'data-lab-side', (set) => <SideTabsSample design={design.id} set={set} />),
          )}
        </ol>
      </section>

      {divider()}

      {/* 17 Dec 2026, the user's wish: "design some more options ... dont delete old designs just add new ones" */}
      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-more-tabs'>
        <h2 id='lab-more-tabs' className='font-atlas text-2xl text-ground-title'>
          More new tabs
        </h2>
        <p className='max-w-2xl text-sm'>
          {MORE_TAB_DESIGNS.length} more, numbered on from the menu tab’s {SIDE_TAB_DESIGNS.length}. All tabs along the top, one height in a row, nothing round what they show. Each is drawn with Settings’ two tabs and Life’s One Shots’ three, and can be pressed.
        </p>
        <ol className='grid gap-10'>
          {MORE_TAB_DESIGNS.map((design, i) =>
            newTabs(SIDE_TAB_DESIGNS.length + i + 1, design, 'data-lab-more', (set) => <MoreTabsSample design={design.id} set={set} />),
          )}
        </ol>
      </section>

      {divider()}

      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-loaders'>
        <h2 id='lab-loaders' className='font-atlas text-2xl text-ground-title'>
          Loading
        </h2>
        <p className='max-w-2xl text-sm'>Every way the site shows something loading, each running on a loop, with where it’s used.</p>
        <ol className='grid gap-8 lg:grid-cols-2'>
          {LOADER_TYPES.map((type, i) => (
            <li key={type.id} className={`grid content-start gap-3 ${type.wide ? 'lg:col-span-2' : ''}`} data-lab-loader={type.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {type.name}
              </h3>
              <p className='text-sm text-ground-muted'>{type.about}</p>
              <LoaderSample type={type.id} />
              {usedOn(type.usedOn)}
            </li>
          ))}
        </ol>
      </section>

      {divider()}

      <section className='grid gap-4' aria-labelledby='lab-cards'>
        <h2 id='lab-cards' className='font-atlas text-2xl text-ground-title'>
          The bucket list’s numbers card
        </h2>
        <p className='max-w-2xl text-sm'>
          The card under the bucket list page’s hero, each on the page’s ground with a list of 8 things, 2 ticked off. Their buttons work as on the page. They follow the window’s width: make the window narrow to see them on a phone.
        </p>
        <ol className='grid gap-10'>
          {CARD_OPTIONS.map((option, i) => {
            const Card = option.Card;
            return (
              <li key={option.id} className='grid content-start gap-3' data-lab-card={option.id}>
                <h3 className='text-base font-semibold text-ground-title'>
                  {i + 1}. {option.name}
                </h3>
                <p className='text-sm text-ground-muted'>{option.about}</p>
                {/* Straight on the page's ground, as on the bucket list page (light mode or dark) */}
                <div className='grid w-full py-4' data-lab-card-ground=''>
                  <Card progress={SAMPLE_PROGRESS} yours ownMap mapHref={MAP_PAGE_URL} onAdd={NOTHING} onShowList={NOTHING} />
                </div>
              </li>
            );
          })}
        </ol>
      </section>

      {divider()}

      <section className='grid gap-4' aria-labelledby='lab-ctas'>
        <h2 id='lab-ctas' className='font-atlas text-2xl text-ground-title'>
          Closing banners
        </h2>
        <p className='max-w-2xl text-sm'>
          The banner at the foot of a page, one for each page that has it, all one ticket (20 Dec 2026): {Object.values(CTA_LOOKS).join(', ').toLowerCase()}. Each is the page’s own, at the width it has there, so its words are the signed-in or signed-out ones as you are now. They follow the window’s width: make the window narrow to see them on a phone.
        </p>
        <ol className='grid gap-10'>
          {CTA_TYPES.map((type, i) => (
            <li key={type.id} className='grid content-start gap-3' data-lab-cta={type.id}>
              <h3 className='text-base font-semibold text-ground-title'>
                {i + 1}. {type.name}
              </h3>
              <p className='text-sm text-ground-gold'>Look: {CTA_LOOKS[type.look]}</p>
              <p className='max-w-3xl text-sm text-ground-muted'>{type.about}</p>
              <div className='grid w-full py-4' data-lab-cta-ground=''>
                <CtaSample type={type.id} />
              </div>
              <h4 className='text-sm font-semibold'>Where it’s used</h4>
              <ul className='grid list-disc gap-1 pl-5 text-sm' data-lab-used-on=''>
                {type.places.map((place) => (
                  <li key={place.to}>
                    {/* In the ground's ink: the paperwork's link gold doesn't show on the cream */}
                    <AppLink to={place.to} label={place.label} className='text-ground-ink underline underline-offset-2 hover:brightness-75' />
                  </li>
                ))}
              </ul>
            </li>
          ))}
        </ol>
      </section>

      <BackToTop />
    </SitePage>
  );
}

export default DesignLabPage;
