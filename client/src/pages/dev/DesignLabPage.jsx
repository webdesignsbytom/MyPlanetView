import React, { useState } from 'react';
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
 * (utils/designLab/ctaOptions.js).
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
      </header>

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
    </SitePage>
  );
}

export default DesignLabPage;
