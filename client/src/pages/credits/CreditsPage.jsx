import React, { useDeferredValue, useMemo, useState } from 'react';
// Constants
import { CREDITS_PAGE_URL, creditsSectionPath } from '@/utils/constants/routes';
import { CompanyName } from '@/utils/constants/constants';
// Hooks
import useCredits from '@/hooks/useCredits';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import PaperCard from '@/components/common/PaperCard';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import NewTabHint from '@/components/common/NewTabHint';
import CreditSection from '@/components/credits/CreditSection';
import CreditLinkCard from '@/components/credits/CreditLinkCard';
import { CreditCardGrid, CreditsLoadState } from '@/components/credits/CreditsPageParts';
// Utils
import { CREDITS_SEARCH_LIMIT, creditCount, creditCountWords, filterCredits, limitCredits, searchWords } from '@/utils/credits/creditSections';

const LINK = 'text-colour6 underline underline-offset-2 hover:brightness-75';
const WIKIPEDIA_LICENCE = 'https://creativecommons.org/licenses/by-sa/4.0/';

// A card for each section, each opening its own page (1 Jan 2027, the user's wish: "sections ...
// should be nice looking buttons that load another page", so the page no longer loads every photo)
function SectionCards({ sections }) {
  return (
    <PaperCard strip title='Sections of the credits' titleId='credits-sections-title' bodyClassName='gap-6' data-credit-sections=''>
      <p className='text-atlas-muted'>Open a section to see its photos and their credits.</p>
      <CreditCardGrid labelledBy='credits-sections-title'>
        {sections.map((section) => (
          <CreditLinkCard
            key={section.id}
            id={section.id}
            to={creditsSectionPath(section.id)}
            title={section.title}
            count={creditCount([section])}
            where={section.where}
            cover={section.cover}
          />
        ))}
      </CreditCardGrid>
    </PaperCard>
  );
}

/**
 * The credits page (/credits; 18 Dec 2026, the user's wish: "build the credits page with all the
 * credits", every credit staying where it's shown too): who took every photo on the site, its
 * licence and where it's from. Since 1 Jan 2027 (the user's wish: "so we dont just load 1000
 * photos by loading the page") a card for each section (utils/credits/creditSections.js), one of
 * its photos at random on it, opening the section's own page (CreditsSectionPage); and a search
 * across them all, showing the first CREDITS_SEARCH_LIMIT matches; and where the words about the
 * landmarks come from. Public, browser-only, not indexed; linked from the footer's Legal column.
 */
function CreditsPage() {
  const { sections, failed, retry } = useCredits();
  const [query, setQuery] = useState('');
  const search = useDeferredValue(query);
  const searching = searchWords(search).length > 0;
  const total = useMemo(() => (sections ? creditCount(sections) : 0), [sections]);
  const found = useMemo(() => (sections && searching ? filterCredits(sections, search) : null), [sections, search, searching]);
  const foundCount = found ? creditCount(found) : total;
  const shown = useMemo(() => (found ? limitCredits(found) : null), [found]);

  return (
    <>
      <AppPageHead route={CREDITS_PAGE_URL} />
      <AppPageShell width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'credits-heading' }}>
        <PageTitleCard
          page='Credits'
          title='Credits'
          headingId='credits-heading'
          subtitle='The people whose photos are on the site, and the licences they share them under.'
        />

        <PaperCard strip title='About these credits' titleId='credits-about-title' bodyClassName='gap-6 lg:grid-cols-2 lg:gap-x-12'>
          <p>
            Most photos on {CompanyName} come from Wikimedia Commons, where photographers share them under free licences. Each one is credited
            where it’s shown, and all of them are in the sections below: who took it, linked to the photo’s own page, and its licence, linked to
            the licence itself.
          </p>
          <form role='search' aria-label='Search the credits' onSubmit={(e) => e.preventDefault()} className='atlas-fields grid content-start gap-2'>
            <FormField id='credits-search' label='Search by place, photo or photographer' align='start'>
              <TextInput
                type='search'
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder='Eiffel Tower, giraffe, Japan…'
                autoComplete='off'
                spellCheck={false}
                disabled={!sections}
              />
            </FormField>
            <p aria-live='polite' className='text-sm text-atlas-muted' data-credit-count=''>
              {sections ? creditCountWords(foundCount, total, search) : ''}
              {foundCount > CREDITS_SEARCH_LIMIT && searching ? `. The first ${CREDITS_SEARCH_LIMIT} are shown: add a word to narrow the search.` : ''}
            </p>
          </form>
        </PaperCard>

        {!sections ? (
          <CreditsLoadState failed={failed} retry={retry} />
        ) : shown ? (
          shown.map((section) => <CreditSection key={section.id} section={section} />)
        ) : (
          <SectionCards sections={sections} />
        )}

        <PaperCard strip title='Words from Wikipedia' titleId='credits-words-title' data-credit-section='words'>
          <p>
            The few sentences about each landmark, on its card and on its 3D model’s card, are from its English Wikipedia article, shared under{' '}
            <a href={WIKIPEDIA_LICENCE} target='_blank' rel='noopener noreferrer' className={LINK}>
              CC BY-SA 4.0
              <NewTabHint />
            </a>
            . Each card names the article and links to it.
          </p>
        </PaperCard>
      </AppPageShell>
    </>
  );
}

export default CreditsPage;
