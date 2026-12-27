'use client';
import WelcomeSection from '@/components/WelcomeSection';
import SearchBar from '@/components/media/SearchBar';
import UpcomingSection from '@/components/media/UpcomingSection';
import {useAuthProvider} from '@/context/AuthContext';
import {useTranslations} from 'next-intl';

export default function DiscoverPage() {
  const t = useTranslations('DiscoverPage');
  const {isLoading, isAuthenticated} = useAuthProvider();

  return (
    <main>
      <title>{t('title')}</title>
      {!isLoading && !isAuthenticated && <WelcomeSection />}
      <SearchBar />
      <UpcomingSection />
    </main>
  );
}
