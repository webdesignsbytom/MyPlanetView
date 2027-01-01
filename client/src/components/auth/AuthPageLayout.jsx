import React from 'react';
// Components
import SitePage from '@/components/site/SitePage';

// The sign-in pages' page (sign-up, forgotten and reset password), in the atlas look since 3
// Dec 2026, as the login page: the site's top bar and the page's one <main> centring its pass
// (a TravelTicket, drawn there as the atlas look's BoardingPass), then the slim footer line
// (FooterSlimLine; 26 Dec 2026). `mainProps` carries the page's own aria-labelledby /
// aria-describedby.
function AuthPageLayout({ children, mainProps = {} }) {
  return (
    <SitePage mainProps={mainProps} footer='slim'>
      {children}
    </SitePage>
  );
}

export default AuthPageLayout;
