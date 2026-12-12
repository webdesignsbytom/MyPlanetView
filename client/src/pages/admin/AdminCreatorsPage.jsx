import React from 'react';
// Constants
import { ADMIN_CREATORS_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import AdminCreatorsMainContainer from '@/components/admin/creators/AdminCreatorsMainContainer';

// Creator payouts (ADMIN or DEVELOPER; docs/API.md "Creator payouts", job 6): what each
// creator's code has earned from followers who pay, and marking it paid by PayPal or Wise
function AdminCreatorsPage() {
  const pageHelmet = helmetData[ADMIN_CREATORS_PAGE_URL];

  return (
    <>
      <HelmetItem
        PageName={pageHelmet.pageName}
        desc={pageHelmet.desc}
        indexing={pageHelmet.indexing}
        additionalMeta={pageHelmet.additionalMeta || []}
        structuredData={pageHelmet.structuredData || []}
        canonicalPath={ADMIN_CREATORS_PAGE_URL}
      />

      <AppPageShell width='max-w-6xl' mainProps={{ 'aria-labelledby': 'admin-creators-page-heading' }}>
        <PageTitleCard
          page='Head office'
          title='Creator Payouts'
          headingId='admin-creators-page-heading'
          subtitle='What each creator’s followers have earned them, what’s due, and what’s been paid.'
        />
        <AdminCreatorsMainContainer />
      </AppPageShell>
    </>
  );
}

export default AdminCreatorsPage;
