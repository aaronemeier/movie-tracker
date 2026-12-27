'use client';

import {useTranslations} from 'next-intl';
import {useEffect} from 'react';
import {useUser} from '@/hooks/useUser';
import {useRouter} from '@/i18n/navigation';
import {Constants, settings} from '@/config';

export default function MaintenancePage() {
  const {getCurrentUser} = useUser();
  const router = useRouter();
  const t = useTranslations('MaintenancePage');

  useEffect(() => {
    if (!settings.MAINTENANCE_MODE) {
      // eslint-disable-next-line react-hooks/immutability
      redirectIfMaintenanceEnded();
    }

    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const redirectIfMaintenanceEnded = () => {
    setTimeout(() => {
      getCurrentUser().catch(console.error);
      router.push('/');
    }, Constants.MAINTENANCE_RETRY_INTERVAL_IN_SECONDS * 1000);
  };

  return (
    <main>
      <title>{t('title')}</title>
      <section className="d-flex flex-column align-items-center justify-content-center vh-100 text-center">
        <h2 className="text-danger">{t('title')}</h2>
        <p className="lead">{t('message')}</p>
      </section>
    </main>
  );
}
