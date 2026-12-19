import React from 'react';
// Constants
import { ADMIN_OFFER_RESULTS_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import OfferResultsMainContainer from '@/components/admin/offerResults/OfferResultsMainContainer';

// The travel offers' results (ADMIN or DEVELOPER): how often the partners' cards were seen and
// clicked, day by day, where they showed and offer by offer
function AdminOfferResultsPage() {
  const pageHelmet = helmetData[ADMIN_OFFER_RESULTS_PAGE_URL];

  return (
    <>
      <HelmetItem
        PageName={pageHelmet.pageName}
        desc={pageHelmet.desc}
        indexing={pageHelmet.indexing}
        additionalMeta={pageHelmet.additionalMeta || []}
        structuredData={pageHelmet.structuredData || []}
        canonicalPath={ADMIN_OFFER_RESULTS_PAGE_URL}
      />

      <AppPageShell width='max-w-6xl' mainProps={{ 'aria-labelledby': 'admin-offer-results-page-heading' }}>
        <PageTitleCard
          page='Head office'
          title='Ad Analytics'
          headingId='admin-offer-results-page-heading'
          subtitle='How often each ad was seen and clicked: in all, day by day, where it showed and ad by ad.'
        />
        <OfferResultsMainContainer />
      </AppPageShell>
    </>
  );
}

export default AdminOfferResultsPage;
