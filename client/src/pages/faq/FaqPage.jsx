import React from 'react';
// Constants
import { FAQ_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import {
  faqPageAdditionalMeta,
  faqPageStructuredData,
} from '@/utils/data/metaData';
import { faqSchemaItems } from '@/utils/data/faqData';
// Utils
import FAQSchema from '@/utils/seo/FAQSchema';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import PublicPageLayout from '@/components/common/PublicPageLayout';
import FaqPageHeader from '@/components/faq/FaqPageHeader';
import FaqComponent from '@/components/faq/FaqComponent';
import FaqCta from '@/components/faq/FaqCta';
// Styles: the page's own, on the cream paper
import '@/styles/faq.css';

/**
 * The FAQ (17 Dec 2026, the user's design, "using the hero style and background colour from the
 * bucket list page"): on the bucket list's cream paper and as wide as its page, its top in the
 * bucket list's look
 * (FaqPageHeader), the topics beside one group's questions (FaqComponent), then the closing call
 * to action (FaqCta).
 */
function FaqPage() {
  const pageHelmet = helmetData[FAQ_PAGE_URL];

  return (
    <>
      <HelmetItem
        PageName={pageHelmet.pageName}
        desc={pageHelmet.desc}
        indexing={pageHelmet.indexing}
        additionalMeta={faqPageAdditionalMeta}
        structuredData={[faqPageStructuredData]}
        canonicalPath={FAQ_PAGE_URL}
      />

      <PublicPageLayout ground='paper' width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'faq-title', 'aria-describedby': 'faq-subtitle' }}>
        <FaqPageHeader />
        <FaqComponent />
        <FaqCta />
        <FAQSchema items={faqSchemaItems} />
      </PublicPageLayout>
    </>
  );
}

export default FaqPage;
