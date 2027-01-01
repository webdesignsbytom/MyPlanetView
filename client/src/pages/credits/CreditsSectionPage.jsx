import React from 'react';
import { Navigate, useParams } from 'react-router-dom';
// Constants
import { CREDITS_PAGE_URL, CREDITS_SECTION_PAGE_URL, creditsPlacePath } from '@/utils/constants/routes';
// Hooks
import useCredits from '@/hooks/useCredits';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import PaperCard from '@/components/common/PaperCard';
import CreditSection from '@/components/credits/CreditSection';
import CreditLinkCard from '@/components/credits/CreditLinkCard';
import { CreditCardGrid, CreditsBackLink, CreditsLoadState } from '@/components/credits/CreditsPageParts';
// Utils
import { CREDIT_SECTIONS, creditCount } from '@/utils/credits/creditSections';
import { pluralCount } from '@/utils/functions/plural';

// A section by country's cards: one for each country, one of its photos at random on it, opening
// the country's own page (CreditsPlacePage), A to Z as the section lists them
function PlaceCards({ section }) {
  const count = creditCount([section]);
  return (
    <PaperCard strip title='By country' titleId='credits-places-title' bodyClassName='gap-6' data-credit-places={section.id}>
      <p className='text-atlas-muted'>
        {pluralCount(count, 'photo')} from {pluralCount(section.groups.length, 'place')}. Open one to see its photos and their credits.
      </p>
      <CreditCardGrid labelledBy='credits-places-title'>
        {section.groups.map((group) => (
          <CreditLinkCard
            key={group.id}
            id={group.id}
            to={creditsPlacePath(section.id, group.key)}
            title={group.title}
            count={group.entries.length}
            cover={group.cover}
          />
        ))}
      </CreditCardGrid>
    </PaperCard>
  );
}

/**
 * A section of the credits (/credits/:section; 1 Jan 2027, the user's wish: each section its own
 * page, so the credits page doesn't load every photo at once), titled before the credits load
 * (CREDIT_SECTIONS). A section by country (the landmarks', the festivals') has a card for each
 * country (PlaceCards); any other shows all its photos' credits, a group (About, Pricing…) under
 * its name. An address with no such section goes back to the credits.
 */
function CreditsSectionPage() {
  const { section: sectionId } = useParams();
  const { sections, failed, retry } = useCredits();
  const info = CREDIT_SECTIONS.find((item) => item.id === sectionId);
  const section = sections?.find((item) => item.id === info?.id);
  if (!info || (sections && !section)) return <Navigate to={CREDITS_PAGE_URL} replace />;

  return (
    <>
      <AppPageHead route={CREDITS_SECTION_PAGE_URL} title={`Credits: ${info.title}`} />
      <AppPageShell width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'credits-heading' }}>
        <CreditsBackLink to={CREDITS_PAGE_URL}>All the credits</CreditsBackLink>
        <PageTitleCard page='Credits' title={info.title} headingId='credits-heading' subtitle={info.where} />
        {!section ? (
          <CreditsLoadState failed={failed} retry={retry} />
        ) : info.byCountry ? (
          <PlaceCards section={section} />
        ) : (
          <CreditSection section={section} title={pluralCount(creditCount([section]), 'photo')} where='' />
        )}
      </AppPageShell>
    </>
  );
}

export default CreditsSectionPage;
