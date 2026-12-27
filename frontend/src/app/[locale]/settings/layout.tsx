'use client';

import {Link} from '@/i18n/navigation';
import clsx from 'clsx';
import {usePathname} from '@/i18n/navigation';
import React from 'react';

export default function SettingsLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const pathname = usePathname();
  const getActiveClass = (path: string): string => {
    return clsx(['nav-item has-icon', pathname === path ? 'text-warning' : '']);
  };

  return (
    <main>
      <section className="container">
        <div className="row gutters-sm">
          <div className="col-md-4 d-none d-md-block">
            <div className="card">
              <div className="card-body">
                <nav className="nav flex-column nav-pills nav-gap-y-1">
                  <Link
                    href="/settings/profile"
                    data-toggle="tab"
                    className={clsx(['nav-link nav-link-faded'], getActiveClass('/settings/profile'))}>
                    <svg
                      className="bi b-person mr-2"
                      fill="none"
                      height="24"
                      stroke="currentColor"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth="1"
                      viewBox="0 0 20 20"
                      width="24"
                      xmlns="http://www.w3.org/2000/svg">
                      <path d="M3 14s-1 0-1-1 1-4 6-4 6 3 6 4-1 1-1 1H3zm5-6a3 3 0 1 0 0-6 3 3 0 0 0 0 6z" />
                    </svg>
                    Profile
                  </Link>
                  <Link
                    href="/settings/password"
                    data-toggle="tab"
                    className={clsx(['nav-link nav-link-faded'], getActiveClass('/settings/password'))}>
                    <svg
                      className="bi bi-shield mr-2"
                      fill="none"
                      height="24"
                      stroke="currentColor"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth="1"
                      viewBox="0 0 20 20"
                      width="24"
                      xmlns="http://www.w3.org/2000/svg">
                      <path d="M5.338 1.59a61.44 61.44 0 0 0-2.837.856.481.481 0 0 0-.328.39c-.554 4.157.726 7.19 2.253 9.188a10.725 10.725 0 0 0 2.287 2.233c.346.244.652.42.893.533.12.057.218.095.293.118a.55.55 0 0 0 .101.025.615.615 0 0 0 .1-.025c.076-.023.174-.061.294-.118.24-.113.547-.29.893-.533a10.726 10.726 0 0 0 2.287-2.233c1.527-1.997 2.807-5.031 2.253-9.188a.48.48 0 0 0-.328-.39c-.651-.213-1.75-.56-2.837-.855C9.552 1.29 8.531 1.067 8 1.067c-.53 0-1.552.223-2.662.524zM5.072.56C6.157.265 7.31 0 8 0s1.843.265 2.928.56c1.11.3 2.229.655 2.887.87a1.54 1.54 0 0 1 1.044 1.262c.596 4.477-.787 7.795-2.465 9.99a11.775 11.775 0 0 1-2.517 2.453 7.159 7.159 0 0 1-1.048.625c-.28.132-.581.24-.829.24s-.548-.108-.829-.24a7.158 7.158 0 0 1-1.048-.625 11.777 11.777 0 0 1-2.517-2.453C1.928 10.487.545 7.169 1.141 2.692A1.54 1.54 0 0 1 2.185 1.43 62.456 62.456 0 0 1 5.072.56z" />
                    </svg>
                    Password
                  </Link>
                  <Link
                    href="/settings/email"
                    data-toggle="tab"
                    className={clsx(['nav-link nav-link-faded'], getActiveClass('/settings/email'))}>
                    <svg
                      className="bi bi-shield mr-2"
                      fill="none"
                      height="24"
                      stroke="currentColor"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth="1"
                      viewBox="0 0 20 20"
                      width="24"
                      xmlns="http://www.w3.org/2000/svg">
                      <path d="M0 4a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2V4Zm2-1a1 1 0 0 0-1 1v.217l7 4.2 7-4.2V4a1 1 0 0 0-1-1H2Zm13 2.383-4.708 2.825L15 11.105V5.383Zm-.034 6.876-5.64-3.471L8 9.583l-1.326-.795-5.64 3.47A1 1 0 0 0 2 13h12a1 1 0 0 0 .966-.741ZM1 11.105l4.708-2.897L1 5.383v5.722Z" />
                    </svg>
                    Email
                  </Link>
                  <Link
                    href="/settings/plex"
                    data-toggle="tab"
                    className={clsx(['nav-link nav-link-faded'], getActiveClass('/settings/plex'))}>
                    <svg
                      className="bi bi-plex mr-2"
                      height="24"
                      viewBox="0 0 512 512"
                      width="24"
                      xmlns="http://www.w3.org/2000/svg">
                      <path d="M256 70H148l108 186-108 186h108l108-186z" fill="#e5a00d" />
                    </svg>
                    Plex
                  </Link>
                </nav>
              </div>
            </div>
          </div>

          <div className="col-md-8">
            <div className="card">
              <div className="card-header border-bottom mb-3 d-flex d-md-none">
                <ul className="nav nav-tabs card-header-tabs" role="tablist">
                  <li className="nav-item">
                    <Link href="/settings/profile" data-toggle="tab" className={getActiveClass('/settings/profile')}>
                      <svg
                        className="bi bi-person-circle"
                        fill="currentColor"
                        height="38"
                        viewBox="0 0 24 24"
                        width="38"
                        xmlns="http://www.w3.org/2000/svg">
                        <path d="M11 6a3 3 0 1 1-6 0 3 3 0 0 1 6 0z" />
                        <path
                          d="M0 8a8 8 0 1 1 16 0A8 8 0 0 1 0 8zm8-7a7 7 0 0 0-5.468 11.37C3.242 11.226 4.805 10 8 10s4.757 1.225 5.468 2.37A7 7 0 0 0 8 1z"
                          fillRule="evenodd"
                        />
                      </svg>
                    </Link>
                  </li>
                  <li className="nav-item">
                    <Link href="/settings/password" data-toggle="tab" className={getActiveClass('/settings/password')}>
                      <svg
                        className="bi bi-shield"
                        fill="currentColor"
                        height="38"
                        viewBox="0 0 24 24"
                        width="38"
                        xmlns="http://www.w3.org/2000/svg">
                        <path d="M5.338 1.59a61.44 61.44 0 0 0-2.837.856.481.481 0 0 0-.328.39c-.554 4.157.726 7.19 2.253 9.188a10.725 10.725 0 0 0 2.287 2.233c.346.244.652.42.893.533.12.057.218.095.293.118a.55.55 0 0 0 .101.025.615.615 0 0 0 .1-.025c.076-.023.174-.061.294-.118.24-.113.547-.29.893-.533a10.726 10.726 0 0 0 2.287-2.233c1.527-1.997 2.807-5.031 2.253-9.188a.48.48 0 0 0-.328-.39c-.651-.213-1.75-.56-2.837-.855C9.552 1.29 8.531 1.067 8 1.067c-.53 0-1.552.223-2.662.524zM5.072.56C6.157.265 7.31 0 8 0s1.843.265 2.928.56c1.11.3 2.229.655 2.887.87a1.54 1.54 0 0 1 1.044 1.262c.596 4.477-.787 7.795-2.465 9.99a11.775 11.775 0 0 1-2.517 2.453 7.159 7.159 0 0 1-1.048.625c-.28.132-.581.24-.829.24s-.548-.108-.829-.24a7.158 7.158 0 0 1-1.048-.625 11.777 11.777 0 0 1-2.517-2.453C1.928 10.487.545 7.169 1.141 2.692A1.54 1.54 0 0 1 2.185 1.43 62.456 62.456 0 0 1 5.072.56z" />
                      </svg>
                    </Link>
                  </li>
                  <li className="nav-item">
                    <Link href="/settings/email" data-toggle="tab" className={getActiveClass('/settings/email')}>
                      <svg
                        className="bi bi-shield"
                        fill="currentColor"
                        height="38"
                        viewBox="0 0 24 24"
                        width="38"
                        xmlns="http://www.w3.org/2000/svg">
                        <path d="M0 4a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2V4Zm2-1a1 1 0 0 0-1 1v.217l7 4.2 7-4.2V4a1 1 0 0 0-1-1H2Zm13 2.383-4.708 2.825L15 11.105V5.383Zm-.034 6.876-5.64-3.471L8 9.583l-1.326-.795-5.64 3.47A1 1 0 0 0 2 13h12a1 1 0 0 0 .966-.741ZM1 11.105l4.708-2.897L1 5.383v5.722Z" />
                      </svg>
                    </Link>
                  </li>
                  <li className="nav-item">
                    <Link href="/settings/plex" data-toggle="tab" className={getActiveClass('/settings/plex')}>
                      <svg
                        className="bi bi-plex"
                        height="38"
                        viewBox="0 0 512 512"
                        width="38"
                        xmlns="http://www.w3.org/2000/svg">
                        <path d="M256 70H148l108 186-108 186h108l108-186z" fill="#e5a00d" />
                      </svg>
                    </Link>
                  </li>
                </ul>
              </div>
              <div className="card-body tab-content">{children}</div>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
