import React, { useDeferredValue, useEffect, useMemo, useState } from 'react';
// Constants
import { CREDITS_PAGE_URL } from '@/utils/constants/routes';
import { CompanyName } from '@/utils/constants/constants';
// Icons
import { FaCamera } from 'react-icons/fa';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import PaperCard from '@/components/common/PaperCard';
import InlineAlert from '@/components/common/InlineAlert';
import Button from '@/components/common/Button';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import PageLoading from '@/components/common/PageLoading';
import CreditSection from '@/components/credits/CreditSection';
// Utils
import { loadCredits } from '@/utils/credits/loadCredits';
import { creditCount, creditCountWords, filterCredits } from '@/utils/credits/creditSections';
import NewTabHint from '@/components/common/NewTabHint';
import { pluralCount } from '@/utils/functions/plural';

const LINK = 'text-colour6 underline underline-offset-2 hover:brightness-75';
const WIKIPEDIA_LICENCE = 'https://creativecommons.org/licenses/by-sa/4.0/';

// How many photos a section holds, said ("1 photo", "1,034 photos")
const photosWords = (section) => {
  const count = creditCount([section]);
  return pluralCount(count, 'photo');
};

// The sections' list at the top, as a book's contents: each section's name linking to it, a dotted
// line, and how many photos it holds (what the search leaves of them)
function SectionContents({ sections }) {
  return (
    <nav aria-labelledby='credits-contents-title' className='grid content-start gap-3'>
      <h3 id='credits-contents-title' className='text-lg font-semibold text-atlas-gold'>
        Sections of the credits
      </h3>
      <ul className='grid gap-2.5'>
        {sections.map((section) => (
          <li key={section.id} className='grid grid-cols-[minmax(0,max-content)_minmax(1.5rem,1fr)_auto] items-end gap-2' data-credit-contents={section.id}>
            <a href={`#credits-${section.id}`} className={LINK}>
              {section.title}
            </a>
            <span aria-hidden='true' className='h-[0.35em] border-b-2 border-dotted border-atlas-gold-muted' />
            <span className='text-sm text-atlas-muted'>{photosWords(section)}</span>
          </li>
        ))}
      </ul>
    </nav>
  );
}

// The credits, fetched as the page opens, and again when "Try again" is pressed
function useCredits() {
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState({ sections: null, failed: false });
  useEffect(() => {
    let live = true;
    setState((prev) => (prev.failed ? { sections: null, failed: false } : prev));
    loadCredits().then(
      (sections) => live && setState({ sections, failed: false }),
      () => live && setState({ sections: null, failed: true }),
    );
    return () => {
      live = false;
    };
  }, [attempt]);
  return { ...state, retry: () => setAttempt((n) => n + 1) };
}

/**
 * The credits page (/credits; 18 Dec 2026, the user's wish: "build the credits page with all the
 * credits", every credit staying where it's shown too): every photo on the site with who took it,
 * its licence and where it's from, by where it shows (utils/credits/creditSections.js), with a
 * search, and where the words about the landmarks come from. Public, browser-only, not indexed;
 * linked from the footer's Legal column.
 */
function CreditsPage() {
  const { sections, failed, retry } = useCredits();
  const [query, setQuery] = useState('');
  const search = useDeferredValue(query);
  const total = useMemo(() => (sections ? creditCount(sections) : 0), [sections]);
  const shown = useMemo(() => (sections ? filterCredits(sections, search) : null), [sections, search]);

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

        <PaperCard strip title='About these credits' titleId='credits-about-title' bodyClassName='gap-6 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)] lg:gap-x-12'>
          <div className='grid content-start gap-5'>
            <p>
              Most photos on {CompanyName} come from Wikimedia Commons, where photographers share them under free licences. Each one is
              credited where it’s shown, and all of them are here in one place: who took it, linked to the photo’s own page, and its licence,
              linked to the licence itself.
            </p>
            <form role='search' aria-label='Search the credits' onSubmit={(e) => e.preventDefault()} className='atlas-fields grid gap-2'>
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
                {sections ? creditCountWords(creditCount(shown), total, search) : ''}
              </p>
            </form>
          </div>
          {shown?.length ? <SectionContents sections={shown} /> : null}
        </PaperCard>

        {failed ? (
          <div className='grid justify-items-center gap-3' data-credits-failed=''>
            <InlineAlert>The credits couldn’t be loaded. Check your connection and try again.</InlineAlert>
            <Button quiet onClick={retry}>
              Try again
            </Button>
          </div>
        ) : !sections ? (
          <PageLoading icon={<FaCamera />} title='Loading the credits…' />
        ) : (
          shown.map((section) => <CreditSection key={section.id} section={section} />)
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
