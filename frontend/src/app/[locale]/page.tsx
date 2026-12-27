'use client';

import WelcomeSection from '@/components/WelcomeSection';
import SearchBar from '@/components/media/SearchBar';
import UpcomingSection from '@/components/media/UpcomingSection';
import {useTranslations} from 'next-intl';

export default function HomePage() {
  const t = useTranslations('HomePage');

  return (
    <main>
      <title>{t('title')}</title>
      <WelcomeSection />
      <SearchBar />
      <UpcomingSection />
    </main>
  );
}
