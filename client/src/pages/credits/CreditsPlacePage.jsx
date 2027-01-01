import React from 'react';
import { Navigate, useParams } from 'react-router-dom';
// Constants
import { CREDITS_PAGE_URL, CREDITS_PLACE_PAGE_URL, creditsSectionPath } from '@/utils/constants/routes';
// Hooks
import useCredits from '@/hooks/useCredits';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import CreditSection from '@/components/credits/CreditSection';
import { CreditsBackLink, CreditsLoadState } from '@/components/credits/CreditsPageParts';
// Utils
import { CREDIT_SECTIONS, OTHER_PLACE, placeTitle } from '@/utils/credits/creditSections';
import { pluralCount } from '@/utils/functions/plural';

/**
 * One country's photos in a section by country (/credits/landmarks/japan; 1 Jan 2027, the user's
 * wish: "each country get its own page with all the photos for that country"): every one's credit
 * as a tile, as on the credits page. Titled with the country's name before the credits load
 * (placeTitle). An address with no such section goes back to the credits; one with no such country
 * in it, back to the section.
 */
function CreditsPlacePage() {
  const { section: sectionId, place } = useParams();
  const { sections, failed, retry } = useCredits();
  const info = CREDIT_SECTIONS.find((item) => item.id === sectionId && item.byCountry);
  const title = placeTitle(place);
  const section = sections?.find((item) => item.id === info?.id);
  const group = section?.groups.find((item) => item.key === place);
  if (!info) return <Navigate to={CREDITS_PAGE_URL} replace />;
  if (!title || (sections && !group)) return <Navigate to={creditsSectionPath(info.id)} replace />;

  return (
    <>
      <AppPageHead route={CREDITS_PLACE_PAGE_URL} title={place === OTHER_PLACE.key ? `Credits: ${title}` : `Credits: ${info.title} in ${title}`} />
      <AppPageShell width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'credits-heading' }}>
        <CreditsBackLink to={creditsSectionPath(info.id)}>{`All the ${info.title.toLowerCase()}`}</CreditsBackLink>
        <PageTitleCard page={`Credits · ${info.title}`} title={title} headingId='credits-heading' subtitle={info.where} />
        {!group ? (
          <CreditsLoadState failed={failed} retry={retry} />
        ) : (
          <CreditSection section={{ ...section, groups: [{ ...group, title: null }] }} title={pluralCount(group.entries.length, 'photo')} where='' />
        )}
      </AppPageShell>
    </>
  );
}

export default CreditsPlacePage;
