'use client';

import {useLocale, useTranslations} from 'next-intl';
import {routing} from '@/i18n/routing';
import {useEffect, useTransition} from 'react';
import {usePathname, useRouter} from '@/i18n/navigation';
import {useParams} from 'next/navigation';
import {useAuthProvider} from '@/context/AuthContext';
import {useUser} from '@/hooks/useUser';

export default function LocaleSwitcher() {
  const t = useTranslations('LocaleSwitcher');
  const locale = useLocale();
  const router = useRouter();
  const [isPending, startTransition] = useTransition();
  const pathname = usePathname();
  const params = useParams();
  const {isLoading, isAuthenticated, user} = useAuthProvider();
  const {updateCurrentUser} = useUser();

  useEffect(() => {
    const currentStoredLocale = localStorage.getItem('locale') || 'en';
    if (currentStoredLocale !== locale) {
      // eslint-disable-next-line react-hooks/immutability
      updateStoredLocale(currentStoredLocale);
    }

    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isLoading, locale]);

  const updateStoredLocale = (newLocale: string) => {
    localStorage.setItem('locale', newLocale);
    if (isAuthenticated && user) {
      // eslint-disable-next-line react-hooks/immutability
      user.language = newLocale;
      updateCurrentUser(user).catch(console.error);
    }
  };

  const onChange = (locale: string) => {
    updateStoredLocale(locale);
    startTransition(() => {
      router.replace(
        // @ts-expect-error -- TypeScript will validate that only known `params`
        // are used in combination with a given `pathname`. Since the two will
        // always match for the current route, we can skip runtime checks.
        {pathname, params},
        {locale: locale}
      );
    });
  };

  return (
    <div className="col col-sm-4 text-start">
      <div className="btn-group dropup">
        <a
          className="text-secondary text-decoration-underline"
          type="button"
          id="locale-drop-down-menu"
          data-bs-toggle="dropdown"
          data-bs-auto-close="true"
          aria-expanded="false"
          aria-disabled={isPending}>
          {t('changeLocale')}
        </a>
        {!isLoading && (
          <ul className="dropdown-menu" aria-labelledby="locale-drop-down-menu">
            {routing.locales.map(currentLanguage => (
              <li key={currentLanguage}>
                <button
                  className="dropdown-item"
                  onClick={() => onChange(currentLanguage)}
                  aria-labelledby="locale-drop-down-menu">
                  {t('locale', {locale: currentLanguage})}
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
