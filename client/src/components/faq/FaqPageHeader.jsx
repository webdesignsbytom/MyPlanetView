import React from 'react';
// Components
import PageTitleCard from '@/components/common/PageTitleCard';

// The FAQ page's title card (its one h1)
function FaqPageHeader() {
  return (
    <PageTitleCard
      page='Questions and answers'
      title='Frequently asked questions'
      headingId='faq-title'
      subtitle='What you can keep on your map, who can see it, what happens to your photos, and what the plans cost.'
      subtitleId='faq-subtitle'
      stamp={['Info', 'desk']}
    />
  );
}

export default FaqPageHeader;
