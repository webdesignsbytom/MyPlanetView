import React from 'react';
// Constants
import { LOGIN_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import {
  loginPageAdditionalMeta,
  loginPageStructuredData,
} from '@/utils/data/metaData';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import SitePage from '@/components/site/SitePage';
import TornCorners from '@/components/site/TornCorners';
import BoardingPass from '@/components/auth/BoardingPass';
import LoginForm from '@/components/forms/LoginForm';

function LoginPage() {
  const pageHelmet = helmetData[LOGIN_PAGE_URL];

  return (
    <>
      <HelmetItem
        PageName={pageHelmet.pageName}
        desc={pageHelmet.desc}
        indexing={pageHelmet.indexing}
        additionalMeta={loginPageAdditionalMeta}
        structuredData={loginPageStructuredData}
        canonicalPath={LOGIN_PAGE_URL}
      />

      <SitePage
        mainProps={{ 'aria-labelledby': 'login-page-heading', 'aria-describedby': 'login-page-subtitle' }}
        backdrop={<TornCorners />}
      >
        <BoardingPass
          kicker='Boarding pass'
          title='Welcome back'
          headingId='login-page-heading'
          subtitle='Sign in to open your map, your trips and the maps shared with you.'
          subtitleId='login-page-subtitle'
          route={{ from: 'Wherever you are', to: 'Your map' }}
          stub={['Return trip', 'Gate: World', 'Seat: Window']}
        >
          <section aria-label='Login form'>
            <LoginForm />
          </section>
        </BoardingPass>
      </SitePage>
    </>
  );
}

export default LoginPage;
