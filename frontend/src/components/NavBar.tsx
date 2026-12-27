'use client';

import Image from 'next/image';
import {Link} from '@/i18n/navigation';
import {usePathname} from '@/i18n/navigation';
import clsx from 'clsx';
import {useAuth} from '@/hooks/useAuth';
import {useAuthProvider} from '@/context/AuthContext';
import {useTranslations} from 'next-intl';
import styles from './NavBar.module.scss';

export function NavBar() {
  const t = useTranslations('NavBar');
  const pathname = usePathname();
  const {logout} = useAuth();
  const {isLoading, isAuthenticated} = useAuthProvider();
  const isHome = pathname === '/';

  const getActiveClass = (path: string): string => {
    return clsx(['nav-link', pathname.startsWith(path) ? styles.active : '']);
  };

  const doLogout = () => {
    logout().catch(console.error);
  };

  return (
    <div className="d-flex text-center text-white navbar navbar-expand-lg navbar-dark bg-dark pb-3 pe-1 ps-1">
      <div className=" d-flex text-center text-white pt-3 mx-auto flex-column">
        <header className="mb-auto">
          <div className="d-flex text-white pt-3 pb-3 ">
            <nav className={clsx('nav', styles.navMasthead)}>
              {!isHome && !isLoading && !isAuthenticated && (
                <Link aria-current="page" className="me-1" href="/">
                  <Image src="/logo.png" alt="icon" className="icon" height="32" width="32" />
                </Link>
              )}
              {!isLoading && isAuthenticated && (
                <div className="d-inline-flex text-break g-0 m-0 p-0">
                  <Link aria-current="page" className={getActiveClass('/discover')} href="/discover">
                    {t('discover')}
                  </Link>
                  <Link aria-current="page" className={getActiveClass('/watchlist')} href="/watchlist">
                    {t('watchlist')}
                  </Link>
                  <Link aria-current="page" className={getActiveClass('/settings')} href="/settings">
                    {t('settings')}
                  </Link>
                  <Link aria-current="page" className="nav-link " onClick={() => doLogout()} href="/">
                    {t('logout')}
                  </Link>
                </div>
              )}
            </nav>
          </div>
        </header>
      </div>
    </div>
  );
}
