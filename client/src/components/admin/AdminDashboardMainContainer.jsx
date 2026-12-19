import React from 'react';
// Components
import AdminQuickLinks from './AdminQuickLinks';
import AdminOverviewSection from './overview/AdminOverviewSection';
import AdminSignupSourcesSection from './overview/AdminSignupSourcesSection';
import AdminPriceNumbersSection from './overview/AdminPriceNumbersSection';
import ContactFormDataSection from '../contact/admin/ContactFormDataSection';

// The admin dashboard's paper cards, under its title (inside AppPageShell's <main>): the site's
// overview and its daily jobs first (the audit, 26 Nov 2026), where sign-ups come from (10 Dec
// 2026, job 3), the paying members and free trials beside it (19 Dec 2026, job 21), then the
// pages, then the latest contact forms
function AdminDashboardMainContainer() {
  return (
    <>
      <AdminOverviewSection />
      <AdminSignupSourcesSection />
      <AdminPriceNumbersSection />
      <AdminQuickLinks />
      <ContactFormDataSection />
    </>
  );
}

export default AdminDashboardMainContainer;
