// A topic pill's classes (components/common/TopicNav.jsx): the FAQ's "Browse topics", or the
// smaller one of the account page's index, where twelve have to fit on a laptop's screen at once
const PILL = {
  usual: 'gap-3 py-2 pl-2 pr-4',
  small: 'gap-2.5 py-0.5 pl-1 pr-3 text-sm',
};

/** A topic pill's classes, for the link it is (`faq-topic`, styles/faq.css). */
export const topicPillClass = (size = 'usual') => `faq-topic grid grid-cols-[auto_minmax(0,1fr)_auto] items-center font-semibold ${PILL[size]}`;
