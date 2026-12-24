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

const LINK = 'text-colour6 underline underline-offset-2 hover:brightness-75';
const WIKIPEDIA_LICENCE = 'https://creativecommons.org/licenses/by-sa/4.0/';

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
      <AppPageShell width='max-w-6xl' mainProps={{ 'aria-labelledby': 'credits-heading' }}>
        <PageTitleCard
          page='Credits'
          title='Credits'
          headingId='credits-heading'
          subtitle='The people whose photos are on the site, and the licences they share them under.'
        />

        <PaperCard strip title='About these credits' titleId='credits-about-title'>
          <p>
            Most photos on {CompanyName} come from Wikimedia Commons, where photographers share them under free licences. Each one is credited
            where it’s shown, and all of them are here in one place: who took it, linked to the photo’s own page, and its licence, linked to
            the licence itself.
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
          {shown?.length ? (
            <nav aria-label='Sections of the credits'>
              <ul className='grid grid-cols-[repeat(auto-fill,minmax(14rem,1fr))] gap-x-6 gap-y-1'>
                {shown.map((section) => (
                  <li key={section.id}>
                    <a href={`#credits-${section.id}`} className={LINK}>
                      {section.title}
                    </a>
                  </li>
                ))}
              </ul>
            </nav>
          ) : null}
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
